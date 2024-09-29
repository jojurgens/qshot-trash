"""
Module for managing the retirement, restoration, and handling of Qshot database records.

Provides functionality to "retire" entities, which marks them as inactive
or archived in the database, and to restore them when necessary *not fully
supported). Additionally, utilities for handling the relationships between
entities, such as unlinking parents and retiring children, are provided.

Entities such as "Asset", "Shot", "TaskWork", "Version", and others have
specific logic for handling their retirement and restoration. The module
also manages entity relationships, ensuring that parent and child entities
are properly linked or unlinked as needed.

Note:
    - Retirement typically involves marking entities with a '(RETIRED)' tag in their code
      and setting a retired flag to True.
    - Restoration involves reverting these changes and relinking entities appropriately.

Attributes:
    config (dict): Configuration dict specifying the parent-child relationships of entities.
    DELETES (list): List to store entities that are to be deleted.
    LOG (logging.Logger): Logger instance for module logging.
"""
# todo 2015-09-04: Ensure no fuckups in the future if children can be linked to multiple things
from __future__ import print_function, absolute_import
from qshot.qsix import basestring

if __name__=='__main__':
	import sys
	import qshot
	import qshot.api.retire
	from qshot.sql.model import TaskWork
	#from qshot.sql import events
	#events.NO_EVENTS2 = True
	#qshot.api.retire.retire_task(312891) # nimesh avspass
	#qshot.api.retire.retire_task(312921) # nimesh avspass
	taskworks = [
	    TaskWork('qore project: None\Ferie, syk, etc\4 Ferie (Permanent employees only)\Karl\2023-04-04', hours=7.5, id=121118),
	    TaskWork('qore project: None\Ferie, syk, etc\4 Ferie (Permanent employees only)\Karl\2023-04-12', hours=7.5, id=121121),
	    TaskWork('qore project: None\Ferie, syk, etc\4 Ferie (Permanent employees only)\Karl\2023-04-14', hours=7.5, id=121123),
	    TaskWork('qore project: None\Ferie, syk, etc\4 Ferie (Permanent employees only)\Stian.t\2023-04-04', hours=7.5, id=121568),
	    TaskWork('qore project: None\Ferie, syk, etc\4 Ferie (Permanent employees only)\Stian.t\2023-04-12', hours=7.5, id=121571),
	    TaskWork('qore project: None\Ferie, syk, etc\4 Ferie (Permanent employees only)\Stian.t\2023-04-14', hours=7.5, id=121573),
	    TaskWork('qore project: None\Ferie, syk, etc\4 Ferie (Permanent employees only)\Yaprak\2023-04-04', hours=7.5, id=122677)
	]
	for tw in taskworks:
		qshot.api.retire.retire_taskwork(tw)
	sys.exit(0)

from qshot import loggers
import qshot
from qshot.sql.model import *
import qshot.sql.model as m
from qshot.sql.model import Retired
from qshot.lib.helpers import unicode_hack
from ._base import resolve_one, resolve_entities
from qshot.sql.schema import SCHEMA
from qshot.qsix import unicode

LOG = loggers.getLogger(__name__)

config = {
    'Asset': {
        'parents': ['Project'],
        'children': ['Note', 'Task', qshot.constants.GALLERY]
        },
    qshot.constants.GALLERY: {
        'parents': ['Project','Asset','Sequence','Shot']
        },
    'Sequence': {
        'parents': ['Project'],
        'children': ['Note', 'Task', 'Shot', 'Assetfile'] # 'Asset', 'Scene',
        },
    'Shot': {
        'parents': ['Project', 'Sequence', 'Scene'],
        'children': ['Note', 'Task', 'Version']
        },
    'Take': {
        'parents': ['Project', 'Sequence', 'Shot', 'Slate'],
        'children': ['Version'],
        },
    'TaskWork': {
        'parents': ['Task', 'User', 'TaskGroup'],
        },
    'Slate': {
        'parents': ['Project', 'Sequence', 'Shot', 'Asset',
					'Shotgroup', 'SmLightSetup'],
        'children': ['Take', 'Note', 'Assetfile'],
        },
    'Version': {
        'parents': ['Project', 'Sequence', 'Shot', 'Take']
    }
}

DELETES = []
def _prnt(rec):
	msg = unicode('Delete ' + unicode_hack(rec.__repr__()))
	LOG._log(loggers.INFO, msg, None)
	try:
		print(msg)
	except:
		print('Delete %s %i' % (rec.entity_type, rec.id))
	DELETES.append(rec)

