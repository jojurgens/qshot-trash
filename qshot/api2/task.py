from __future__ import absolute_import
import time, sys
from datetime import datetime

if __name__=='__main__':
	import _qshot_bootstrap
	_qshot_bootstrap.setup_test_environment()
	import qshot.api.task as this


	import qshot.sql
	import qshot.sql.model as m
	import qshot.api as api
	qshot.sql.use_sqlite()

	project = m.Project('my_movie')
	user = m.User('bobby')
	asset = m.Asset('thing', type='Prop', project=project)
	asset.add_to_session(commit=True)

	task = api._create_task(
		{'entity_type': 'Asset', 'id': asset.id},
		step='model', artist=user, bid_days=12, priroty=22
	)

	this.create(1)
	sys.exit(0)

from qshot.qsix import basestring, long

__all__ = [
	'create', 'create_task', 'update', 'find_or_create', 'push_priority_to_tasks', 'linked_entity'
]



import qshot
from qshot import NULL
from qshot import constants as c
import qshot.sql.model as m
Task = m.Task

from . import _base as base
from . import _base
from . import entitylist as api_entitylist
from . import validators

from .update import _set_record_value
from qshot import loggers
LOG = loggers.getLogger(__name__)
_AUTO_ADD_TO_SESSION = False

if qshot.TYPE_CHECKING:
	from .typehint_helpers import *


_create_task = create_task = lambda *x, **xx: create(*x, **xx)

def create(
	    entity, # ResolvableAsset | ResolvableSequence | ResolvableShot
	    step = '',
	    status = 'wtg',
	    artist = None, # type: ResolvableUser | ResolvableUser
	    code = '',
	    start_date = None, # type: op[datetime]
	    due_date = None, # type: op[datetime]
	    bid_days = None, # type: op[float]
	    days_adjust = None, # type: op[float]
	    priority = None, # type: op[int]
	    project = None, # type: op[ProjectEntity] # redundant
		taskgroup = None, # type: ResolvableTaskGroup
		pj = '', # Projectable uuId
	    pipeline_task = True,
	    add_to_session = _AUTO_ADD_TO_SESSION,
		check_exists = True,
		raise_if_exists = True,
	    commit =  True,
	    **kw
	):
	# Unfinished doc string at end of this file
	# TODO 2017-12-30:
	"""
    * is link_type set correctly? By model?
    * cleanup checking that no args are None,'',-1,qshot._NO_VALUE -
      `_check_input_arguments()` does this, but not for all args
	"""
	LOG.info('create task')

	# ..........................................................................
	# Cleanup/validate input arguments
	data = {
		'bid_days': bid_days,
		'days_adjust': days_adjust,
		'pj': pj,
		'priority': priority,
		'status': status,
		'step': step,
	}
	data.update(kw)
	del status, bid_days, days_adjust, priority, pj, kw
	for k, v in data.copy().items():
		if v in (None, ''):
			data.pop(k)

	# Make sure all other args are actual columns on Task
	validators.validate_columns_exist('Task', data.keys(), raise_exception=True)

	# Assert that value types match types expected by the table schema
	validators.validate_types('Task', data, allow_lazy_ass_conversion=False)
	data.pop('step', '')

	if pipeline_task:
		if not entity:
			raise qshot.exc.ArgumentError("Must specify entity when 'pipeline_task ' is True")
		if not step:
			raise qshot.exc.ArgumentError("Must specify step when 'pipeline_task ' is True")
	# ----------------------------------------------------------------------------------

	# Resolve entities
	#if not link_type:#data.get('link_type'):
	#	#link_type = data['link_type']
	if isinstance(entity, m.EntityBase):
		link_type = entity.__tablename__
	else:
		link_type = entity.get('entity_type', entity.get('type', 'piss'))
	if link_type not in ('Asset', 'Shot', 'Sequence'):
		raise qshot.exc.SchemaError('Tasks can only be linked to shots or assets (for now)')

	entity = base.resolve_one_strict(
		link_type, entity, precommit=c.precommit_false
	) # type: m.Asset|m.Sequence|m.Shot

	if taskgroup:
		taskgroup = api.resolve_one_strict('TaskGroup', taskgroup) # type: m.TaskGroup

	project = _resolve_project_argument(project, [entity, taskgroup]) # type: m.Project
	# ----------------------------------------------------------------------------------

	# Auto-set code unless it's been passed
	if not code:
		if pipeline_task:
			# Code can be set automatically on default pipeline tasks
			code = entity.code + '_' + step.lower()
		else:
			raise qshot.exc.ArgumentError('code missing')

	# ----------------------------------------------------------------------------------
	# Check if a task for this entity/step exists. If it does, raise
	# exception, or simply return the task we found
	if check_exists and entity and entity.id:
		existing = m.Task.find(
			getattr(Task, link_type.lower()+'_id') == entity.id,
			m.Task.step == step
		)
		if existing:
			if raise_if_exists:
				from ..core.exceptions import UniqueNameError
				raise UniqueNameError(
					"A task for {entity} with step '{step}' already exists".format(**locals())
				)
			else:
				assert len(existing) == 1
				return existing[0]
	# ----------------------------------------------------------------------------------

	# Create the task
	task = Task(
		code = code,
		project = project,
		step = step,
		taskgroup = taskgroup,
		add_to_session = add_to_session
	)
	if entity:
		task[entity.entity_type.lower()] = entity

	# Call update to set any other passed data on the task
	_update_task(
		task, artist=artist, start_date=start_date, due_date=due_date,
		commit=False, calling_update_from_create=True, **data
	)

	#---------------------------------------------------------------------------

	# Add/commit
	if add_to_session or commit:
		task.add_to_session()
	if commit:
		task.commit()
	return task
