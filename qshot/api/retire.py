# -*- coding: utf-8-*-
__all__ = ['DELETES',
           'purge_shots', 'restore_shots', 'restore_take', 'retire', 'retire_asset',
           'retire_assetfile', 'retire_message', 'retire_note', 'retire_sequence',
           'retire_shot', 'retire_take', 'retire_task', 'retire_version']


import os,sys,time
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

# todo 2015-09-04: Ensure no fuckups in the future if children can be linked to multiple things
import qshot
from qshot.sql.model import *
import qshot.sql.model as m
from qshot.sql.model import Retired
from qshot.lib.helpers import unicode_hack

if qshot._API_ORGANIZE:
	from .. _base import resolve_entity, resolve_entities
else:
	from _base import resolve_entity, resolve_entities

__all__ =['purge_shot', 'retire', 'retire_asset', 'retire_message',
          'retire_note', 'retire_sequence', 'retire_shot', 'retire_take',
          'retire_task', 'retire_version']

"""
import qshot.api.retire as xx;
print [x for x in dir(xx) if x.startswith('retire') or x.startswith('purge')]
"""


config = {
    'Asset': {
        'parents': ['Project'],
        'children': ['Note', 'Task', qshot.ASSETFILE]
        },
    qshot.ASSETFILE: {
        'parents': ['Project','Asset','Sequence','Shot']
        },
    'Sequence': {
        'parents': ['Project'],
        'children': ['Note', 'Task', 'Shot', 'Asset', 'Scene']
        },
    'Shot': {
        'parents': ['Project', 'Sequence', 'Scene'],
        'children': ['Note', 'Task', 'Version']
        },
    'Take': {
        'parents': ['Project', 'Sequence', 'Shot'],
        'children': ['Version'],
        },
    'Version': {
        'parents': ['Project', 'Sequence', 'Shot', 'Take']
    }
}

DELETES = []
def _prnt(rec):
	#if rec.__tablename__=='Task':
	try:
		print 'Delete ' + unicode_hack(rec.__repr__())
	except:
		pass
	DELETES.append(rec)

def _unlink_parents(rec):
	typ = rec.__tablename__
	parents = config[typ]['parents']

	# todo: Is projectname, shotname etc unset when unlinking
	if 'Project' in parents:
		projectname_before = rec.projectname
		rec.project = None
		if hasattr(rec, 'projectname') and rec.projectname:
			print 'Error: projectname not set to NULL'
			rec.projectname = None
	if 'Sequence' in parents:
		rec.sequence = None
		if hasattr(rec, 'seqname'):
			rec.seqname = None
	if 'Asset' in parents: # only single
		rec.asset = None
		if hasattr(rec, 'assetname'):
			rec.assetname = None
	if 'Scene' in parents:
		rec.scene = None
		if hasattr(rec, 'scenename'):
			rec.scenename = None
	if 'Shot' in parents:
		if hasattr(rec, 'shot'):
			rec.shot = None
		elif hasattr(rec, 'shots'):
			rec.shots = []
		if hasattr(rec, 'shotname'):
			rec.shotname = None
	if 'Take' in parents:
		rec.take = None
		if hasattr(rec, 'takename'):
			rec.takename = None

def _retire_children(rec):
	typ = rec.__tablename__
	children = config[typ]['children']
	#parents = config[typ]['parents']
	if 'Note' in children:
		for x in rec.notes[:]:
			retire_note(x, False)
	if 'Task' in children:
		tasks = rec.tasks[:]
		for i, x in enumerate(tasks):
			retire_task(x, False)
	if 'Version' in children:
		for x in rec.versions[:]:
			retire_version(x, False)


def retire(entity_type, records):
	if not isinstance(records, list):
		records = [records]
	records = resolve_entities(entity_type, records)