def _unlink_parents(rec):
	"""Unlink parents from the given record based on the config."""
	typ = rec.__tablename__
	parents = config[typ]['parents'][:]
	UNLINKED = {}

	def unlink(enttype, cols_defaults):
		parents.pop(parents.index(enttype))
		for col, default in cols_defaults:
			if hasattr(rec, col):
				if getattr(rec, col) != default:
					UNLINKED[col] = rec[col]
					rec[col] = default

	if 'Project' in parents:
		parents.pop(parents.index('Project'))

		rec.project = None
		if hasattr(rec, 'projectname') and rec.projectname:
			print('Error: projectname not set to NULL')
			rec.projectname = None

	if 'Sequence' in parents:
		unlink('Sequence', [('sequence', None), ('sequences', []),
							('seqname', ''), ('seqnames', '')])

	if 'Asset' in parents:
		unlink('Asset', [('asset', None),('assets', []),
		                 ('assetname', ''), ('assetnames', '')])

	if 'Scene' in parents:
		unlink('Scene', [('scene', None),('scenes', []),
		                 ('scenename', ''), ('scenenames', '')])

	if 'Shot' in parents:
		unlink('Shot', [('shot', None), ('shots', []),
						('shotname', ''), ('shotnames', '')])

	if 'Take' in parents:
		unlink('Take', [('take', None),('takes', []),
		                ('takename', ''), ('takenames', '')])

	if 'SmLightSetup' in parents:
		# remove from rec.smlightsetup.slatenames
		unlink('SmLightSetup', [('smlightsetup', None), ('hdri', '')])

	if 'Shotgroup' in parents:
		parents.pop(parents.index('Shotgroup'))
		if rec.shotgroups:
			UNLINKED['shotgroups'] = rec.shotgroups
			rec.shotgroups = []

	if 'Slate' in parents:
		if rec.entity_type=='Take':
			slate = rec.slate
			rec.slate = None
			from qshot.api.slate import _set_name_and_count_columns
			_set_name_and_count_columns(slate, 'takes', commit=False)
		else:
			raise NotImplemented('Dont know how to disconnect %s on takes' % rec.entity_type)

##	for col in rec.columns(columns=False):
##		if col not in config[typ]['children'].lower()+'s' and getattr(rec, col):
##			print('Stil relation on %s: %s' % (col, rec[col]))

	if parents:
		qshot.RAISE_HELL('Cant disconnect unknown parent type: %s' % parents)



def _retire_children(rec):
	"""Retire all children of the given record based on the config."""
	typ = rec.__tablename__
	children = config[typ]['children'][:]

	if 'Note' in children:
		children.pop(children.index('Note'))
		for x in rec.notes[:]:
			retire_note(x, False)

	if 'Task' in children:
		children.pop(children.index('Task'))
		tasks = rec.tasks[:]
		for i, x in enumerate(tasks):
			retire_task(x, False)

	if 'Version' in children:
		children.pop(children.index('Version'))
		for x in rec.versions[:]:
			retire_version(x, False)

	if 'Assetfile' in children:
		children.pop(children.index('Assetfile'))
		for x in rec.files[:]:
			retire_assetfile(x, False)

	if 'Take' in children:
		children.pop(children.index('Take'))
		for x in rec.takes[:]:
			retire_take(x, False)

	if 'Shot' in children:
		children.pop(children.index('Shot'))
		for x in rec.shots[:]:
			retire_shot(x, False)

	if children:
		qshot.RAISE_HELL('Cant retire unknown child type: %s' % children)


def retire(entity_type, records, force=False, error_callback=None):
	"""Retire a set of records of a specified entity type."""
	if not isinstance(records, list):
		records = [records]
	records = resolve_entities(entity_type, records)

	for rec in records:
		if entity_type=='Asset':
			retire_asset(rec, commit=False)
		elif entity_type=='Sequence':
			retire_sequence(rec, commit=False)
		elif entity_type=='Shot':
			retire_shot(rec, commit=False)
		elif entity_type=='Take':
			retire_take(rec, commit=False)
		elif entity_type=='Slate':
			retire_slate(rec, commit=False, force=force)
		elif entity_type=='ColumnSchema':
			retire_columnschema(rec, commit=False)
		elif entity_type=='Task':
			retire_task(rec, commit=False)
		elif entity_type=='Note':
			retire_note(rec, commit=False)
		elif entity_type=='Version':
			retire_version(rec, commit=False)
		elif entity_type=='TaskWork':
			retire_taskwork(rec, commit=False)
		elif entity_type=='TaskGroup':
			retire_taskgroup(rec, commit=False, error_callback=error_callback)
		elif entity_type=='ColumnSchema':
			retire_columnschema(rec, commit=False)
		elif entity_type in ('Config', 'Computer'):
			retire_something(rec, commit=False)

	records[0].commit(catch_errors=False)
	return records