create_task = create



def _resolve_project_argument(project, entities):
	if isinstance(project, m.Project):
		return project
	elif project:
		if isinstance(project, (int, long)):
			return m.Project.find_one(m.Project.id==project)
		else:
			return _base.resolve_one('Project', project)
	elif entities:
		for ent in entities:
			if ent:
				return ent.project


_update_task = lambda *x, **xx: update(*x, **xx)
def update(
	    tasks,
	    # careful with argument order here:
	    status = NULL,
	    artist = NULL,
	    code = NULL,
	    bid_days = NULL,
	    days_adjust= NULL,
	    #worked = NULL,
	    start_date = NULL,
	    due_date = NULL,
	    custom_task= False,
	    commit = True,
	    **kw
	):
	"""
	Helper function for updating multiple tasks with the same values at once.

	qshot.api.task.update(322833, artist=15)
	qshot.api.task.update([322833, artist=15, status='apr')
	qshot.api.task.update([322833, 339587] artist=15)
	qshot.api.task.update(TaskEntity, artist=UserEntity)
	qshot.api.task.update({task dict}, artist={user_dict})

	SqlAlchemy equivalent:

	from qshot.sql.model import User, Task
	user = User.find_one(User.shortname=='Henrik')
	task = Task.find_one(Task.id==322833)
	task.users = [user]
	task.commit()
	"""
	data = {
		'status': status,
		'code': code,
		'bid_days': bid_days,
		'days_adjust': days_adjust,
		'start_date': start_date,
		'due_date': due_date,
	}
	calling_update_from_create = kw.pop('calling_update_from_create', False)
	data.update(kw)

	for k, v in data.copy().items():
		if v == NULL:
			data.pop(k)

	del status, code, bid_days, days_adjust, start_date, due_date, kw

	for date_column in ('start_date', 'due_date'):
		if isinstance(data.get(date_column), basestring):
			if ':' in data[date_column]:
				data[date_column] = datetime.strptime(
					data[date_column], '%Y-%m-%d %H:%M:%S'
				)
			else:
				data[date_column] = datetime.strptime(data[date_column], '%Y-%m-%d')

	if not calling_update_from_create:
		# Make sure all other args are actual columns on Task
		validators.validate_columns_exist('Task', data.keys(), raise_exception=True)

		# Assert that value types match types expected by the table schema
		validators.validate_types('Task', data, allow_lazy_ass_conversion=False)
	# ..................................................................................

	# Resolve task entity
	tm = time.time()
	if not isinstance(tasks, (list, tuple)):
		tasks = [tasks]

	if not calling_update_from_create:
		# @session-bind-bug - if this is called from create_task, task won't
		# have an id yet, so trying to resolve sqla record will fail
		tasks = base.resolve_entities('Task', tasks, precommit=c.precommit_false)

	updated = []
	for task in tasks:
		if artist or artist==[]:
			_set_task_user(artist, task)
			updated.append(task)
			#LOG.debug(u'%s.users = [%s]' % (
			#	task.__repr__(), u','.join([usr.__repr__() for usr in artist_record])))

		def set_value(task, key, value):
			if value is not NULL:
				if key=='progress':
					raise qshot.exc.ArgumentError('Task.progress column not in use')
				LOG.debug(u'%s.%s = %s' % (task, key, value))
				if task[key] != value:
					##print('Update %s > %s = %s' % (task, key, value))
					_set_record_value(task, key, value)
					updated.append(task)

		for k, v in data.items():
			set_value(task, k, v)

		def set_date(task, key, value):
			# todo: move to model
			# If given value is string, we need to convert it to datetime in order
			# to calculate task_duration, even though SqlAlchemy can convert to datetime
			# Actually, *should* we set duration?
			if isinstance(value, basestring):
				if ' ' in value:
					value = datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
				else:
					if key=='start_date':
						value = datetime.strptime(value+' 00:00:00', '%Y-%m-%d %H:%M:%S')
					else:
						value = datetime.strptime(value+' 23:59:59', '%Y-%m-%d %H:%M:%S')
			set_value(task, key, value)

		for date_column in ('start_date', 'due_date'):
			if date_column in data:
				set_date(task, date_column, data[date_column])

	if commit:
		Task.session.commit()

		message = 'Saved %i task%s in %s seconds\n' \
		    % (len(set(updated)), ('','s')[len(updated)>1], time.time()-tm)
		LOG.info(message)
	return list(set(updated))