##	table = TABLES[entity_type]
##	#from sqlalchemy.orm import subqueryload
##	#record = table.query().options(subqueryload('*')).filter(table.id==17453).all()
##	columns = []
##	if entity_type == 'Sequence':
##		columns = ['tasks','shots', 'notes']
##	if entity_type == 'Shot':
##		columns = ['tasks','versions', 'assets', 'sequence', 'notes']
##	elif entity_type=='Asset':
##		columns = ['tasks','files', 'notes']
##
##	records = table.find(table.id.in_(ids), joinedload=columns)

	for rec in records:
		if entity_type=='Asset':
			retire_asset(rec, commit=False)
		elif entity_type=='Sequence':
			retire_sequence(rec, commit=False)
		elif entity_type=='Shot':
			retire_shot(rec, commit=False)
		elif entity_type=='Take':
			retire_take(rec, commit=False)
		elif entity_type=='Task':
			retire_task(rec, commit=False)
		elif entity_type=='Note':
			retire_note(rec, commit=False)
		elif entity_type=='Version':
			retire_version(rec, commit=False)
		else:
			for r in records:
				r.retired = 1
	records[0].commit()


def retire_asset(rec, commit=True):
	rec = resolve_entity('Asset', rec)

	retire = Retired(entity_type = rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'project_id': rec.project_id,
	                         'tasks':  [x.id for x in rec.tasks],
	                         'notes':  [x.id for x in rec.notes],
	                         'scenes': [x.id for x in rec.scenes],
	                         'files': [x.id for x in rec.files],
	                         'shots':  [x.id for x in rec.shots],
	                         'environment': qshot.get_environment() })
	retire.add_to_session()
	_prnt(rec)

	_retire_children(rec)
	# GOD DAMN YOU, Jo Jurgens - this will delete a bunch of shots
	for shot in rec.shots[:]:
		print '\nSHOT: ',shot.code
		print shot.assets
		shot.assets.pop(shot.assets.index(rec))
		#shot.assets = shot.assets.pop(shot.assets.index(rec))
		print shot.assets


	for x in rec.files[:]:
		if not x.show_in_project_gallery:
			x.retired = True
	rec.project = None
	rec.retired = True
	rec.code =  rec.code+'(RETIRED)'
	rec.commit()


def retire_assetfile(rec, commit=True):
	rec = resolve_entity(qshot.ASSETFILE, rec)

	retire = Retired(entity_type = rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'project_id': rec.project_id,
	                         'asset':  rec.asset_id,
	                         'sequence':  rec.sequence_id,
	                         'shot':  rec.shot_id})
	retire.add_to_session()
	_prnt(rec)

	#for children in
	_unlink_parents(rec)
	rec.retired = True
	rec.code =  rec.code+'(RETIRED)'
	rec.commit()




def retire_sequence(rec, commit=True):
	rec = resolve_entity('Sequence', rec)

	retire = Retired(entity_type = rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'project_id': rec.project_id,
	                         'tasks':  [x.id for x in rec.tasks],
	                         'notes':  [x.id for x in rec.notes],
	                         'scenes': [x.id for x in rec.scenes],
	                         'assets': [x.id for x in rec.assets],
	                         'shots':  [x.id for x in rec.shots],
	                         'environment': qshot.get_environment()
	                         })
	retire.add_to_session()
	_prnt(rec)

	for s in rec.shots[:]:
		retire_shot(s, False)
	for t in rec.tasks[:]:
		retire_task(t, False)

	rec.project = None
	rec.retired = True
	rec.code =  rec.code+'(RETIRED)'
	rec.commit()


def retire_shot(rec, commit=True):
	rec = resolve_entity('Shot', rec)
	retire = Retired(entity_type = rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'sequence_id': rec.sequence_id,
	                         'tasks': [x.id for x in rec.tasks],
	                         'notes': [x.id for x in rec.notes],
	                         'versions': [x.id for x in rec.versions],
	                         'project_id': rec.project_id,
	                         'environment': qshot.get_environment() })
	retire.add_to_session()
	_prnt(rec)

	seqname = rec.seqname
	seq = rec.sequence
	assert rec in seq.shots
	#rec.sequence = None

	_unlink_parents(rec)

	assert rec not in seq.shots
	assert rec.seqname == None
	#retire.add_to_session()

	rec.retired = True
	rec.code =  rec.code+'(RETIRED)'

	_retire_children(rec)

	if commit:
		rec.commit()

