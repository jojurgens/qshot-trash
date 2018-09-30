__all__ = ['create', 'update', 'create_or_update', 'create_if',
           'get_users_per_step', 'get_user_task_count_by_step', 'find']
import time
import datetime as dt
import warnings
import qshot
from qshot import NULL, C
import qshot.config as CONFIG
import qshot.sql.model as m
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.config_tasks as config_tasks
from update import _set_record_value
Task = m.Task

if qshot.debug.API_REORGANIZE:
	from .. import _base as base
	from .. import db as db
	from .. import find as api_find
	from .. import _base
	from .. import query as api_query
	from .. import entitylist as api_entitylist
else:
	import _base as base
	import db as db
	import find as api_find
	import _base
	import query as api_query
	import entitylist as api_entitylist

ENTITY_TYPE = 'Task'
TABLE = m.Task
SET_TASK_DURATION = False
AUTO_ADD_TO_SESSION = True
AUTO_COMMIT = True

from qshot.loggers import register_logger, get_logname, TIMING_QUERY
LOG = register_logger(get_logname(__file__))

# 2017-12-30 - find() exists in 2.7 but appearently has been removed here

def create_task(entity,
           step       = NULL,
           status     = NULL,
           artist     = NULL,
           code       = NULL,
           bid_days   = NULL,
           duration   = NULL,
           #progress   = NULL,
           worked     = NULL,
           start_date = NULL,
           due_date   = NULL,
           project    = NULL,
           pipeline_task = True,
           add_to_session = True,
           commit =  True,
           **kw):
	"""
    Create a new task.

    :param entity entity: The entity (shot, asset, sequence) that this task will be linked to.
    :param entity project: (optional) The project that the task will be linked to. If not given, the project is taken from the passed entity.
    :param entity artist: The artist that the task will be assigned to.
    :param str code: The name of the task. Not required for default pipeline tasks.
    :param str step: The task's pipeline step. Not required for custom tasks.
    :param bool pipeline_task: The task is a standard pipeline task. Default true.
    :param bool add_to_session: Automatically add the task to the current ``SqlAlchemy`` session. Default True.
    :param bool commit: Commit the new task to the database immediately. Default True.

    * While more than one user can be assigned to a task, this is not supported in the Qshot gui yet.
    * When code isn't given, this is set to the entity's code + step - for example ``bobby_model``.
    * Custom tasks must be linked to an entity, but do not require to have a step.

    Full example: ::

      >>> import qshot.sql.model_sqlite as m
      ... import qshot.api as api
      ...
      ... project = m.Project('my_movie')
      ... user = m.User('bobby')
      ... asset = m.Asset('thing', type='Prop', project=project)
      ... task = api.task.create_task(asset, step='model', artist=user)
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
	* whats the `allow_no_artist` in 2.7?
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
	entity = base.resolve_one(entity['entity_type'], entity)

	if entity['entity_type'] not in ('Asset', 'Shot'):
		raise qshot.exc.SchemaError('Tasks can only be linked to shots or assets (for now)')

	if not pipeline_task:
		if kw.get('project'):
			kw['project'] = base.resolve_one('Project', kw['project'])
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

	#---------------------------------------------------------------------------

	# Create the task
	task = Task(code = code,
	            project = kw.pop('project', None),
	            step = kw.pop('step', ''))

	# Hook up to entity
	if pipeline_task:
		task[entity.entity_type.lower()] = entity

# link_type is redundant - validator does it
##	else:
##		if kw.get('link_type'):
##			assert kw['link_type'], entity['entity_type']
##		task.link_type = entity['entity_type']

	# Set any other data on it
	update(task, commit=False, **kw)

	#---------------------------------------------------------------------------

	# Add/commit
	if add_to_session or commit:
		task.add_to_session()
	if commit:
		task.commit()
	return task

def create(*args, **kwargs):
	qshot.RAISE_HELL('renamed function create')
	return create_task(*args, **kwargs)


def update(tasks,
           # careful with argument order here:
           status     = NULL,
           artist     = NULL,
           code       = NULL,
           bid_days   = NULL,
           days_adjust= NULL,
           #progress   = NULL,
           worked     = NULL,
           start_date = NULL,
           due_date   = NULL,

           custom_task= False,
           #user_records = None,
           commit = True,
           **kw):
	"""
	Helper function for updating multiple tasks with the same values at once.
	"""
	kw.update(dict((k,v) for k,v in locals().items()
	               if k not in ('commit','kw','tasks','artist')))
	kw = dict((k,v) for k,v in kw.items() if v!=NULL)
	for k in ('entity','step','pipeline_task','project'):
		if k in kw:
			raise qshot.exc.ArgumentError('%s can only be set when creating a new task' % k)

	_check_input_arguments(kw)

	# resolve task entity
	tm = time.time()
	if not isinstance(tasks, (list, tuple)):
		tasks = [tasks]
	tasks = base.resolve_entities('Task', tasks)

	# 2.7
	##if not allow_no_artist and artist in (-1,'',None) and 'qshot-dev' in __file__:
	##	raise qshot.exc.ArgumentError('NULL')
    ##
	##if artist not in ('', -1, None, [], NULL):
	##	artist_record = base.resolve_user(artist, records=user_records)
	##else:
	##	artist_record = None

	updated = []
	for task in tasks:
		# resolve and set user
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
					##print 'Update %s > %s = %s' % (task, key, value)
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
					value = dt.datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
				else:
					if key=='start_date':
						value = dt.datetime.strptime(value+' 00:00:00', '%Y-%m-%d %H:%M:%S')
					else:
						value = dt.datetime.strptime(value+' 23:59:59', '%Y-%m-%d %H:%M:%S')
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
		artist_record = base.resolve('User', artist)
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


def _check_input_arguments(args):
	for k in ['code','artist','code']:
		if k in args:
			assert args[k] not in (-1, '', None, qshot._NO_VALUE)
	assert args.get('status','foobar') not in (-1, None, qshot._NO_VALUE)

	columns = m.Task.columns()
	errors = [x for x in args.keys() if x not in columns and x != 'artist']
	if errors:
		raise qshot.exc.SchemaError("Task has no column%s named '%s'" \
		                        % (['','s'][len(errors)>1], ', '.join(errors)))

	for k in ('step','status'):
		if k in args and args[k] not in (NULL,'',None)\
		   and not isinstance(args[k], basestring):
			try:
				args[k] = args[k]['code']
			except:
				raise TypeError(k)

# Deprecated: duration_str/duration
##	for k in ('duration_str','duration'):
##		if k in args:
##			raise qshot.exc.ArgumentError("'Deprecated argument: '%s'" % k)


##if SET_TASK_DURATION:
##	def __set_task_duration(task, commit=True):
##		import qshot.lib.helpers as h
##		import datetime as dt
##
##		# probably redundant; model already asserts that all dates are datetime, not date
##		if isinstance(task.start_date, dt.date):
##			task.start_date = dt.datetime.combine(task.start_date, dt.datetime.min.time())
##		if isinstance(task.due_date, dt.date):
##			task.due_date = dt.datetime.combine(task.start_date, dt.datetime.min.time())
##
##		if task.start_date > task.due_date:
##			return
##		if task.start_date == task.due_date:
##			duration = '1d'
##		else:
##			duration = h.time_pretty(task.due_date-task.start_date,
##			                         shortnames=True, h=False, m=False, s=False)
##		task.duration_str = duration
##
##		if commit:
##			task.commit()


def create_or_update(step, entities, return_entities=False, **kwargs):
	"""
	**This thing here is total shit**

    Given a list of entities (Asset, Shot, etc) and/or Tasks for a single step,
    updates those that are tasks with given values. For those entities that are
    *not* tasks, creates NEW tasks with given values. The passed values are
    set on all tasks. ::

	God, this is just fucking ridiculous! When tasks exist, args are passed as... ::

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
		entities = [(x[C.ENTITY_TYPE], x['id']) for x in entities]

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
		#link_type = entity_type
		setattr(new_task, e.__tablename__.lower(), e)
		TASKS.append(new_task)
		new_tasks.append(new_task)

		Task.session.add(new_task)

	result = update(TASKS, **kwargs)

	if return_entities:
		return [api_entitylist.dict_to_entity('Task', t.extract())
		        for t in result]
	else:
		return result

