"""Read explicit PAGE/ALTO line labels and geometry without expanding abbreviations."""
import math
from pathlib import Path
import xml.etree.ElementTree as ET


def local(tag):return tag.rsplit('}',1)[-1]


def points(value):
    raw=value.replace(',',' ').split()
    if len(raw)<6 or len(raw)%2:raise ValueError('Invalid line polygon.')
    result=[(float(raw[i]),float(raw[i+1]))for i in range(0,len(raw),2)]
    if not all(math.isfinite(x)and math.isfinite(y)for x,y in result):raise ValueError('Nonfinite polygon.')
    return result


def read_lines(path,*,actual_image_size=None):
    root=ET.parse(path).getroot();kind=local(root.tag)
    if kind=='alto':
        filename=root.findtext('.//{*}sourceImageInformation/{*}fileName')
        page=root.find('.//{*}Page');width,height=int(page.attrib['WIDTH']),int(page.attrib['HEIGHT'])
    elif kind=='PcGts':
        page=root.find('.//{*}Page');filename=page.attrib['imageFilename'];width,height=int(page.attrib['imageWidth']),int(page.attrib['imageHeight'])
    else:raise ValueError('Not PAGE/ALTO: '+kind)
    declared_size=[width,height]
    if actual_image_size is not None:
        if len(actual_image_size)!=2 or any(type(v)is not int or v<=0 for v in actual_image_size):raise ValueError('Invalid actual decoded image dimensions.')
        width,height=actual_image_size
    if not filename or Path(filename).name!=filename or'\\'in filename:raise ValueError('Nonlocal image filename.')
    rows=[]
    for line in page.findall('.//{*}TextLine'):
        polygon=None
        if kind=='alto':
            contents=[];children=[c for c in line if local(c.tag)in('String','SP','HYP')]
            explicit_spaces=any(local(c.tag)=='SP'for c in children)
            for child in children:
                name=local(child.tag)
                contents.append(' 'if name=='SP'else child.attrib.get('CONTENT',''))
            text=''.join(contents)if explicit_spaces or len(children)<=1 else' '.join(contents)
            shape=line.find('./{*}Shape/{*}Polygon')
            if shape is not None:polygon=points(shape.attrib['POINTS'])
            box=[int(float(line.attrib[k]))for k in('HPOS','VPOS','WIDTH','HEIGHT')];box=[box[0],box[1],box[0]+box[2],box[1]+box[3]]
        else:
            equivalents=line.findall('./{*}TextEquiv')
            if not equivalents:continue
            if len(equivalents)>1:
                equivalents=sorted(equivalents,key=lambda e:int(e.attrib.get('index',0)))
                if len({e.attrib.get('index','0')for e in equivalents})!=len(equivalents):raise ValueError('Ambiguous TextEquiv indices.')
            value=equivalents[0].find('./{*}Unicode');text=value.text if value is not None and value.text else''
            coords=line.find('./{*}Coords')
            if coords is None:raise ValueError('No line coordinates.')
            polygon=points(coords.attrib['points']);box=None
        if not text.strip():continue
        if polygon:
            box=[math.floor(min(x for x,y in polygon)),math.floor(min(y for x,y in polygon)),math.ceil(max(x for x,y in polygon))+1,math.ceil(max(y for x,y in polygon))+1]
        if not(0<=box[0]<box[2]<=width and 0<=box[1]<box[3]<=height):raise ValueError('Line box exceeds declared source image.')
        rows.append({'line_id':line.attrib.get('id',line.attrib.get('ID')),'literal_text':text,'box':box,'polygon':polygon})
    return {'format':kind,'image_filename':filename,'image_size':[width,height],'declared_image_size':declared_size,
            'geometry_bounds_source':'actual_decoded_image'if actual_image_size is not None else'xml_declaration','lines':rows}