def purge_shots(shots, purgeproject='solan3_purgatory'):
	purgeproject = resolve_entity('Project', purgeproject)
	shots = resolve('Shot', shots, joinedload=['versions','tasks','sequence'])
	purgeseqs = dict((q.code, q) for q in purgeproject.sequences)
	if not isinstance(shots, list):
		shots = [shots]
	for shot in shots: # shot = shots[0]
		if shot.seqname in purgeseqs:
			purgeseq = purgeseqs[shot.seqname]
		else:
			purgeseq = m.Sequence(shot.seqname, project=purgeproject)
			purgeseq.add_to_session()
			purgeseqs[shot.seqname] = purgeseq

		shot.sequence = purgeseq
		shot.project = purgeproject
		shot.assets = []

		for x in shot.versions:
			x.project = purgeproject
			x.sequence = purgeseq
		for x in shot.tasks:
			x.project = purgeproject
		for x in shot.takes:
			x.project = purgeproject
			x.sequence = purgeseq
		for x in shot.notes:
			x.project = purgeproject
		m.Shot.commit()

##if __name__=='__main__':
##	for x in [24774, 25528, 25510, 25368, 25536, 25487, 25521, 25488, 25607, 25444, 25445, 25462, 25362, 25181, 25356, 24734, 25167, 25527, 25496, 25157, 25533, 25646, 24729, 25361, 25393, 25531, 25532, 25534, 25958, 25493, 25156, 25355, 25443, 25076, 25513, 25600, 25165, 25582, 25460, 25448, 25063, 25440, 25461, 25465, 25447, 25047, 25081, 25168, 25502, 25446, 25373, 25449, 25441, 25663, 25043, 25580, 25044, 25174]:
##		purge_shot(x)
##if __name__=='__main__':
##	for x in [25922]:
##		purge_shot(x)
def retire_task(rec, commit=True):
	rec = resolve_entity('Task', rec)
	retire = Retired(entity_type=rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'asset_id': rec.asset_id,
	                         'shot_id': rec.shot_id,
	                         'sequence_id': rec.sequence_id,
	                         'usernames': rec.usernames,
	                         'users': [usr.id for usr in rec.users],
	                         'notes': [n.id for n in rec.notes],
	                         'project_id': rec.project_id,
	                         'environment': qshot.get_environment() })
	retire.add_to_session()
	_prnt(rec)

	rec.code =  rec.code+'(RETIRED)'
	rec.retired = True

	values_before = [rec.project, rec.asset, rec.shot, rec.usernames, rec.users]
	#values_before = [rec.project_id, rec.asset_id, rec.shot_id, rec.usernames, rec.users]
	rec.project = None
	rec.asset = None
	rec.sequence = None
	rec.shot = None
	rec.usernames = None
	rec.users = []

	for x in rec.notes[:]:
		retire_note(x, False)

	values_after = [rec.project, rec.asset, rec.shot, rec.usernames, rec.users]
	assert values_after == [None, None, None, '', []]

	if commit:
		rec.commit()


def retire_note(rec, commit=True):
	rec = resolve_entity('Note', rec)
	retire = Retired(entity_type=rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'author': rec.author,
	                         'shots':  [x.id for x in rec.shots],
	                         'assets': [x.id for x in rec.assets],
	                         'tasks':  [x.id for x in rec.tasks],
	                         'project_id': rec.project_id,
	                         'environment': qshot.get_environment() })
	retire.add_to_session()
	_prnt(rec)

	rec.code =  rec.code+'(RETIRED)'
	rec.author =  ''
	rec.retired = True
	rec.project = None
	rec.assets = []
	rec.shots = []
	rec.tasks = []

	if commit:
		rec.commit()



def retire_version(rec, commit=True):
	rec = resolve_entity('Version', rec)
	retire = Retired(entity_type=rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'sequence_id': rec.sequence_id,
	                         'shot_id': rec.shot_id,
	                         'take_id': rec.take_id,
	                         'project_id': rec.project_id,
	                         'environment': qshot.get_environment() })
	retire.add_to_session()
	_prnt(rec)

	if '(RETIRED)' not in rec.code:
		rec.code =  rec.code+'(RETIRED)'
	rec.retired = True
	before = [rec.project,rec.sequence,rec.shot,rec.take]
	_unlink_parents(rec)
	after = [rec.project,rec.sequence,rec.shot,rec.take]

	if commit:
		rec.commit()


