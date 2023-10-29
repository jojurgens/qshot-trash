from __future__ import absolute_import, print_function
from qshot.qsix import basestring

__all__ = ['create', 'update', 'find_or_create',
		   'push_priority_to_tasks', 'linked_entity']


import time
from datetime import datetime

import qshot
from qshot import NULL
from qshot import constants as c
import qshot.sql.model as m
Task = m.Task

from . import _base as base
from . import _base
from . import entitylist as api_entitylist
from .update import _set_record_value
from qshot import loggers
LOG = loggers.getLogger(__name__)
_AUTO_ADD_TO_SESSION = False

if qshot.TYPE_CHECKING:
	from .typehint_helpers import *

def create(entity,
		   step       = NULL,
		   status     = NULL,
		   artist     = NULL,
		   code       = NULL,
		   bid_days   = NULL,
		   due_date   = NULL,
		   project    = NULL, # redundant
		   pipeline_task = True,
		   add_to_session = _AUTO_ADD_TO_SESSION,
		   commit =  True,
		   **kw):
	"""
    Create a new task.

    :param entity entity:
        The entity (shot, asset, sequence) that this task will be linked to.
    :param entity project: (optional)
        The project that the task will be linked to. If not given, the project is
        taken from the passed entity.
    :param entity artist:
        The artist that the task will be assigned to.
    :param str code:
        The name of the task. Not required for default pipeline tasks.
    :param str step:
        The task's pipeline step. Not required for custom tasks.
    :param bool pipeline_task:
       The task is a standard pipeline task. Default true.
    :param bool add_to_session:
       Automatically add the task to the current ``SqlAlchemy`` session. Default True.
    :param bool commit:
        Commit the new task to the database immediately. Default True.

    * While more than one user can be assigned to a task, this is not supported in
      the Qshot gui yet.
    * When code isn't given, this is set to the entity's code + step -
      for example ``bobby_model``.
    * Custom tasks must be linked to an entity, but do not require to have a step.

    Full example: ::

      >>> import qshot.sql
      ... import qshot.sql.model as m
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
	# TODO 2017-12-30:
	"""
    * is link_type set correctly? By model?
    * cleanup checking that no args are None,'',-1,qshot._NO_VALUE -
      `_check_input_arguments()` does this, but not for all args
	"""
	LOG.info('create task')

	# Cleanup/check input arguments
	kw.update(locals())
	kw = dict((k,v) for k,v in kw.items() if v!=NULL \
	          and k not in ('entity','commit','kw','pipeline_task', 'add_to_session'))
	_check_input_arguments(kw)

	if pipeline_task and not entity:
		raise qshot.exc.ArgumentError("Must specify entity when 'pipeline_task ' is True")

	# Resolve entities
	#if not isinstance(entity, m.Base): # @session-bind-bug
	entity = base.resolve_one(entity['entity_type'], entity,
							  precommit=c.precommit_false)

	if entity['entity_type'] not in ('Asset', 'Shot', 'Sequence'):
		raise qshot.exc.SchemaError('Tasks can only be linked to shots or assets (for now)')

	if not pipeline_task:
		if kw.get('project'):
			kw['project'] = base.resolve_one('Project', kw['project'],
											 precommit=c.precommit_false)
	else:
		kw['project'] = entity.project
		if step in (-1,'',None, NULL, qshot._NO_VALUE):
			raise qshot.exc.ArgumentError('step is empty')

	# Auto-set code unless it's been passed
	if code in (-1, ''):
		raise qshot.exc.ArgumentError('code')
	elif code is NULL:
		# TODO: Should just raise if creating new task and equivalent task
		# already exist for given entity/kw['step']?
		if pipeline_task:
			# Code can be set automatically on default pipeline tasks
			code = entity.code+'_'+kw['step'].lower()
		else:
			raise qshot.exc.ArgumentError('code missing')

	#--------------------------------------------------------------------------
	# Create the task
	task = Task(code = code,
	            project = kw.pop('project', None),
	            step = kw.pop('step', ''),
	            add_to_session = add_to_session)

	# Hook up to entity
	if pipeline_task:
		task[entity.entity_type.lower()] = entity

# link_type is redundant - validator does it
##	else:
##		if kw.get('link_type'):
##			assert kw['link_type'], entity['entity_type']
##		task.link_type = entity['entity_type']

	# Set any other data on it
	_update_task(task, commit=False,
				 calling_update_from_create=True, **kw)

	#---------------------------------------------------------------------------

	# Add/commit
	if add_to_session or commit:
		task.add_to_session()
	if commit:
		task.commit()
	return task
create_task = create

def update(tasks,
		   # careful with argument order here:
		   status     = NULL,
		   artist     = NULL,
		   code       = NULL,
		   bid_days   = NULL,
		   days_adjust= NULL,
		   worked     = NULL,
		   start_date = NULL,
		   due_date   = NULL,
		   custom_task= False,
		   commit = True,
		   **kw):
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
	kw.update(dict((k,v) for k,v in locals().copy().items()
	               if k not in ('commit','kw','tasks','artist')))
	kw = dict((k,v) for k,v in kw.items() if v!=NULL)
	for k in ('entity','step','pipeline_task','project'):
		if k in kw:
			raise qshot.exc.ArgumentError('%s can only be set when creating a new task' % k)

	calling_update_from_create = kw.pop('calling_update_from_create', False)
	_check_input_arguments(kw, check_required=False)

	# Resolve task entity
	tm = time.time()
	if not isinstance(tasks, (list, tuple)):
		tasks = [tasks]

	if not calling_update_from_create:
		# @session-bind-bug - if this is called from create_task, task won't
		# have an id yet, so trying to resolve sqla record will fail
		tasks = base.resolve_entities('Task', tasks,
								  precommit=c.precommit_false)

	updated = []
	for task in tasks:
		if artist is not NULL:
			user = _set_task_user(artist, task)
			if user is not None:
				updated.append(task)
##			LOG.debug(u'%s.users = [%s]'  % (task.__repr__(),
##			                u','.join([usr.__repr__() for usr in artist_record])))

		def set_value(task, key, value):
			if value is not NULL:
				if key=='progress':
					raise qshot.exc.ArgumentError('Task.progress column not in use')
				LOG.debug(u'%s.%s = %s' % (task, key, value))
				if task[key] != value:
					##print('Update %s > %s = %s' % (task, key, value))
					_set_record_value(task, key, value)
					updated.append(task)

		for k, v in kw.items():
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

		set_date(task, 'start_date', start_date)
		set_date(task, 'due_date', due_date)

	if commit:
		Task.session.commit()

		message = 'Saved %i task%s in %s seconds\n' \
		    % (len(set(updated)), ('','s')[len(updated)>1], time.time()-tm)
		LOG.info(message)
	return list(set(updated))

def _set_task_user(artist, task):
	if artist is None:
		qshot.RAISE_HELL('artist is None')
	if artist is NULL:
		qshot.RAISE_HELL('artist is NULL')
		artist = []
	if artist:
		artist_record = base.resolve('User', artist,
									 precommit=c.precommit_false)
		if task.users != [artist_record]:
			task.users = [artist_record] # fires off a lot of queries!
			task.usernames = artist_record.shortname
			#updated.append(task)
			return [artist_record]
	elif task.users != []:
		# Careful young Skywalker. If user passes artist=None,
		# the Task user will be removed. Should maybe have a better solution
		# than just trusting that artist=NULL
		task.users = []
		task.usernames = ''
		#updated.append(task)
		return []
	return None


def _check_input_arguments(args, check_required=True):
	"""
	if check_required:
		for k in ['code','artist','step']:
			if k=='artist' and args.get('allow_no_artist'):
				continue
			elif k in args and args[k] in (-1, '', None, qshot._NO_VALUE):
				#raise qshot.ArgumentError('Missing value for %s' % k)
				qshot.RAISE_HELL('Missing value for %s' % k)
		if args.get('status') in (-1, None, qshot._NO_VALUE):
			qshot.RAISE_HELL('Missing value for status')
	"""
	columns = m.Task.columns()
	errors = [x for x in args.keys()
	          if x not in columns
	          and x not in ('artist', )]
	if errors:
		raise qshot.exc.SchemaError("Task has no column%s named '%s'" \
		                        % (['','s'][len(errors)>1], ', '.join(errors)))

	for k in ('step','status'):
		if k in args and args[k] not in (NULL, '', None)\
		   and not isinstance(args[k], basestring):
			try:
				args[k] = args[k]['code']
			except:
				raise TypeError(k)

qshot._SPAGHETTI = 'save tasks need total refactor'
def _deprecated_create_update(step, entities, return_entities=False, **kwargs):
	"""
	**This thing here is total shit**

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

    This does not check if entities already have tasks of given step; it
    assumes that the caller has figured that out already.

	Edit 2018-02-27: That's a SERIOUS bug, because sometimes user creates tasks
	in gui, and it fails to refresh - or doesn't refresh in time - before she
	tries to create the tasks again, thinking they weren't created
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

# Function shortcuts, to make finding usages more effecient
_create_task = create
_update_task = update