def retire_something(rec, commit=True):
	rec = resolve_one(rec.__tablename__, rec)

	retiree = Retired(
	    entity_type = rec.__tablename__,
	    entity_id = rec.id,
	    code = rec.code,
	    projectname = getattr(rec, 'projectname', None),
	    data = {
	        #'project_id': getattr(rec, 'project_id')
	        'environment': qshot.get_environment(minimal=True)
	    }
	)
	from qshot.sql.util.introspect import get_relationship_type
	relationships = rec.columns(relationships=True, columns=False)

	for name, col in relationships.items():
		value = getattr(rec, name)
		if value is not None:
			if isinstance(value, list):
				retiree['data'][name] = [x.id for x in value]
				rec[name] = []
			else:
				retiree['data'][name] = value.id
				rec[name] = None
	retiree.add_to_session()
	_prnt(rec)

	rec.code =  rec.code+'(RETIRED)'
	rec.retired = True
	if commit:
		rec.commit(catch_errors=False)
	return rec


def retire_asset(rec, commit=True):
	rec = resolve_one('Asset', rec)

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
	                         'environment': qshot.get_environment(minimal=True) })
	retire.add_to_session()
	_prnt(rec)

	_retire_children(rec)

	# GOD DAMN YOU, Jo Jurgens - this will delete a bunch of shots
	for shot in rec.shots[:]:
		print('\nSHOT: %s' % shot.code)
		print(shot.assets)
		shot.assets.pop(shot.assets.index(rec))
		#shot.assets = shot.assets.pop(shot.assets.index(rec))
		print(shot.assets)


	for x in rec.files[:]:
		if not x.show_in_project_gallery:
			x.retired = True
	rec.project = None
	rec.retired = True
	rec.code =  rec.code+'(RETIRED)'
	rec.commit(catch_errors=False)


def retire_assetfile(rec, commit=True):
	rec = resolve_one(qshot.constants.GALLERY, rec)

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

	_unlink_parents(rec)
	rec.retired = True
	rec.code =  rec.code+'(RETIRED)'
	rec.commit(catch_errors=False)


def retire_sequence(rec, commit=True):
	# Fixme: Use retire_children()
	rec = resolve_one('Sequence', rec)

	retire = Retired(entity_type = rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'project_id': rec.project_id,
	                         'assets': [x.id for x in rec.assets],
	                         'tasks':  [x.id for x in rec.tasks],
	                         'notes':  [x.id for x in rec.notes],
	                         'scenes': [x.id for x in rec.scenes],
	                         'shots':  [x.id for x in rec.shots],
	                         'environment': qshot.get_environment(minimal=True)
	                         })
	retire.add_to_session()
	_prnt(rec)

	_retire_children(rec)

	rec.assets = []
	rec.project = None
	rec.retired = True
	rec.code =  rec.code+'(RETIRED)'
	if commit:
		rec.commit(catch_errors=False)

def restore_version(version_id, commit=True):
    #   'parents': ['Project', 'Sequence', 'Scene'],
	#   'children': ['Note', 'Task', 'Version']

	record = Version.find_one(Version.id==version_id)
	retiree = Retired.find_one(Retired.entity_id==version_id,
							   Retired.entity_type=='Version')
	data = retiree.data

	record.project  = Project.find_one(Project.id==data['project_id'])
	record.sequence = Sequence.find_one(Sequence.id==data['sequence_id'])
	record.shot     = Shot.find_one(Shot.id==data['shot_id'])
	record.code     =  record.code.replace('(RETIRED)', '').strip()
	record.retired = False
	retiree.restored = True
	if commit:
		record.commit()


def retire_shot(rec, commit=True):
	rec = resolve_one('Shot', rec)
	retire = Retired(entity_type = rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'sequence_id': rec.sequence_id,
	                         'tasks': [x.id for x in rec.tasks],
	                         'notes': [x.id for x in rec.notes],
	                         'versions': [x.id for x in rec.versions],
							 'project_id': rec.project_id,
	                         'environment': qshot.get_environment(minimal=True) })
	if hasattr(rec, 'scene_id'):
		retire.data['scene_id'] = rec.scene_id
	retire.add_to_session()
	_prnt(rec)

	seq = rec.sequence
	if seq:
		assert rec in seq.shots
	##rec.sequence = None

	_unlink_parents(rec)

	# old subshots functionality. Deprecated
	####if rec.parent:
	####	rec.parent
	##parent = rec.parent
    ##
	##rec.parent = None
	##rec.children = []
	if seq:
		assert rec not in seq.shots
	assert not rec.seqname
	#retire.add_to_session()

	rec.retired = True
	rec.code =  rec.code+'(RETIRED)'

	_retire_children(rec)

	if commit:
		rec.commit(catch_errors=False)

