# ------------------------------------------------------------------------------
# set sys.path
import imp, os, sys
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.api._base import resolve_entity
from qshot.sql.model import *
import qshot.sql.model as m


def retire(entity_type, ids):
	if isinstance(ids, (int, long)):
		ids = [ids]
	table = TABLES[entity_type]
	#from sqlalchemy.orm import subqueryload
	#record = table.query().options(subqueryload('*')).filter(table.id==17453).all()
	columns = []
	if entity_type == 'Sequence':
		columns = ['tasks','shots', 'notes']
	if entity_type == 'Shot':
		columns = ['tasks','versions', 'assets', 'sequence', 'notes']
	elif entity_type=='Asset':
		columns = ['tasks','files', 'notes']

	records = table.find(table.id.in_(ids), joinedload=columns)

	for rec in records:
		if entity_type=='Shot':
			retire_shot(rec, commit=False)
		if entity_type=='Sequence':
			retire_sequence(rec, commit=False)
	records[0].commit()

##		rec.retire = True
##		for c in columns:
##			if c in ('tasks', 'versions', 'notes'):
##				for link in rec[c]:
##					link.retire = True
##		if entity_type=='Shot':
##			seqname = rec.seqname
##			seq = rec.sequence
##			assert rec in seq.shots
##			rec.sequence = None
##			assert rec not in seq.shots
##			assert rec.seqname = None
##			rec.code =  'RETIRED:'+rec.code
##			rec.seq
##			rec
##
##	m.commit()

def retire_sequence(rec, commit=True):
	for s in rec.shots:
		retire_shot(s, False)
	for t in rec.tasks:
		retire_task(t, False)

	retire = Retired(entity_type = 'Sequence',
	                 entity_id = rec.id,
	                 code = rec.code,
	                 data = {'project_id': rec.project_id})
	retire.add_to_session()

	rec.project = None
	rec.retired = True
	rec.code =  'RETIRED:'+rec.code
	rec.commit()

def retire_shot(rec, commit=True):

	retire = Retired(entity_type = 'Shot',
		          entity_id = rec.id,
		          code = rec.code,
	              data ={'sequence_id': rec.sequence_id,
	                     'tasks': [x.id for x in rec.tasks],
	                     'notes': [x.id for x in rec.notes],
	                     'versions': [x.id for x in rec.versions],
	                     'project_id': rec.project_id})

	seqname = rec.seqname
	seq = rec.sequence
	assert rec in seq.shots
	rec.sequence = None
	assert rec not in seq.shots
	assert rec.seqname == None
	retire.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True

	for x in rec.notes:
		retire_note(x, False)
	for x in rec.tasks:
		retire_task(x, False)
	for x in rec.versions:
		retire_version(x, False)

	if commit:
		rec.commit()

def retire_task(rec, commit=True):
	retire = Retired(entity_type = 'Task',
		          entity_id = rec.id,
		          code = rec.code,
	              data = {'asset_id': rec.asset_id,
	                      'shot_id': rec.shot_id,
	                      'usernames': rec.usernames,
	                      'users': [usr.id for usr in rec.users],
	                      'notes': [n.id for n in rec.notes],
	                      'project_id': rec.project_id})
	retire.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True

	values_before = [rec.project, rec.asset, rec.shot, rec.usernames, rec.users]
	#values_before = [rec.project_id, rec.asset_id, rec.shot_id, rec.usernames, rec.users]
	rec.project = None
	rec.asset = None
	rec.shot = None
	rec.usernames = None
	rec.users = []

	for x in rec.notes:
		retire_note(x, False)

	values_after = [rec.project, rec.asset, rec.shot, rec.usernames, rec.users]
	assert values_after == [None, None, None, '', []]

	if commit:
		rec.commit()


def retire_note(rec, commit=True):
	retire = Retired(entity_type = 'Note',
		          entity_id = rec.id,
		          code = rec.code,
	              data = {'shots': [x.id for x in rec.shots],
	                      'assets': [x.id for x in rec.assets],
	                      'tasks': [x.id for x in rec.tasks],
	                      'project_id': rec.project_id})
	retire.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True
	rec.project = None
	rec.assets = []
	rec.shots = []
	rec.tasks = []

	if commit:
		rec.commit()



def retire_version(rec, commit=True):
	retire = Retired(entity_type = 'Note',
		          entity_id = rec.id,
		          code = rec.code,
	              data = {'shot_id': rec.shot_id,
	                      'take_id': rec.shot_id,
	                      'project_id': rec.project_id})
	retire.add_to_session()

	rec.code =  'RETIRED:'+rec.code
	rec.retired = True
	rec.project = None
	rec.shot = None
	rec.take = None

	if commit:
		rec.commit()

if __name__=='__main__':
	retire('Shot', 19505)