def retire_take(rec, commit=True, totally=True):
	# todo 2015-10-19: retire versions?
	rec = resolve_entity('Take', rec)
	if totally:
		retire = Retired(entity_type = rec.__tablename__,
		                 entity_id = rec.id,
		                 code = rec.code,
		                 projectname = rec.projectname,
		                 data ={'shots': [x.id for x in rec.shots],
		                        'sequence': rec.sequence_id,
		                        #'notes': [x.id for x in rec.notes],
		                        'versions': [x.id for x in rec.versions],
		                        'project_id': rec.project_id,
		                        'environment': qshot.get_environment() })
		retire.add_to_session()
	_prnt(rec)

	_unlink_parents(rec)
	_retire_children(rec)

	rec.code =  rec.code+'(RETIRED)'
	rec.retired = True

	if commit:
		rec.commit()

	if totally:
		return retire
##if __name__=='__main__':
##	retire_take(4423)

def restore_take(id):
	from qshot.sql.model import Project, Sequence, Shot, Version, Take, Retired, or_
	retiree = Retired.query().filter(Retired.entity_type=='Take',
	                                 Retired.entity_id==id,
	                                 Retired.restored==False)

	retiree = retiree.one()
	take = Take.query_include_retired().filter(Take.id==id).one()

	take.project  = Project.find_one( Project.id  == retiree.data['project_id'])
	take.sequence = Sequence.find_one(Sequence.id == retiree.data['sequence'])
	take.shots    = Shot.find(Shot.id.in_(retiree.data['shots']))
	take.shotname = take.shots[0].code
	if retiree.data['versions']:
		take.versions = Version.find(Version.id.in_(retiree.data['versions']))
	retiree.restored = True
	take.retired = False
	take.code = take.code.replace('(RETIRED)','')
	take.commit()


def retire_message(entity_type, code, operation='delete', wrap_length=79):
	from qshot.lib.helpers import wordwrap
	if isinstance(code, basestring):
		code = [code]
	#s = ['','s'][len(code)>1]
	#this_these = ['this','these'][len(code)>1]
	#names = ', '.join(code)
	if operation=='delete':
		message = (
			"Are you sure you want to delete the {type}{s} <b>{names}</b>? "
			"<br>This can NOT be undone. "
			"<br><br>"
			"Any {children} linked to {this_these} {type} will be deleted as well."
			"<br><br>"
			"No files will be deleted on disk; it is only the database entries that are removed.")
	else:
		message = (
			"Are you sure you want to move the {type}{s} <b>{names}</b>? "
			"<br><br>"
			"Any {children} linked to {this_these} {type} will be moved as well.")

	if entity_type == 'Version':
		message = (
			"Are you sure you want to retire the {type}{s} <b>{names}</b>? This can NOT be undone. "
			"<br><br>"
			"No files will be deleted on disk; it is only the database entries that are removed.<br><br>"
			"Note that if the files remain on disk, this Version may pop up again automatically at a later point."
		)
	if entity_type in ('User','Note'):
		message = "Are you sure you want to retire the {type}{s} <b>{names}</b>? This can NOT be undone."
		if entity_type == 'Note':
			entity_type += ("<br><br>Doing this will remove the note for good. "
						    "This is not the same as closing a note.")
	if entity_type == 'Sequence':
		message += ("<br><br>Doing this will DELETE ALL SHOTS that are linked to {this_these} "
				    "sequence{s}, and all tasks, notes and versions that are linked "
				    "to those shots.")

## "The {type} will be unlinked from any {parents} it is currently linked to. "
##	parents = {'Asset': 'project, sequence and scenes',
##	           'Shot': 'project, sequence and scenes',
##	           'Take': 'shots',
##	           }
	children ={'Asset': 'tasks and notes',
		       'Sequence': 'shots, tasks and notes',
		       'Shot': 'versions, tasks and notes',
		       'Take': 'versions',}
	message = unicode(message).format(type = entity_type.lower(),
	                                  this_these = ['this','these'][len(code)>1],
	                                  s = ['','s'][len(code)>1],
	                                  names = ', '.join(code),
	                                  code = code,
	                                  children = children.get(entity_type,''))
	return wordwrap(message, wrap_length)

