"""Read-only queries: source claims never become literal training labels here."""
import json
import sqlite3

def search(config,text='',period=None,language=None,parish=None,scribe=None,category=None,limit=20,scope='all'):
    if not 1<=limit<=100:raise ValueError('limit 1–100')
    if category is not None and category not in ('A','B','C','D','E'):raise ValueError('category A–E')
    if scope not in ('all','samples','evidence'):raise ValueError('scope all/samples/evidence')
    path=config.data_dir/'m1'/'knowledge.sqlite3'
    if not path.exists():return {'samples':[],'evidence':[],'reason':'M1 knowledge database has not been built.'}
    con=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True);con.row_factory=sqlite3.Row
    try:
        where=[];params=[];samples=[];evidence=[]
        if text:where.append('literal_text LIKE ?');params.append('%'+text+'%')
        for key,value in [('period',period),('language',language),('parish',parish),('scribe',scribe),('category',category)]:
            if value is not None:where.append(key+'=?');params.append(value)
        if scope in ('all','samples'):
            rows=con.execute('SELECT * FROM samples'+(' WHERE '+' AND '.join(where)if where else'')+' ORDER BY category,id LIMIT ?',params+[limit])
            for row in rows:
                record=json.loads(row['metadata'])
                record.update({k:row[k]for k in ('id','category','literal_text','period','language','parish','scribe','image')})
                samples.append(record)
        metadata_filter=any(v is not None for v in (period,language,parish,scribe))
        if scope in ('all','evidence') and not metadata_filter:
            clauses=[];values=[]
            if text:clauses.append('context LIKE ?');values.append('%'+text+'%')
            if category:clauses.append('category=?');values.append(category)
            rows=con.execute('SELECT * FROM evidence'+(' WHERE '+' AND '.join(clauses)if clauses else'')+' ORDER BY category,id LIMIT ?',values+[limit])
            for row in rows:
                evidence.append({'id':row['id'],'category':row['category'],'source':row['source'],'context':row['context'],'metadata':json.loads(row['metadata'])})
        return {'samples':samples,'evidence':evidence,'evidence_metadata_filter_supported':not metadata_filter,
                'warning':'Kategorie C je identifikace, D neověřený podklad. Shoda ve znalostech nedokazuje doslovné čtení nového obrazu.'}
    finally:con.close()