def _set_task_user(artist, task):
	if artist in (None, NULL):
		raise ValueError('artist is None')
	elif artist:
		artist_record = base.resolve_one_strict(
			'User', artist, precommit=c.precommit_false
		)
		if task.users != [artist_record]:
			task.users = [artist_record] # fires off a lot of queries!
			task.usernames = artist_record.shortname
			#updated.append(task)
			return [artist_record]
	elif task.users != []:
		# Careful young Skywalker. If user passes artist=None,
		# the Task user will be removed. Should maybe have a better solution
		# than just trusting that artist=NULL
		# 2024 you fucking moron. User should pass [] and we just ignore any cases where it's NOne
		task.users = []
		task.usernames = ''
		#updated.append(task)
		return []
	return None


qshot._SPAGHETTI = 'save tasks need total refactor'
def _deprecated_create_update(step, entities, return_entities=False, **kwargs):
	"""
    **This thing here is total shit**
    Apperantly still used by qshot.gui.pages.entity_grid_save_refactor.saveTask2018

    Given a list of entities (Asset, Shot, etc) and/or Tasks for a single step,
    updates those that are tasks with given values. For those entities that are
    *not* tasks, creates NEW tasks with given values. The passed values are
    set on all tasks. ::

    God, this is just ridiculous! When tasks exist, args are passed as... ::

      {'entities': [('Task', 91968L)],
      'kwargs': {'status': 'apr'},
      'return_entities': True,
      'step': 'layout'}

    But when creating a NEW task, we're passing: ::

      {'entities': [('Asset', 8231L)],
       'kwargs': {'status': 'hand'},
       'return_entities': True,
       'step': 'model'}

    or ::

       {
           'entities': [
               {'artist': 1010, 'entity_type': 'Task', 'id': 340431},
               {'artist': 1010, 'entity_type': 'Shot', 'id': 59157} # no existing task
               ],
           'kwargs': {'artist': 1010L},
           'return_entities': True,
           'step': 'anim'
       }

    This does not check if entities already have tasks of given step; it
    assumes that the caller has figured that out already.

	- **Process**:
	  - Ensures entities are in the correct format.
	  - Differentiates between tasks and other entities.
	  - Fetches existing tasks if any.
	  - Fetches the entities that tasks will be linked to.
	  - Creates new tasks for entities that don't have one for the specified step.
	  - Updates the tasks with the provided kwargs.
	  - Returns the tasks either as entities or records.


	"""
	#
	"""
	Edit 2018-02-27: That's a SERIOUS bug, because sometimes user creates tasks
	in gui, and it fails to refresh - or doesn't refresh in time - before she
	tries to create the tasks again, thinking they weren't created
	Edit 2024-10-15: FUCKING FIX THIS
		(actually, api2 has MUCH better create/update tasks functionality, so switch to that)
	"""
	if not isinstance(entities, (list, tuple)):
		entities = [entities]

	# TODO: Deprecate old stupid way of passing task entities
	# Old way is [('Task', 53581L)]
	# New way is [{'code': u'08_a-team_003_anim', 'entity_type': 'Task', 'id': 7573}]
	# For now, we'll support both, but use old way in the rest of this function
	if not any([isinstance(x, (list, tuple)) for x in entities]):
		# Translate new style entities argument to old style, so we don't have
		# to change the coce belo (I'm lazy)
		entities = [(x[c.ENTITY_TYPE], x['id']) for x in entities]

	# separate the tasks from assets/shots
	# todo: check that production entities are of same type, or handle both
	task_ids = [e[1] for e in entities if e[0]=='Task']
	linked_entity_types = [e[0] for e in entities if e[0]!='Task']
	linked_entity_ids   = [e[1] for e in entities if e[0]!='Task']

	if len(set(linked_entity_types))>1:
		raise qshot.exc.ArgumentError('More than one entity type')

	if task_ids:
		TASKS = Task.find(Task.id.in_(task_ids))
	else:
		TASKS = [] # TODO: Check if task exists

	# If we got any none-task entities, resolve them
	# todo: we only need the id's, except for EventLog entries
	# TODOTODO: accept db records as arguments
	entities = []
	if linked_entity_ids:
		entity_type = linked_entity_types[0]
		if entity_type=='Shot':
			entities.extend(m.Shot.find(m.Shot.id.in_(linked_entity_ids)))
		elif entity_type=='Asset':
			entities.extend(m.Asset.find(m.Asset.id.in_(linked_entity_ids)))
		elif entity_type=='Sequence':
			entities.extend(m.Sequence.find(m.Sequence.id.in_(linked_entity_ids)))
		elif entity_type=='Scene':
			entities.extend(m.Scene.find(m.Scene.id.in_(linked_entity_ids)))
		else:
			raise NotImplementedError(entity_type)

	e, new_task, new_tasks = None,None,[]
	for e in entities:
		LOG.info(u'Create Task %s' % e.code+'_'+step.lower())
		new_task = Task(code = e.code+'_'+step.lower(),
		                project = e.project,
		                step = step)
		setattr(new_task, e.__tablename__.lower(), e)
		TASKS.append(new_task)
		new_tasks.append(new_task)

		Task.session.add(new_task)

	result = _update_task(TASKS, **kwargs)

	if return_entities:
		return [api_entitylist.dict_to_entity('Task', t.extract())
		        for t in result]
	else:
		return result