def create_if(entity, step, **kwargs):
	"""
	Refactor of create_or_update(). Less lame

	"""
	entity = base.resolve(entity['entity_type'], entity)
	existing_tasks = [t for t in entity.tasks if t.step==step]
	if existing_tasks:
		task = existing_tasks[0]
	else:
		task = Task(code = entity.code+'_'+step.lower(),
		            project = entity.project,
		            step = step)
		setattr(task, entity.entity_type.lower(), entity)
		Task.session.add(task)

	return update(task, **kwargs)[0]


##	if not isinstance(entities, (list, tuple)):
##		entities = [entities]
##	elif not all([e['entity_type']==entities[0]['entity_type'] for e in entities]):
##		raise ArithmeticError('More than one entity type')

def __get_tasks_by_status(project,
                          link_type = '',
                          statuses = None,
                          not_started = False,
                          in_progress = False,
                          playable = False,
                          final = False):
	if statuses and any([not_started, in_progress, final]):
		raise qshot.exc.ArgumentError('dhasdcjhadchad')
	if not statuses and not any([not_started, in_progress, final]):
		raise qshot.exc.ArgumentError('we;idufhw309')

	statuses = statuses or []


def get_users_per_step(entity_type='', project_id='', step='', count=True,
                       thumbnail=False, scoped_session=False):
	"""
    Helper function to get all users with tasks on given step on given project.

    For example, ``get_users_per_step('Asset', 'knutsen', 'model')`` will produce the
    following query ::

      SELECT User.id AS "id", User.name AS "name", User.shortname AS "shortname",
              User.active AS "active", COUNT(User.id) AS "task_count"
        FROM (SELECT Task.id AS `Task_id`  FROM Task
            WHERE Task.retired = 0
                AND Task.link_type='Asset'
                AND Task.project_id=123
                AND Task.step='model'
        ) AS anon_1
        INNER JOIN `x_Task_User` AS `x_Task_User_1` ON anon_1.`Task_id` = `x_Task_User_1`.`Task_id`
        INNER JOIN USER ON User.id = `x_Task_User_1`.`User_id`
        GROUP BY User.id
        ORDER BY User.name

    ...and return a dict looking something like this: ::

      ['active': 1,
       'entity_type': 'Asset',
       'id': 826,
       'name': u'Chuckie Banana',
       'shortname': u'Chuckie',
       'task_count': 10}]

	"""
	if not isinstance(project_id, (int,long)):
		raise TypeError('project_id')
	# FIXME: This is just taking too bloody long
	LOG.debug("get_users_per_step('%s', '%i', '%s', %s, %s)"
	          % (entity_type,project_id,step,count,thumbnail))

	tm = time.time()

	tt = '\t\t'
	count = ('', 'COUNT(User.id) AS "task_count", ')[count]
	thumbnail = ('', 'User.path_thumbnail AS "path_thumbnail", ')[thumbnail]

	format_strings = {'count': ('COUNT(User.id) AS "task_count", '
	                            if count else ''),
	                  'thumbnail': ('User.path_thumbnail AS "path_thumbnail", '
	                                if thumbnail else '')}
	##('', 'User.path_thumbnail AS "path_thumbnail", ')[thumbnail])]
	query = ["""
		SELECT	User.id AS "id", User.name AS "name", User.shortname AS "shortname",
		{count}{thumbnail} User.active AS "active"
		FROM (SELECT Task.id AS `Task_id`  FROM Task
	    	WHERE Task.retired = 0""".format(**format_strings)]

	if entity_type:
		query.append("\t\tAND Task.link_type='%s'" % entity_type)
	if project_id:
		query.append("\t\tAND Task.project_id='%s'" % project_id)
	if step:
		query.append("\t\tAND Task.step='%s'" % step)

	query.append(""") AS anon_1
		INNER JOIN `x_Task_User` AS `x_Task_User_1` ON anon_1.`Task_id` = `x_Task_User_1`.`Task_id`
		INNER JOIN USER ON User.id = `x_Task_User_1`.`User_id`
		GROUP BY User.id
		ORDER BY User.name /* 8798 */""")

	query = '\n'.join(query)

	result = db.execute(query,
	                    query_name = 'q::get_users_per_step #2342',
	                    inject = {'entity_type': entity_type,
	                              'step': step,
	                              'hellooo': '230292',
	                              'project_id': project_id})

	# 2.7 @448349 fetch users taking too long
	tm = round(time.time()-tm, 3)
	if tm > 0.2:
		LOG.warn('get_users_per_step() took %s seconds' % tm)
	if tm > 0.4:
		print( query)
		print('get_users_per_step() took %s seconds' % tm)

	return result

