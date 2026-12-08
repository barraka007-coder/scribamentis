"""Resumable read-only archive inventory. Extracted candidates are never certified labels."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import time
import urllib.parse
import zipfile
from PIL import Image,ImageOps
import numpy as np
from .config import Config
from .operations import operation,stop_requested
from .store import sha256,atomic_json,now

TEXT={'.md','.txt','.json','.csv','.sql','.py','.ps1','.ged','.sha256'}
IMAGES={'.png','.jpg','.jpeg','.tif','.tiff','.bmp','.webp'}
SCHEMA='''
CREATE TABLE IF NOT EXISTS files(path TEXT PRIMARY KEY,relative_path TEXT,extension TEXT,size INTEGER,mtime_ns INTEGER,sha256 TEXT,status TEXT,error TEXT,metadata TEXT,extracted_at TEXT);
CREATE TABLE IF NOT EXISTS documents(path TEXT PRIMARY KEY,content TEXT,extraction TEXT,semantic_review TEXT DEFAULT 'indexed_not_certified');
CREATE TABLE IF NOT EXISTS links(id INTEGER PRIMARY KEY,document TEXT,line INTEGER,label TEXT,target TEXT,resolved TEXT,exists_local INTEGER);
CREATE TABLE IF NOT EXISTS candidates(id TEXT PRIMARY KEY,document TEXT,line INTEGER,text TEXT,context TEXT,category TEXT,reason TEXT,review_status TEXT);
CREATE TABLE IF NOT EXISTS corrections(id TEXT PRIMARY KEY,document TEXT,line INTEGER,context TEXT,review_status TEXT);
CREATE TABLE IF NOT EXISTS near_duplicates(left_path TEXT,right_path TEXT,hamming INTEGER,PRIMARY KEY(left_path,right_path));
CREATE VIRTUAL TABLE IF NOT EXISTS document_search USING fts5(path UNINDEXED,content);
'''

def connect(config):
    folder=config.data_dir/'m1';folder.mkdir(exist_ok=True)
    con=sqlite3.connect(folder/'inventory.sqlite3',timeout=60);con.execute('PRAGMA journal_mode=WAL');con.executescript(SCHEMA);return con

def decode(data):
    for encoding in ('utf-8-sig','utf-16','cp1250'):
        try:return data.decode(encoding),encoding
        except UnicodeError:pass
    return data.decode('utf-8',errors='replace'),'utf-8-replacement'

def extract(path,out):
    ext=path.suffix.lower();meta={};content=None;method=None
    if ext in TEXT:
        content,encoding=decode(path.read_bytes());method='text-'+encoding
    elif ext in IMAGES:
        with Image.open(path) as im:
            image=ImageOps.exif_transpose(im)
            small=np.array(image.convert('L').resize((9,8),Image.Resampling.LANCZOS))
            dhash=sum(int(v)<<i for i,v in enumerate((small[:,1:]>small[:,:-1]).ravel()))
            meta={'width':image.width,'height':image.height,'frames':getattr(im,'n_frames',1),'format':im.format,'dhash':f'{dhash:016x}',
                  'ink_quality':'not_rated','decoded_pixel_sha256':hashlib.sha256(image.convert('RGB').tobytes()).hexdigest()}
    elif ext=='.pdf':
        from pypdf import PdfReader
        reader=PdfReader(path)
        pages=[]
        for i,page in enumerate(reader.pages):pages.append(f'\n[PDF PAGE {i+1}]\n'+(page.extract_text()or''))
        content='\n'.join(pages);method='pypdf-text-no-visual-interpretation';meta={'pages':len(reader.pages),'encrypted':reader.is_encrypted}
    elif ext=='.sqlite3':
        # mode=ro prohibits writes; do not use immutable when a source might have live WAL data.
        uri=path.resolve().as_uri()+'?mode=ro'
        source=sqlite3.connect(uri,uri=True);source.execute('PRAGMA query_only=ON')
        tables=source.execute("SELECT name,sql FROM sqlite_master WHERE type='table'").fetchall()
        export=out/'database-exports'/(sha256(path)+'.jsonl');export.parent.mkdir(exist_ok=True)
        counts={}
        with export.open('w',encoding='utf-8') as stream:
            for name,sql in tables:
                if name.startswith('sqlite_'):continue
                cursor=source.execute('SELECT * FROM "'+name.replace('"','""')+'"')
                cols=[d[0]for d in cursor.description];count=0
                for row in cursor:
                    record=dict(zip(cols,[{'bytes_hex':v.hex()}if isinstance(v,bytes)else v for v in row]))
                    stream.write(json.dumps({'table':name,'row':record},ensure_ascii=False)+'\n');count+=1
                counts[name]=count
        source.close();meta={'table_counts':counts,'schema':tables,'full_readonly_row_export':str(export)}
        # Index export text for evidence discovery, not as OCR labels.
        content=export.read_text(encoding='utf-8');method='sqlite-readonly-all-rows'
    elif ext=='.zip':
        with zipfile.ZipFile(path) as z:meta={'entries':[{'name':i.filename,'bytes':i.file_size,'crc':i.CRC}for i in z.infolist()],'extracted':False}
    return meta,content,method

def index_document(con,path,content,method):
    path=str(path)
    con.execute('INSERT OR REPLACE INTO documents(path,content,extraction) VALUES(?,?,?)',(path,content,method))
    con.execute('DELETE FROM document_search WHERE path=?',(path,));con.execute('INSERT INTO document_search VALUES(?,?)',(path,content))
    for table in ('links','candidates','corrections'):con.execute(f'DELETE FROM {table} WHERE document=?',(path,))
    # Structured genealogy/AI exports are searchable evidence, not quoted HTR labels.
    if Path(path).suffix.lower() not in ('.md','.txt','.pdf'):return
    for number,line in enumerate(content.splitlines(),1):
        for match in re.finditer(r'!?\[([^\]]*)\]\(([^)]+)\)',line):
            label,target=match.groups();target=target.strip('<>').split(' "',1)[0]
            resolved='';exists=0
            if not re.match(r'\w+://',target):
                local=(Path(path).parent/urllib.parse.unquote(target.split('#')[0])).resolve()
                resolved=str(local);exists=int(local.is_file())
            con.execute('INSERT INTO links(document,line,label,target,resolved,exists_local)VALUES(?,?,?,?,?,?)',(path,number,label,target,resolved,exists))
        context=line.strip()
        if re.search(r'původn|oprav|chybné|záměn|odmítn|reviz|neplat|nečíst|nikoliv|nikoli',line,re.I):
            ident=hashlib.sha256(f'{path}:{number}:{line}'.encode()).hexdigest()
            con.execute('INSERT INTO corrections VALUES(?,?,?,?,?)',(ident,path,number,context,'candidate_requires_review'))
        # Mechanical extraction deliberately defaults to D, regardless of contextual certainty words.
        snippets=[]
        snippets+=re.findall(r'[„“"]([^„“"\n]{1,300})[“"]',line)
        snippets+=re.findall(r'(?<!\*)\*([^*\n]{1,200})\*(?!\*)',line)
        if re.search(r'doslov|přepis|prepis|čtení|četba|transcri|v rubrikách stojí',line,re.I):snippets.append(context)
        for text in dict.fromkeys(snippets):
            if not text.strip():continue
            ident=hashlib.sha256(f'{path}:{number}:{text}'.encode()).hexdigest()
            con.execute('INSERT OR REPLACE INTO candidates VALUES(?,?,?,?,?,?,?,?)',(ident,path,number,text,context,'D','mechanical extraction; literal scope and verification not reviewed','pending'))

def scan(config,root):
    root=Path(root).resolve();out=config.data_dir/'m1';con=connect(config)
    files=sorted(p for p in root.rglob('*')if p.is_file()and '.git' not in p.parts)
    resumed=updated=errors=0;began=time.monotonic()
    with operation(config,'TRAINING','archive-inventory'):
        for i,path in enumerate(files):
            if stop_requested(config):break
            st=path.stat();previous=con.execute('SELECT size,mtime_ns,status FROM files WHERE path=?',(str(path),)).fetchone()
            if previous==(st.st_size,st.st_mtime_ns,'done'):resumed+=1;continue
            checksum=None;error=None;status='done';meta={}
            try:
                checksum=sha256(path);meta,content,method=extract(path,out)
                after=path.stat()
                if (st.st_size,st.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise RuntimeError('Source changed during inventory; retry required.')
                if content is not None:index_document(con,path,content,method)
                updated+=1
            except Exception as exc:error=f'{type(exc).__name__}: {exc}';status='error';errors+=1
            con.execute('INSERT OR REPLACE INTO files VALUES(?,?,?,?,?,?,?,?,?,?)',(str(path),str(path.relative_to(root)),path.suffix.lower(),st.st_size,st.st_mtime_ns,checksum,status,error,json.dumps(meta,ensure_ascii=False),now()))
            con.commit()
            if i%50==0:
                elapsed=time.monotonic()-began;print(f'Inventory {i+1}/{len(files)}; resumed {resumed}; elapsed {elapsed:.0f}s; ETA {(len(files)-i-1)*elapsed/max(i+1,1):.0f}s',flush=True)
    summary={'root':str(root),'enumerated_files':len(files),'processed_now':updated,'resumed_unchanged':resumed,'errors_now':errors,'checked_at':now(),
             'status_counts':dict(con.execute('SELECT status,COUNT(*)FROM files GROUP BY status')),
             'extensions':dict(con.execute('SELECT extension,COUNT(*)FROM files GROUP BY extension')),
             'extracted_documents':con.execute('SELECT COUNT(*)FROM documents').fetchone()[0],
             'candidate_excerpts':con.execute('SELECT COUNT(*)FROM candidates').fetchone()[0],
             'correction_candidate_contexts':con.execute('SELECT COUNT(*)FROM corrections').fetchone()[0],
             'duplicate_extra_files':con.execute('SELECT COALESCE(SUM(n-1),0)FROM(SELECT COUNT(*)n FROM files WHERE sha256 IS NOT NULL GROUP BY sha256 HAVING n>1)').fetchone()[0],
             'files_with_errors':[dict(zip(('path','error'),r))for r in con.execute("SELECT path,error FROM files WHERE status='error'")]}
    atomic_json(out/'inventory-summary.json',summary);con.close();return summary

def find_near(config):
    con=connect(config);images=[]
    for path,metadata in con.execute("SELECT path,metadata FROM files WHERE extension IN('.png','.jpg','.jpeg')AND status='done'"):
        d=json.loads(metadata)
        if 'dhash'in d:images.append((path,d,int(d['dhash'],16)))
    count=0
    with operation(config,'TRAINING','duplicate-candidate-index'):
        for i,(path,d,h)in enumerate(images):
            for other,e,j in images[:i]:
                ratio=(d['width']/d['height'])/(e['width']/e['height'])
                if .95<ratio<1.05 and (distance:=(h^j).bit_count())<=4:
                    con.execute('INSERT OR REPLACE INTO near_duplicates VALUES(?,?,?)',(path,other,distance));count+=1
            if i%100==0:con.commit()
    con.commit();con.close();return {'near_duplicate_candidate_pairs':count,'note':'Candidates require visual/group review; not automatically independent samples.'}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['scan','near']);parser.add_argument('--root',default='.');args=parser.parse_args();config=Config.load()
    print(json.dumps(scan(config,args.root)if args.action=='scan'else find_near(config),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