def find_or_create(entity, step, **kwargs):
	""" Transparently fetch existing task for given entity/step, or create it if
	it doesn't exist. Then update it with any data passed in kwargs.
	"""
	# type: (Entity, str, **Any) -> Task
	# 	Refactor of _deprecated_create_update(). Less lame
	debug = kwargs.pop('debug', {})
	entity = base.resolve(entity['entity_type'], entity,
						  precommit=c.precommit_true)
	existing_tasks = [t for t in entity.tasks if t.step==step]

	if existing_tasks:
		is_new = False
		task = existing_tasks[0]
	else:
		is_new = True
		task = _create_task(entity, step)
	# 3.5: setattr(task, entity.entity_type.lower(), entity)
	if kwargs:
		_update_task(task, **kwargs)

	if debug.get('return_new'):
		return task, is_new
	return task

def push_priority_to_tasks(entities):
	assert all([x['entity_type']==entities[0]['entity_type'] for x in entities])
	base.resolve_entities2
	entities = base.resolve_entities2(entities[0]['entity_type'], entities, joinedload=['tasks'])
	for e in entities:
		for t in e.tasks:
			t.priority = e.priority

def linked_entity(task): # uses SqlAlchemy - should be api!
	task = _base.resolve('Task', task)

	if task.link_type in ('stupid_tasknote_hack', qshot.constants.QORE_TASK_LINKTYPE):
		return None
	if task.link_type=='Asset':
		return task.asset
	elif task.link_type=='Sequence':
		return task.sequence
	elif task.link_type=='Shot':
		return task.shot
	##elif task.link_type=='':
	##	# This is a big bad bug, but let's assume it is a Qore task, so that we avoid problems in QCLock at the moment
	##	import os
	##	if not os.getenv('QSHOT_SQLITE'):
	##		try:
	##			task_missing_linktype_error()
	##		except:
	##			qshot.report_exception()
	##	return None
	else:
		raise NotImplementedError(task.link_type)