# 2.7 @448349 fetch users taking too long
##_ALL_BLOODY_USERS = {'Shot':{}, 'Asset':{}, 'Sequence':{}}
##def get_all_project_users(entity_type='', projectname='', count=True,
##                          thumbnail=False, print_timing=False):
##	"""``get_users_per_step()`` is just taking too bloody long. It's been fixed in 3.0"""
##	if not _ALL_BLOODY_USERS[entity_type].get(projectname):
##		users = get_users_per_step(entity_type, projectname, step='', count=count,
##		                           thumbnail=thumbnail, print_timing=True)
##		_ALL_BLOODY_USERS[entity_type][projectname] = users
##	return _ALL_BLOODY_USERS[entity_type][projectname]

def get_user_task_count_by_step(entity_type, projectname,
                                print_timing=False, scoped_session=False):
	"""Calls ``get_users_per_step`` for each task step on given ``entity_type``
	in given ``project``."""
	#_debug('%s, %s' % (entity_type, projectname))
	import qshot.config_tasks as config_tasks
	users = {}

# 2.7 @448349 fetch users taking too long
##	if _ALL_BLOODY_USERS:
##		bloody_users = get_all_project_users(entity_type, projectname)
##		for step in config_tasks.get_steps(entity_type,projectname):
##			users[step] = bloody_users
##	else:
##		for step in config_tasks.get_steps(entity_type,projectname):
##			users[step] = get_users_per_step(entity_type, projectname, step, print_timing)
	for step in config_tasks.get_steps(entity_type,projectname):
		users[step] = get_users_per_step(entity_type, projectname, step,
		                                 scoped_session=scoped_session)