def restore_shot(shot_id):
    #   'parents': ['Project', 'Sequence', 'Scene'],
	#   'children': ['Note', 'Task', 'Version']

	record = Shot.find_one(Shot.id==shot_id)
	retiree = Retired.find_one(Retired.entity_id==shot_id,
							   Retired.entity_type=='Shot')
	data = retiree.data

	record.project  = Project.find_one(Project.id==data['project_id'])
	record.sequence = Sequence.find_one(Sequence.id==data['sequence_id'])
	if data['scene_id']:
		record.scene    = Scene.find_one(Scene.id==data['scene_id'])
	record.code     =  record.code.replace('(RETIRED)', '').strip()
	record.retired = False
	retiree.restored = True

	if data['versions']:
		versions = Version.find(Version.id.in_(data['versions']), include_retired=True)
		for x in versions:
			restore_version(x.id, commit=False)

	#if data['notes']
	if data['tasks']:
		tasks = Task.find(Task.id.in_(data['tasks']), include_retired=True)
		for x in tasks:
			restore_task(x.id, commit=False)

	record.commit()

def purge_shots(shots, purgeproject='solan3_purgatory'):
	purgeproject = resolve_one('Project', purgeproject)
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
		m.Shot.commit(catch_errors=False)

class RetireEntity(object):
	def __init__(self, id):
		#self.record = resolve_one(self.entity_type, record)
		self.table = m.TABLES[self.entity_type]
		if isinstance(id, self.table):
			self.record = id
		else:
			self.record = self.table.query(include_retired=True,
			                               precommit=False)\
			                        .filter(self.table.id==id).one()

		self.columns = self._columns()
		self._debug = {'before': {}, 'after': {}}

	def _get_data(self):
		data = self._get_column_values()
		data['environment'] = qshot.get_environment(minimal=True)
		return data

	def _get_column_values(self):
		data = {}
		for col, default_value, options in self.columns:
			if options.get('o2m'):
				col = col+'_id'
				value = getattr(self.record, col)
			elif options.get('m2m'):
				value = [x.id for x in getattr(self.record, col)]
			else:
				value = getattr(self.record, col)

			self._debug['before'][col] = value
			data[col] = value
			#setattr(self.record, col, value)
		return data

	def _unset_values(self):
		rec = self.record
		rec.code =  rec.code+'(RETIRED)'
		rec.retired = True

		for col, default_value, options in self.columns:
			if options.get('retire_children'):
				func = options['retire_children']
				for x in getattr(rec, col):
					func(x, False)
					assert getattr(self.record, col) == default_value
			elif rec[col] != default_value:
				setattr(rec, col, default_value)

	def _create_retiree(self, add_to_session=True, **kwargs):
		rec = self.record
		retiree = Retired(
		    entity_type = self.entity_type,
		    entity_id   = rec.id,
		    code        = rec.code,
		    projectname = rec.projectname,
		    data        = kwargs
		)
		if add_to_session:
			retiree.add_to_session()
		return retiree

	def get_retiree(self):
		try:
			retiree = Retired.query()\
				             .filter(Retired.entity_type==self.entity_type,
				                     Retired.entity_id==self.record.id,
				                     Retired.restored==False)
			retiree = retiree.one()
			return retiree
		except:
			pass