##if __name__=='__main__':
##	#takes = m.Take.find(m.Take.projectname=='solan2')
##	#for t in takes:
##	#	retire_take(t)
##	#asset = m.Asset.find_one(m.Asset.id==4837)
##	assets = m.Asset.find(m.Asset.retired==True, m.Asset.projectname=='knutsen')
##	for ass in assets:
##		for t in ass.tasks:
##			if not t.retired:
##				print ass.code, t.step, t.status
##			#retire_task(t)

"""
retire solan versions
if __name__=='__main__':
	# fix not properly retired shit
	from qshot.sql.model import Version, or_
	versions = Version.query(Version).filter(Version.step=='resize',
	                                         Version.projectname=='solan2')
	versions = versions.all()
	for v in versions:
		print v
		retire_version(v)
"""

##                                                or_(Take.projectname != None,
##                                                    Task.project_id != None,
##                                                    Task.shot_id != None)).all()
##
##for t in TASKS:
##	if t.projectname=='knutsen' and t.asset_id:
##		print t.code,t.id,t.project_id,t.shot_id
##		#t._metadata = str{'project_id',
##		#t.project_id =
##		retire_task(t)
##tit = TASKS[0]

"""
retire knutsen assets
if __name__=='__main__':
	from qshot.sql.model import Shot
##	shots = Shot.query_include_retired().filter(Shot.projectname=='knutsen',
##	                                            Shot.sequence_id!=None,
##	                                            Shot.retired==1)
	from qshot.sql.model import Asset
	assets = Asset.query_include_retired().filter(Asset.projectname=='knutsen',
	                                              Asset.project_id!=None,
	                                              Asset.retired==1)
	assets = assets.all()

	for s in assets:
		try:
			print s.code, s.tasks
		except:
			pass

	for s in assets:
		retire_asset(s)
"""

def restore_shots():
	from qshot.sql.model import Shot, Version, Retired, or_
	retards = Retired.query().filter(Retired.projectname=='hakkebakke',
	                                 Retired.entity_type=='Shot',
	                                 Retired.code.in_(['q003.0_s009.0','q003.0_s008.0',
	                                                   'q003.0_s007.0','q003.0_s006.0',
	                                                   'q003.0_s005.0','q003.0_s004.0',
	                                                   'q003.0_s003.0','q003.0_s002.0',
	                                                   'q003.0_s001.0','q001.0_s002.0']))
	for r in retards:
		print (r.projectname, r.entity_type, r.code)

	for r in retards:
		data = r.data
		shot = Shot.find_one(Shot.id==r.entity_id)
		shot.retired = False
		shot.code = shot.code.replace('(RETIRED)','')

		if data.get('project_id'):
			project = Project.find_one(Project.id==data['project_id'])
			shot.project = project
		if data.get('sequence_id'):
			sequence = Sequence.find_one(Sequence.id==data['sequence_id'])
			shot.sequence = sequence

	##	for k in ('project_id', 'sequence_id'):
	##		if k in data:
	##			print '   ',k,data[k]
	##			setattr(shot, k, data[k])
	##			shot.retired = False
	##			shot.code = shot.code.replace('(RETIRED)','')
		if data.get('versions'):
			version = Version.find_one(Version.id==data['versions'][0])
			version.shot = shot
			version.code = version.code.replace('(RETIRED)','')
			version.retired = False
			print shot.code, version
		r.restored = True
		Shot.commit()
		Shot

##if __name__=='__main__':
##	retireds = m.Version.query_include_retired(m.Version)\
##	    .filter(m.Version.retired==1, m.Version.shot_id!=None).all()
##	for v in retireds:
##		retire_version(v, False)
##	m.Version.commit()
##	retireds_version_take = m.Version.query_include_retired(m.Version)\
##	                                 .filter(m.Version.retired==1, m.Version.sequence!=None).all()
##	for v in retireds_version_take:
##		retire_version(v, False)
##	retireds_version_take