# doc:
"""
Create a new task.

For Qshot production tasks, ``entity`` and ``step`` are required.
All other values may be set later after the task has been created.

For custon tasks (experimental) - meaning any task that isn't bound to a specific
entity AND a specific step, neither step or entity are required, but a `TaskGroup` is.

``artist`` may be a single user or a list of users.
If a list is passed, the task will be assigned to all users in the list.

If ``project`` is not given, it will be set based on which project the entity is linked to.

* While more than one user can be assigned to a task, this is not supported in
  the Qshot gui yet.
* When code isn't given, this is set to the entity's code + step -
  for example ``bobby_model``. It is generally better to leave the code name formatting to the api.
* Custom tasks must be linked to an entity, but do not require to have a step.

	 >>> create_task({'type': 'Asset', 'id': 3832}, 'rig')
	 TaskENtity('koldksoikdiksoid)
	 >>> create_task({'type': 'Asset', 'id': 3832}, 'rig')
	 rais UniqueError

Full example: ::

  >>> import qshot.sql
  >>> import qshot.sql.model as m
  ... import qshot.api as api
  ... qshot.sql.use_sqlite()
  ...
  ... project = m.Project('my_movie')
  ... user = m.User('bobby')
  ... asset = m.Asset('thing', type='Prop', project=project)
  ... task = api._create_task(asset, step='model', artist=user)
  ...
  >>> task
  Task(code='thing_model', id=79927)
  >>> project
  Project(name='None', code='my_movie', id=1186)
  >>> project.tasks
  [Task(code='thing_model', id=79927)]
  >>> asset.tasks
  [Task(code='thing_model', id=79927)]
  ...
  >>> api_asset = api.find_one('Asset', id=asset.id)
  >>> api_asset
  <AssetEntity thing (my_movie/7464)>
  >>> api_asset.tasks[0]
  <TaskEntity thing_model (my_movie/79927)>
"""