class RetireTask(RetireEntity):
	entity_type = 'Task'

	# FixMe 2022: Should we retire notes when retiring tasks?
	# Or keep the note linked to the entity...
	retire_notes = False

	def _columns(self):
		columns = [
		    ('taskgroup',   None, {'o2m': True, 'link_type': 'TaskGroup'}),
		    #('taskwork',    None, {'m2o': True, 'link_type': 'TaskWork'}),
		    ('usernames',   ''  , {}),
		    ('asset',       None, {'o2m': True, 'link_type': 'Asset'}),
		    ('shot',        None, {'o2m': True, 'link_type': 'Shot'}),
		    ('scene',       None, {'o2m': True, 'link_type': 'Scene'}),
		    ('sequence',    None, {'o2m': True, 'link_type': 'Sequence'}),
		    ('project',     None, {'o2m': True, 'link_type': 'Project'}),
		    ('files',       []  , {'m2m': True, 'link_type': 'Assetfile'})
		]
		if self.retire_notes:
		    # FixMe 2022: Should we retire notes when retiring tasks?
		    # Or keep the note linked to the entity...
			columns.append((
			    'notes', [], { 'm2m': True, 'link_type': 'Note','retire_children': retire_note}
			))
		return columns

	def retire(self, commit=True, raise_if_retired=True):
		rec = self.record

		if self.record.retired:
			msg = 'Record %s is retired already' % rec
			try:
				raise qshot.exc.QshotError(msg)
			except:
				print(msg)
				qshot.report_exception()
			# Do the rest to get it properkly retired, since apperantly it's still connected to something

		# disconnect users first, some weird stuff happening otherwise
		# sqlalchemy.exc.OperationalError: (raised as a result of Query-invoked autoflush;
		#     consider using a session.no_autoflush block if this flush is occurring prematurely)
		if rec.taskgroup:
			if rec.taskwork:
				raise qshot.exc.QshotError('Task has timelog entries')
		usernames = rec.usernames
		rec.users = []
		rec.commit()

		self.data = self._get_data()
		self.data['usernames'] = usernames
		retiree = self._create_retiree(**self.data)

		DEBUG = {
			'before': [
		        rec.project, rec.asset, rec.shot,
		        rec.usernames, rec.users, rec.users[:],
		        rec.files, rec.taskgroup, rec.taskwork[:]
		    ]
		}
		self._unset_values() #FIXME: Figure out how to deal with notes that are linked to multiple things
		DEBUG['values_after'] = [
		    rec.project, rec.asset, rec.shot,
		    rec.usernames, rec.users, rec.users,
		    rec.files, rec.taskgroup, rec.taskwork
		]
		assert not any(DEBUG['values_after'])

		if commit:
			rec.commit(catch_errors=False)
		return retiree

	def restore(self, commit=True):
		retiree = self.get_retiree()
		if not retiree:
			print('Found no retiree')
			return
		if retiree.restored:
			raise qshot.exc.QshotError('Record is retired already')
		data = retiree.data

		self._restore_values(data)
		retiree.restored = True
		self.record.retired = False
		self.record.code = self.record.code.replace('(RETIRED)','')
		for n in self.record.notes:
			n.code = n.code.replace('(RETIRED)','')

		if commit:
			task.commit(catch_errors=False)

	def _restore_values(self, data):
		record = self.record
		for col, d, options in self.columns:
			if options.get('o2m') or options.get('o2m'):
				if data.get(col+'_id'):
					link_id = data.get(col+'_id')
					if link_id:
						table = m.TABLES[options['link_type']]
						linked_record = table.find(table.id==link_id) # what if linked_record is retired?
						if linked_record and record[col] != linked_record:
							setattr(record, col, linked_record[0])
			elif options.get('m2m'):
				if data.get(col):
					table = m.TABLES[options['link_type']]
					linked_records = table.find(table.id.in_(data[col]))
					current_value = record[col]
					if current_value != linked_records:
						setattr(table, col, linked_records)
			elif data.get(col) is not None:
				current_value = record[col]
				retiree_value = data[col]
				if current_value != retiree_value:
					setattr(record, col, retiree_value)

def retire_task(record, commit=True, raise_if_retired=True):
	ret = RetireTask(record)
	ret.retire(commit, raise_if_retired)
	return ret

def restore_task(record, commit=True):
	ret = RetireTask(record)
	ret.restore(commit)
	return ret


def retire_taskwork(rec, commit=True):
	rec = resolve_one('TaskWork', rec, precommit=False) # type: m.TaskWork
	if (rec.hours or 0) > 0:
		raise Exception('Cannot retire taskwork records that have hours')
	#if rec.retired:
	#	# Some things were missing from the retire TaskWork function initially,
	#	# so keep on retiring it, but don't create a new retire record.
	#	# Oh no, never mind. Ran into problems with picke protocols here. Not worth the hassle
	#	retiree = Retired.find(Retired.entity_id==rec.id, Retired.entity_type=='TaskWork')
	#	if retiree:
	#		data = retiree.data
	#		for k in ('project_id', 'task_id', 'user_id', 'taskgroup_id'):
	#			if rec[k]:
	#				data[k] = rec[k]
	#		retiree.data = data
	#else:
	retiree = Retired(
        entity_type = rec.__tablename__,
        entity_id   = rec.id,
        code        = rec.code,
        projectname = rec.projectname,
        data = {
            'project_id':  rec.project_id,
            'task_id':     rec.task_id,
            'user_id':     rec.user_id,
            'taskgroup_id': rec.taskgroup_id,
            'environment': qshot.get_environment(minimal=True)
        },
        add_to_session = True
    )
	rec.project = None
	rec.task = None
	rec.taskgroup = None
	rec.user = None
	rec.retired = True
	if '(RETIRED)' not in rec.code:
		rec.code += '(RETIRED)'
	if commit:
		rec.commit(catch_errors=False)
	return retiree