##	TIMING_QUERY.append([tm, "get_user_task_count_by_step - '%s' - '%s" % entity_type])
##	if print_timing: print TIMING_QUERY[-1]
	return users

def push_priority_to_tasks(entities):
	##qshot.sql.events.NO_EVENTS2 = True
	assert all([x['entity_type']==entities[0]['entity_type'] for x in entities])
	base.resolve_entities2
	entities = base.resolve_entities2(entities[0]['entity_type'], entities, joinedload=['tasks'])
	for e in entities:
		for t in e.tasks:
			t.priority = e.priority
	##qshot.sql.events.NO_EVENTS2 = False

def get_linked_entity(task, resolve=False):
	"""Returns the link type and id of the entity that passed task is linked to"""
	link_type = task['link_type']
	link_id = task[link_type.lower()+'_id']
	if resolve:
		return _base.resolve(link_type, link_id)
	return link_type, link_id

##def _check_records(records):
##	if not records:
##		return {}
##	elif isinstance(user_records, (list, tuple)):
##		return dict((x.id, x) for x in records)
##	elif isinstance(records, dict):
##		return records
##	else:
##		raise TypeError("'records' must be dict or list")
"""
def find_shots_by_task(entity_type, shot_query, task_filters):
	#_LOG.debug(h.unicode_hack(task_filters))

	# if just one comdition, shouldnt need to do this as loop,
	# but hafta deal w user conditions. handle later
	# if len(task_filters['conditions'])==1:
	#ffilters = ff.do_condition(m.Task, task_filters)
	#task_query = m.Task.query().filter(ffilters)
	#shot_query = shot_query.join(task_query.subquery())
	#else:
	table = m.TABLES[entity_type]

	from sqlalchemy.orm import aliased
	for group_of_clauses in task_filters['conditions']:
		user_clause = None
		group_of_clauses_except_user = {'operator': group_of_clauses['operator'],
	                                    'conditions': []}
		for clause in group_of_clauses['conditions']:
			if clause[0] == 'task_assignees':
				user_clause = clause
			else:
				group_of_clauses_except_user['conditions'].append(clause)
		alias = aliased(m.Task)
		ffilters = ff.do_condition(alias, group_of_clauses_except_user)
		shot_query = shot_query.join(alias, table.tasks).filter(ffilters) # what if we want left outer and stuff like that

		if user_clause:
			if isinstance(user_clause[2][0]['id'], str):
				# solan breakdown hack 986598
				shot_query = shot_query.filter(alias.usernames==user_clause[2][0]['id'])
			else:
				user_alias = aliased(m.User)
				user_id = user_clause[2][0]['id']
				shot_query = shot_query.join(user_alias, alias.users)\
				                                 .filter(user_alias.id==user_id)
	return shot_query
"""



