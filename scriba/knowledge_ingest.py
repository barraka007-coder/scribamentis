"""Seed/import replay must not erase later corrections or source registrations."""
import json


def insert_initial_sample(con,row):
    old=con.execute('SELECT literal_text FROM samples WHERE id=?',(row['id'],)).fetchone()
    if old is not None and old[0]!=row.get('literal_text'):
        raise ValueError('A changed literal needs a new sample ID: '+row['id'])
    con.execute('INSERT OR IGNORE INTO samples VALUES(?,?,?,?,?,?,?,?,?)',
        (row['id'],row['category'],row.get('literal_text'),row.get('period'),row.get('language'),row.get('parish'),row.get('scribe'),row['image'],json.dumps(row,ensure_ascii=False)))
    actual=con.execute('SELECT literal_text FROM samples WHERE id=?',(row['id'],)).fetchone()[0]
    con.execute('DELETE FROM sample_search WHERE id=?',(row['id'],));con.execute('INSERT INTO sample_search VALUES(?,?)',(row['id'],actual or''))


def insert_initial_evidence(con,ident,source,context,metadata):
    con.execute('INSERT OR IGNORE INTO evidence VALUES(?,?,?,?,?)',(ident,'D',source,context,json.dumps(metadata,ensure_ascii=False)))
    actual=con.execute('SELECT context FROM evidence WHERE id=?',(ident,)).fetchone()[0]
    con.execute('DELETE FROM evidence_search WHERE id=?',(ident,));con.execute('INSERT INTO evidence_search VALUES(?,?)',(ident,actual))
