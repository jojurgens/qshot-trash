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

config = {
    'Shot': {
        'children': ['Note', 'Task', 'Version'],
        'parents': ['Project', 'Sequence', 'Scene']
        },
    'Take': {
        'children': ['Version'],
        'parents': ['Project']
        }
    }


def _unlink_parents(rec):
	typ = rec.__tablename__
	parents = config[typ]['parents']

	if 'Project' in parents:
		rec.project = None
	if 'Sequence' in parents:
		rec.sequence = None
	if 'Scene' in parents:
		rec.scene = None

def _retire_children(rec):
	typ = rec.__tablename__
	children = config[typ]['children']
	#parents = config[typ]['parents']
	if 'Note' in children:
		for x in rec.notes:
			retire_note(x, False)
	if 'Task' in children:
		for x in rec.tasks:
			retire_task(x, False)
	if 'Version' in children:
		for x in rec.versions:
			retire_version(x, False)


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

def retire_sequence(rec, commit=True):
	for s in rec.shots:
		retire_shot(s, False)
	for t in rec.tasks:
		retire_task(t, False)

	retire = Retired(entity_type = rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'project_id': rec.project_id})
	retire.add_to_session()

	rec.project = None
	rec.retired = True
	rec.code =  rec.code+'(RETIRED)'
	rec.commit()

def retire_shot(rec, commit=True):
	retire = Retired(entity_type = rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data ={'sequence_id': rec.sequence_id,
	                        'tasks': [x.id for x in rec.tasks],
	                        'notes': [x.id for x in rec.notes],
	                        'versions': [x.id for x in rec.versions],
	                        'project_id': rec.project_id})
	retire.add_to_session()

	seqname = rec.seqname
	seq = rec.sequence
	assert rec in seq.shots
	#rec.sequence = None

	_unlink_parents(rec)

	assert rec not in seq.shots
	assert rec.seqname == None
	retire.add_to_session()

	rec.code =  rec.code+'(RETIRED)'
	rec.retired = True

	_retire_children(rec)

	if commit:
		rec.commit()


def retire_task(rec, commit=True):
	retire = Retired(rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'asset_id': rec.asset_id,
	                         'shot_id': rec.shot_id,
	                         'usernames': rec.usernames,
	                         'users': [usr.id for usr in rec.users],
	                         'notes': [n.id for n in rec.notes],
	                         'project_id': rec.project_id})
	retire.add_to_session()

	rec.code =  rec.code+'(RETIRED)'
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
	retire = Retired(rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'shots': [x.id for x in rec.shots],
	                         'assets': [x.id for x in rec.assets],
	                         'tasks': [x.id for x in rec.tasks],
	                         'project_id': rec.project_id})
	retire.add_to_session()

	rec.code =  rec.code+'(RETIRED)'
	rec.retired = True
	rec.project = None
	rec.assets = []
	rec.shots = []
	rec.tasks = []

	if commit:
		rec.commit()



def retire_version(rec, commit=True):
	retire = Retired(rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'shot_id': rec.shot_id,
	                         'take_id': rec.shot_id,
	                         'project_id': rec.project_id})
	retire.add_to_session()

	rec.code =  rec.code+'(RETIRED)'
	rec.retired = True
	rec.project = None
	rec.shot = None
	rec.take = None

	if commit:
		rec.commit()

def retire_message(entity_type, code, wrap_length=79):
	from qshot.lib.helpers import wordwrap
	message = (
	    "Are you sure you want to retire the {type} '{code}'? This can NOT be undone "
	    "(at least not without a lot of swearing).\n\n"

	    "The {type} will be unlinked from any {parents} it is currently linked to. "
	    "Any {children} linked to this take will be retired as well.\n\n"

	    "No files will be deleted on disk; it is only the database entry that is removed.")
	message = message.format(type = entity_type.lower(),
	                         code = code,
	                         parents = 'shots',
	                         children = 'versions')
	return wordwrap(message, wrap_length)


def retire_take(rec, commit=True):
	rec = resolve_entity('Take', rec)
	retire = Retired(entity_type = rec.__tablename__,
		          entity_id = rec.id,
		          code = rec.code,
	              projectname = rec.projectname,
	              data ={'shots': [x.id for x in rec.shots],
	                     #'tasks': [x.id for x in rec.tasks],
	                     #'notes': [x.id for x in rec.notes],
	                     'versions': [x.id for x in rec.versions],
	                     'project_id': rec.project_id})
	retire.add_to_session()

	before = {
	    'project': rec.project,
	    'project_id': rec.project_id,
	    'projectname': rec.projectname,
	    'shots': rec.shots,
	    'shotname': rec.shotname,
	    'versions': rec.versions
	}
	_unlink_parents(rec)
	_retire_children(rec)
	rec.shots = []

##	for x in rec.notes:
##		retire_note(x, False)
##	for x in rec.tasks:
##		retire_task(x, False)
##	for x in rec.versions:
##		retire_version(x, False)

	rec.code =  rec.code+'(RETIRED)'
	rec.retired = True

	if commit:
		rec.commit()

	after = {
	    'project': rec.project,
	    'project_id': rec.project_id,
	    'projectname': rec.projectname,
	    'shots': rec.shots,
	    'shotname': rec.shotname,
	    'versions': rec.versions
	}
	return


if __name__=='__main__':
	takes = m.Take.find(m.Take.projectname=='solan2')
	for t in takes:
		retire_take(t)
	retire('Shot', 19505)