##def create_tasks(link_type, step, entities, commit = True,
##                 artist=-1, status='wtg',
##                 duration=-1, start_date=-1, due_date=-1,
##                 user_records = None):
##	"""Helper function for creating multiple task with specified ``step``
##	- one for each entity listed in ``entities``. Sets assignees, status etc
##	if specified"""
##	entities = _create_tasks_check_entities(entities)
##	# todo: check if tasks esxist for given step before creating new ones
##	tasks = []
##	for entity in entities:
##		new_task = Task(code = entity.code+'_'+step.lower(),
##		                project = entity.project,
##		                step = step,
##		                status = status,
##		                link_type = link_type)
##		if link_type=='Asset':
##			new_task.asset = entity
##		elif link_type=='Asset':
##			new_task.shot = entity
##		else:
##			raise TypeError('tasks on %ss is not implemented yet'%link_type)
##		tasks.append(new_task)
##		Task.session.add(new_task)
##
##	if any([x!=-1 for x in (artist, duration, start_date, due_date)]):
##		update_tasks(tasks, artist=artist, duration=duration,
##		             start_date=start_date, due_date=due_date,
##		             user_records=user_records,
##		             commit = False)
##
##	if commit:
##		Task.commit()
##
##	return tasks

#Creates one task for each ``
##	task_ids = [e['id'] for e in tasks]
##	linked_ids = [e['id'] for e in linked_entities]

##	entities = []
##	if linked_entity_ids:
##		if entity_type=='Shot':
##			entities.extend(Shot.find(Shot.id.in_(linked_entity_ids)))
##		elif entity_type=='Asset':
##			entities.extend(Asset.find(Asset.id.in_(linked_entity_ids)))
##		else:
##			raise NotImplementedError(entity_type)
##
##	TASKS = Task.find(Task.id.in_(task_ids))
##
##	e, new_task, new_tasks = None,None,[]
##	for e in entities:
##		LOG.info(u'Create Task %s' % e.code+'_'+step.lower())
##		new_task = Task(code = e.code+'_'+step.lower(),
##		                project = e.project,
##		                step = step,
##		                link_type = entity_type)
##		setattr(new_task, e.__tablename__.lower(), e)
##		TASKS.append(new_task)
##		new_tasks.append(new_task)
##
##		Task.session.add(new_task)
##		Task.session.commit()
##
##	del(e, new_task, task_ids, linked_entity_ids)
##
##	updated = []