def retire_taskgroup(rec, commit=True, force=False, error_callback=None):
	rec = resolve_one('TaskGroup', rec) # type: m.TaskGroup

	errors = []
	has_hours = [tw for tw in rec.taskwork if tw.hours and not tw.retired]
	if has_hours and not force:
		errors.append(
		    u'Activity %s cannot be deleted, as it has hour entries.' % rec.label
		)
	if rec.tasks:
		errors.append(
		    u'Activity %s cannot be deleted as it is connected to a task.' % rec.label
		)

	if errors:
		if error_callback:
			error_callback('\n'.join(errors))
			return
		elif not force:
			raise Exception('\n'.join(errors))

	retiree = Retired(
	    entity_type = rec.__tablename__,
	    entity_id   = rec.id,
	    code        = rec.code,
	    projectname = rec.projectname,
	    data = {
	        'project_id':  rec.project_id,
	        'taskgroupdefault_id': rec.taskgroupdefault_id,
	        'taskwork_ids': [tw.id for tw in rec.taskwork],
	        'taskgroupdefault_id': rec.taskgroupdefault_id,
	        'environment': qshot.get_environment(minimal=True)
	    }
	)
	retiree.add_to_session()

	for tw in rec.taskwork:
		retire_taskwork(tw, commit=False)
	rec.project = None
	rec.taskgroupdefault = None
	rec.tasks = []
	rec.retired = True
	if commit:
		rec.commit()
	return retiree


def retire_empty_taskworks():
	import qshot
	import qshot.api.retire
	from qshot.sql import events
	events.NO_EVENTS2 = True
	from qshot.sql.helpers import _sq_exe, replace_sessions
	_sq_exe("select id from shot where id=0")
	taskwoeks = _sq_exe('''
	        select code,`taskgroup_name`,`taskgroup_id`,`task_id`,hours,comment,`debug`,`id`,retired, date,
            DATE_FORMAT(date, '%W') AS day_name
	        from taskwork
	        where retired=0
	           and (hours = 0 or hours is null)
	           and `date` < '2023-09-01'
	           and (comment is null or comment in ('grrr', '', '-', 'qclock trigger', 'x', 'grrr'))'''
	)# in ('grrr', '', '-', 'qclock trigger', 'x', 'grrr'))
	for tw in taskwoeks:
		assert not tw['hours'], 'hours'
		assert not tw['retired'], 'retired'
##		assert not (tw['comment'] or '').strip(), ('comment', tw['comment'])
		qshot.api.retire.retire_taskwork(tw['id'], commit=True)


def retire_note(rec, commit=True):
	# TODO: If retiring a parent entity - how to deal with retiring notes that
	# may be linked to more than one entity. For example, what if we're retiring
	# a shot, and a note is linked to it, but also to a sequence? Liekwise with
	# notes on shots/versions, assets/assetfiles etc
	rec = resolve_one('Note', rec)
	retire = Retired(entity_type=rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'author': rec.author,
	                         'shots':      [x.id for x in rec.shots],
	                         'assets':     [x.id for x in rec.assets],
	                         'tasks':      [x.id for x in rec.tasks],
	                         'assetfiles': [x.id for x in rec.assetfiles],
	                         'movies':     [x.id for x in rec.movies],
	                         'scenes':     [x.id for x in rec.scenes],
	                         'slates':     [x.id for x in rec.slates],
	                         'sequences':  [x.id for x in rec.sequences],
	                         'takes':      [x.id for x in rec.takes],
	                         'versions':   [x.id for x in rec.versions],
	                         'project_id': rec.project_id,
	                         'environment': qshot.get_environment(minimal=True) })
	retire.add_to_session()
	_prnt(rec)

	rec.code =  rec.code+'(RETIRED)'
	rec.author =  ''
	rec.retired = True
	rec.project = None

	for col in ['assetfiles',
	            'assets',
	            'movies',
	            'scenes',
	            'sequences',
	            'shots',
	            'takes',
	            'tasks',
	            'slates',
	            'versions']:
		#col = getattr(rec, 'shots')
		if rec[col]:
			rec[col] = []

	if commit:
		rec.commit(catch_errors=False)



def retire_version(rec, commit=True):
	rec = resolve_one('Version', rec)
	retire = Retired(entity_type=rec.__tablename__,
	                 entity_id = rec.id,
	                 code = rec.code,
	                 projectname = rec.projectname,
	                 data = {'sequence_id': rec.sequence_id,
	                         'shot_id': rec.shot_id,
	                         'take_id': rec.take_id,
	                         'project_id': rec.project_id,
	                         'environment': qshot.get_environment(minimal=True) })
	retire.add_to_session()
	_prnt(rec)

	if '(RETIRED)' not in rec.code:
		rec.code =  rec.code+'(RETIRED)'
	rec.retired = True
	before = [rec.project,rec.sequence,rec.shot,rec.take]
	_unlink_parents(rec)
	after = [rec.project,rec.sequence,rec.shot,rec.take]

	if commit:
		rec.commit(catch_errors=False)


