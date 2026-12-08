"""Replaying inventory seeds cannot undo subsequent human/teacher curation."""
import json,sqlite3
import pytest
from scriba.knowledge_ingest import insert_initial_sample,insert_initial_evidence


@pytest.fixture
def con():
    db=sqlite3.connect(':memory:')
    db.executescript('''CREATE TABLE samples(id TEXT PRIMARY KEY,category TEXT,literal_text TEXT,period,language,parish,scribe,image,metadata);
    CREATE VIRTUAL TABLE sample_search USING fts5(id UNINDEXED,literal_text);
    CREATE TABLE evidence(id TEXT PRIMARY KEY,category,source,context,metadata);
    CREATE VIRTUAL TABLE evidence_search USING fts5(id UNINDEXED,context);''')
    yield db
    db.close()


def sample(**changes):return dict({'id':'old','category':'B','literal_text':'Pillarz','image':'retained.png','training_eligible':True},**changes)


def test_seed_replay_preserves_later_verification_geometry_and_supersession(con):
    current=sample(category='A',training_eligible=False,superseded_by='corrected',original_page_coordinates=[1,2,3,4],verification_source='review')
    insert_initial_sample(con,current);before=con.execute('SELECT * FROM samples').fetchone()
    insert_initial_sample(con,sample())
    assert con.execute('SELECT * FROM samples').fetchone()==before
    assert json.loads(before[-1])['training_eligible']is False
    assert con.execute('SELECT COUNT(*) FROM sample_search').fetchone()[0]==1


def test_seed_replay_cannot_silently_change_a_literal_under_the_same_id(con):
    insert_initial_sample(con,sample())
    with pytest.raises(ValueError,match='new sample ID'):insert_initial_sample(con,sample(literal_text='Pillarz.'))
    assert con.execute('SELECT literal_text FROM samples').fetchone()[0]=='Pillarz'


def test_inventory_replay_preserves_reviewed_evidence_and_indexes_actual_context(con):
    con.execute('INSERT INTO evidence VALUES(?,?,?,?,?)',('claim','C','review.md','reviewed context',json.dumps({'rejected_old_reading':True})))
    insert_initial_evidence(con,'claim','old.md','unverified old context',{'review':'pending'})
    row=con.execute('SELECT * FROM evidence').fetchone()
    assert row[1]=='C'and row[2]=='review.md'and json.loads(row[4])['rejected_old_reading']
    assert con.execute('SELECT context FROM evidence_search').fetchone()[0]=='reviewed context'


def test_missing_seed_data_is_still_inserted_and_searchable(con):
    insert_initial_sample(con,sample());insert_initial_evidence(con,'new','note.md','literal-looking candidate',{'review':'pending'})
    assert con.execute('SELECT category FROM samples').fetchone()[0]=='B'
    assert con.execute('SELECT category FROM evidence').fetchone()[0]=='D'