##def save_task(entity_type, step, entities, artist=-1, status=-1, comment=-1,
##              comment_status=-1, meta_override=None):
##	tm = time.time()
##
##	task_ids = [e[1] for e in entities if e[0]=='Task']
##	linked_entity_ids = [e[1] for e in entities if e[0]!='Task']
##
##	entities = []
##	if linked_entity_ids:
##		if entity_type=='Shot':
##			entities.extend(Shot.find(Shot.id.in_(linked_entity_ids)))
##		elif entity_type=='Asset':
##			entities.extend(Asset.find(Asset.id.in_(linked_entity_ids)))
##		else:
##			raise NotImplementedError(entity_type)
##
##	TASKS = Task.find(Task.id.in_(task_ids))
##
##	e, new_task, new_tasks = None,None,[]
##	for e in entities:
##		LOG.info(u'Create Task %s' % e.code+'_'+step.lower())
##		new_task = Task(code = e.code+'_'+step.lower(),
##		                project = e.project,
##		                step = step,
##		                link_type = entity_type)
##		setattr(new_task, e.__tablename__.lower(), e)
##		TASKS.append(new_task)
##		new_tasks.append(new_task)
##
##		Task.session.add(new_task)
##		Task.session.commit()
##
##	del(e, new_task, task_ids, linked_entity_ids)
##
##	updated = []
##	for task in TASKS:
##		try:
##			taskname = unicode(task)
##		except:
##			taskname = '%TASK %i unicode error' % task.id
##
##		if artist in (0, None):
##			task.users = []
##			task.usernames = ''
##			updated.append(task)
##		elif artist is not NULL:
##			if artist:
##				artist_record = User.find_one(User.id==artist)
##				users_value = [artist_record]
##				usernames_value = artist_record.shortname
##			#else:
##			#	users_value = []
##			#	usernames_value = ''
##			#users_value = users_value[0].__repr__()
##			LOG.debug(u'%s.users = [%s]'  % (task.__repr__(),
##			                u','.join([usr.__repr__() for usr in users_value])))
##
##			task.users = users_value
##			task.usernames = usernames_value
##			updated.append(task)
##
##		if status is not NULL:# and status != task.status:
##			LOG.debug(u'%s.status = %s' % (task, status))
##			task.status = status
##			updated.append(task)
##
##	Task.session.commit() # RAISE DATABASE HERE
##
##	message = 'Saved %i task%s in %s seconds\n' \
##	    % (len(set(updated)), ('','s')[len(updated)>1], time.time()-tm)
##	LOG.info(message)
##	print message
##
##	return list(set(updated))


if __name__=='__main__':
	q1 = find(project='knutsen', asset='ludvigsen').all()
	q2 = find(project='knutsen', asset='ludvigsen', step='model')
	q2.print_()
	print q1
	print q2.all()
	t1 = find({'conditions': [['projectname', 'is', [u'idun_mindre_sukker']],
	                          ['status', 'is', ['rev']],
	                          ['usernames', 'is', [u'Jo']]],
	           'operator': 'and'})

	t2 = {'conditions': [['projectname', 'is', [u'knutsen']],
	                     ['status', 'is', ['ip']],
	                     {'conditions': [['step', 'is', ['shading']],
	                                     ['link_type', 'is', 'Asset']],
	                      'operator': 'and'},
	                     ['link_type', 'is', 'Asset'],
	                     ['usernames', 'is', [u'Heidi']]],
	      'operator': 'and'}
	print 'SHOW PROCESSLIST:',
	db.execute('SHOW PROCESSLIST', print_query=True, print_timing=True)


	prj = m.Project.find_one(m.Project.id==98)
	shots = prj.shots
	assets = prj.shots
	tasks_p = find(project='big_buck_bunny', link_type='Shot', status='ip', execute=True)

	tasks_s = find(shot=shots[0], status='ip', execute=True)

	tasks_a = find(Task.status=='ip', project='big_buck_bunny', asset='rabbit',
	               execute=True)
	tats = 1


	# ------------------------------

	users = [
	    get_users_per_step('Asset', 'knutsen', 'model', print_timing=True),
	    get_users_per_step('Asset', 'knutsen', 'rig', print_timing=True),
	    get_users_per_step('Asset', 'pelle2', print_timing=True),
	    get_users_per_step('Shot', 'pelle2', print_timing=True),
	    get_user_task_count_by_step('Shot', 'big_buck_bunny', print_timing=True)]
	users


	conditions = {'conditions': [['projectname', 'is', [u'solan2']],
	                             ['status', 'is', ['ip']],
	                             {'conditions': [['step', 'is', ['design']],
	                                             ['link_type', 'is', 'Asset']],
	                              'operator': 'and'},
	                             ['link_type', 'is', 'Asset'],
	                             ['usernames', 'is', [u'Are']]],
	              'operator': 'and'}
	tits = find(conditions)
	tits