def retire_take(rec, commit=True, totally=True):
	# todo 2015-10-19: retire versions?
	rec = resolve_one('Take', rec)
	if totally:
		retire = Retired(entity_type = rec.__tablename__,
		                 entity_id = rec.id,
		                 code = rec.code,
		                 projectname = rec.projectname,
		                 data ={'shots': [x.id for x in rec.shots],
		                        'sequence': rec.sequence_id,
		                        'notes': [x.id for x in rec.notes],
		                        'slate_id': rec.slate_id,
		                        'versions': [x.id for x in rec.versions],
		                        'project_id': rec.project_id,
		                        'environment': qshot.get_environment(minimal=True) })
		retire.add_to_session()
	_prnt(rec)

	_unlink_parents(rec)
	_retire_children(rec)

	rec.code =  rec.code+'(RETIRED)'
	rec.retired = True

	if commit:
		rec.commit(catch_errors=False)

	if totally:
		return retire


def retire_slate(rec, commit=True, force=False):
	rec = resolve_one('Slate', rec)
	if rec.takes and not force:
		if not all([t.retired for t in rec.takes]):
			raise Exception('Cannot retire a slate that has takes')
	retire = Retired(entity_type = rec.__tablename__,
					 entity_id = rec.id,
					 code = rec.code,
					 projectname = rec.projectname,
					 data = {
						 'shots': [x.id for x in rec.shots],
						 'assets': [x.id for x in rec.assets],
						 'takes': [x.id for x in rec.takes],
						 'sequences': [x.id for x in rec.sequences],
						 'files': rec.files,
						 'shotgroups': rec.shotgroups,
						 'smlightsetup': rec.smlightsetup_id,
						 'project': rec.project_id,
						 'notes': [x.id for x in rec.notes],
						 'tasks': [x.id for x in rec.tasks],
						 'environment': qshot.get_environment(minimal=True) })
	retire.add_to_session()
	_prnt(rec)
	shots = rec.shots

	_unlink_parents(rec)
	_retire_children(rec)
	rec.code =  rec.code+'(RETIRED)'
	rec.retired = True

	from qshot.api import slate
	for s in shots:
		slate._set_shot_slatenames_slatecount(s)

	for shot in shots: # shot = shots[0]
		shot.slatenames = ' '.join([sl.code for sl in shot.slates])
		shot.slate_count = len(shot.slates)

	if commit:
		rec.commit(catch_errors=False)

	return retire


def restore_take(id):
	from qshot.sql.model import Project, Sequence, Shot, Version, Take, Retired, or_
	retiree = Retired.query().filter(Retired.entity_type=='Take',
	                                 Retired.entity_id==id,
	                                 Retired.restored==False)

	retiree = retiree.one()
	take = Take.query(include_retired=True).filter(Take.id==id).one()

	take.project  = Project.find_one( Project.id  == retiree.data['project_id'])
	take.sequence = Sequence.find_one(Sequence.id == retiree.data['sequence'])
	take.shots    = Shot.find(Shot.id.in_(retiree.data['shots']))
	take.shotname = take.shots[0].code
	if retiree.data['versions']:
		take.versions = Version.find(Version.id.in_(retiree.data['versions']))
	retiree.restored = True
	take.retired = False
	take.code = take.code.replace('(RETIRED)','')
	take.commit(catch_errors=False)

def	retire_columnschema(rec, commit=True):
	rec.code += '(RETIRED)'
	rec.retired = True
	for col in rec.customcolumns:
		col.retired = True
		col.code += '(RETIRED)'
	if commit:
		rec.commit()

