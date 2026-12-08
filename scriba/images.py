import math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageOps
from .store import sha256

def open_image(config,path,page=0):
    p=config.input_path(path)
    with Image.open(p) as im:
        if page<0 or page>=getattr(im,'n_frames',1): raise ValueError('Neplatný index stránky/snímku.')
        im.seek(page)
        return ImageOps.exif_transpose(im).convert('RGB')

def inspect_document(config,path):
    p=config.input_path(path)
    with Image.open(p) as im:
        oriented=ImageOps.exif_transpose(im)
        return {'path':str(p),'sha256':sha256(p),'bytes':p.stat().st_size,'format':im.format,'mode':im.mode,
                'width':oriented.width,'height':oriented.height,'encoded_width':im.width,'encoded_height':im.height,'frames':getattr(im,'n_frames',1),'coordinate_system':'EXIF-oriented pixels; page zero-based; boxes x1,y1,x2,y2 exclusive',
                'preview_path':str(p)}

def crop_image(config,store,path,box,page=0):
    image=open_image(config,path,page)
    if len(box)!=4 or any(type(v)!=int for v in box): raise ValueError('box musí být čtveřice celých čísel.')
    x1,y1,x2,y2=box
    if not (0<=x1<x2<=image.width and 0<=y1<y2<=image.height): raise ValueError('Výřez je mimo obraz.')
    return store.image(image.crop(tuple(box)),path,{'type':'crop','box':box,'page':page,'exif_oriented':True})

def preprocess_image(config,store,path,operations,page=0):
    image=open_image(config,path,page)
    applied=[]
    for op in operations:
        op=dict(op); kind=op['type']
        a=np.array(image.convert('L'))
        if kind=='grayscale': image=image.convert('L')
        elif kind=='resize':
            scale=float(op.get('scale',2))
            if not math.isfinite(scale) or not 0.1<=scale<=6: raise ValueError('scale musí být 0.1–6.')
            size=(max(1,round(image.width*scale)),max(1,round(image.height*scale)))
            if size[0]*size[1]>80_000_000: raise ValueError('Varianta by překročila 80 megapixelů.')
            image=image.resize(size,Image.Resampling.LANCZOS)
        elif kind=='contrast':
            image=Image.fromarray(cv2.createCLAHE(clipLimit=float(op.get('clip_limit',2)),tileGridSize=(8,8)).apply(a))
        elif kind=='threshold':
            block=int(op.get('block_size',31))
            if block<3 or block%2!=1: raise ValueError('block_size musí být liché číslo >=3.')
            image=Image.fromarray(cv2.adaptiveThreshold(a,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY,block,float(op.get('c',15))))
        elif kind=='faded_ink':
            # Background division + CLAHE, no generated or reconstructed pixels.
            background=cv2.GaussianBlur(a,(0,0),float(op.get('sigma',15)))
            flat=cv2.divide(a,np.maximum(background,1),scale=240)
            image=Image.fromarray(cv2.createCLAHE(clipLimit=2,tileGridSize=(8,8)).apply(flat))
        elif kind=='denoise': image=Image.fromarray(cv2.fastNlMeansDenoising(a,None,float(op.get('h',7)),7,21))
        elif kind=='deskew':
            limit=float(op.get('max_angle',5))
            if not 0<limit<=15: raise ValueError('max_angle musí být 0–15.')
            small=cv2.resize(a,(max(1,round(a.shape[1]*min(1,1400/a.shape[1]))),max(1,round(a.shape[0]*min(1,1400/a.shape[1])))))
            _,binary=cv2.threshold(small,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
            candidates=np.arange(-limit,limit+0.01,0.25)
            def score(angle):
                matrix=cv2.getRotationMatrix2D((binary.shape[1]/2,binary.shape[0]/2),float(angle),1)
                rotated=cv2.warpAffine(binary,matrix,(binary.shape[1],binary.shape[0]))
                return float(np.var(np.sum(rotated,axis=1)))
            angle=float(max(candidates,key=score)); op['applied_angle_degrees']=angle
            image=image.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True,fillcolor='white')
        else: raise ValueError(f'Neznámá operace: {kind}')
        applied.append(op)
    return store.image(image,path,{'type':'preprocess','operations':applied,'page':page,'exif_oriented':True})

VARIANTS = {'gray':[{'type':'grayscale'}], 'contrast':[{'type':'contrast'}],
            'ink':[{'type':'faded_ink'}], 'threshold':[{'type':'threshold'}],
            'denoised':[{'type':'denoise'}], 'enlarged':[{'type':'resize','scale':2}]}

def generate_variants(config,store,path,names=None,page=0):
    return {name:preprocess_image(config,store,path,VARIANTS[name],page) for name in (names if names is not None else VARIANTS)}

def projection_boxes(image):
    """Transparent fallback for simple single columns, not touching-line separation."""
    a=np.array(image.convert('L'))
    _,binary=cv2.threshold(a,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
    binary[:,:max(1,a.shape[1]//100)]=0; binary[:,-max(1,a.shape[1]//100):]=0
    signal=(binary>0).sum(axis=1)
    active=(signal>max(2,a.shape[1]*0.008)).astype(np.uint8)
    active=cv2.morphologyEx(active[:,None],cv2.MORPH_CLOSE,np.ones((3,1),np.uint8)).ravel()
    edges=np.diff(np.r_[0,active,0].astype(int)); starts=np.where(edges==1)[0]; ends=np.where(edges==-1)[0]
    boxes=[]
    for top,bottom in zip(starts,ends):
        if bottom-top<5: continue
        yy,xx=np.where(binary[top:bottom]>0)
        if len(xx)<10: continue
        boxes.append([max(0,int(xx.min())-3),max(0,int(top)-2),min(image.width,int(xx.max())+4),min(image.height,int(bottom)+2)])
    return boxes

def polygon_crop(config,store,path,polygon,page=0):
    image=open_image(config,path,page)
    if len(polygon)<3: raise ValueError('Maska vyžaduje alespoň 3 body.')
    points=[(int(x),int(y)) for x,y in polygon]
    if any(not (0<=x<image.width and 0<=y<image.height) for x,y in points): raise ValueError('Polygon je mimo obraz.')
    mask=Image.new('L',image.size,0); ImageDraw.Draw(mask).polygon(points,fill=255)
    isolated=Image.new('RGB',image.size,'white'); isolated.paste(image,(0,0),mask)
    bounds=mask.getbbox()
    if not bounds or bounds[2]-bounds[0]<2 or bounds[3]-bounds[1]<2: raise ValueError('Prázdný polygon.')
    meta=store.image(isolated.crop(bounds),path,{'type':'polygon_mask','polygon':points,'box':list(bounds),'page':page,'warning':'Maska odstraňuje pixely mimo polygon; nerozliší fyzicky spojené tahy uvnitř polygonu.'})
    meta['mask']=store.image(mask.crop(bounds),path,{'type':'binary_polygon_mask','polygon':points,'box':list(bounds),'page':page})
    return meta