def retire_message(entity_type, code, operation='delete', wrap_length=79):
	from qshot.api._base import verbose_name
	from qshot.lib.helpers import wordwrap
	if isinstance(code, basestring):
		code = [code]

	children = {
	    'Asset':    'tasks and notes',
	    'Sequence': 'shots, tasks and notes',
	    'Shot':     'versions, tasks and notes',
	    'Take':     'versions',
	    'Slate':    'takes and shoot versions',
	    'TaskGroup':  'time logs',
	    'TaskWork':  ''
	}

	string_formatting = {
	    'type':       verbose_name(entity_type, len(code)!=1).lower(),
	    'this_these': ['this', 'these'][len(code)>1],
	    'it_them':    ['it', 'them'][len(code)>1],
	    's':          ['', 's'][len(code)>1],
	    'ies':        ['y', 'ies'][len(code)>1],
	    'names':      ', '.join(code),
	    'code':       code,
	    'children': children.get(entity_type,'')
	}

	if entity_type=='ColumnSchema':
		return (
		    'Are you sure you want to delete {this_these} column{s}?'
		    ' The data on {it_them} will remain in the database, but you will'
		    ' have to ask pipe nicely to bring {it_them} back.'
		    '<br><br>'
		    'Note that you can turn off \'Visible\nin Gui\' on columns, '
		    ' in which case they will still exist, but will no longer be '
		    ' shown in the Qshot gui.'.format(**string_formatting)
		)
	if operation=='delete':
		message = (
			"Are you sure you want to delete the {type} <b>{names}</b>? "
			"<br>This can NOT be undone. "
			"<br><br>"
			"Any {children} linked to {this_these} {type} will be deleted as well."
			"<br><br>"
			"No files will be deleted on disk; it is only the database entries that are removed."
		)
	else:
		message = (
			"Are you sure you want to move the {type} <b>{names}</b>? "
			"<br><br>"
			"Any {children} linked to {this_these} {type} will be moved as well."
		)

	if entity_type == 'Version':
		message = (
			"Are you sure you want to retire the {type}{s} <b>{names}</b>? This can NOT be undone. "
			"<br><br>"
			"No files will be deleted on disk; it is only the database entries that are removed.<br><br>"
			"Note that if the files remain on disk, this Version may pop up again automatically at a later point."
		)
	if entity_type in ('User', 'Note'):
		message = "Are you sure you want to delete the {type}{s} <b>{names}</b>? This can NOT be undone."
		if entity_type == 'Note':
			entity_type += ("<br><br>Doing this will remove the note for good. "
						    "This is not the same as closing a note.")
	if entity_type == 'Sequence':
		message += (
		    "<br><br>Doing this will DELETE all shots that are linked to {this_these} "
		    "sequence{s}, and all tasks, notes and versions that are linked "
		    "to those shots. So please think hard - are you absolutely bloody sure?"
		)
	if entity_type in ('TaskWork', 'Taskwork'):
		message = (
			"Are you sure you want to delete the hour entr{ies} <br><b>{names}</b>? "
			"<br>This can NOT be undone. "
		)
		string_formatting['names'] = '<br>'.join(code)

##	if entity_type == 'Slate':
##		message += ("<br><br>Doing this will DELETE all takes and shoot versions"
##					" that are linked to {this_these}"
##				    " slates{s} - as well as tasks, notes and gallery items that are linked"
##				    " to those shots. Any link to {this_these} slates{s} will be removed"
##					" from shots, sequences, assets")

## "The {type} will be unlinked from any {parents} it is currently linked to. "
##	parents = {'Asset': 'project, sequence and scenes',
##	           'Shot': 'project, sequence and scenes',
##	           'Take': 'shots',
##	           }
	message = unicode(message).format(**string_formatting)
	return wordwrap(message, wrap_length)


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
		print('%s %s %s' %  (r.projectname, r.entity_type, r.code))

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
	##			print('   ',k,data[k]
	##			setattr(shot, k, data[k])
	##			shot.retired = False
	##			shot.code = shot.code.replace('(RETIRED)','')
		if data.get('versions'):
			version = Version.find_one(Version.id==data['versions'][0])
			version.shot = shot
			version.code = version.code.replace('(RETIRED)','')
			version.retired = False
			print(shot.code, version)
		r.restored = True
		Shot.commit(catch_errors=False)
"""

"""
def fix_retired_tasks(entities):
	dirty = False
	for x in entities:
		#tasks.extend(s.tasks)
		for t in x.tasks:
			if t.retired:
				if t._metadata:
					metadata = ev al(t._metadata)
				else:
					metadata = {}
				if isinstance(metadata, list):
					# Huh?
					metadata = {
					    'old_metadata': metadata
					}
				metadata.update({'retire_error': {'link_type': t.link_type,
				                                  'project':   t.project_id,
				                                  'asset':     t.asset_id,
				                                  'sequence':  t.sequence_id,
				                                  'shot':      t.shot_id,
				                                  'notes':     [x.id for x in t.notes]}})
				print(t)
				print(metadata)
				print()
				t.project = None
				t.shot = None
				t.asset = None
				t.sequence = None
				if t.notes:
					t.notes = []
					print('task has notes:', [x.id for x in t.notes])
				dirty = True
	return dirty
"""

__all__ = sorted([
    x for x in globals().copy()
    if x.startswith('retire')
    or x.startswith('purge')
    or x.startswith('restore')
])
