__all__ = ['create', 'update', 'create_or_update', 'create_if',
           'get_users_per_step', 'get_user_task_count_by_step', 'find']
import time
import datetime as dt
import qshot
import qshot.config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.api._base as base
import qshot.sql.model as m
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.sql.helpers as sqh
import qshot.api.query as api_query
import qshot.config_tasks as config_tasks
Task = m.Task

NULL = qshot.NULL
ENTITY_TYPE = 'Task'
TABLE = m.Task
SET_TASK_DURATION = False

import qshot.loggers as _logg
LOG = _logg.register_logger(_logg.get_logname(__file__))


def find(*args, **kwargs):
	# Api 2.5 find() not used on tasks yet - Task Sidebar are using COUNT, and Task page
	# load executes the sql statement. Leave it til after release
	if CONFIG.IS_DEV and not kwargs.get('api_version')==1:
		import qshot.api.find as api_find
		return api_find.find('Task', *args, **kwargs)
	else:
		return _find(*args, **kwargs)



def _find(conditions = None,  # args to queryset
         dates      = None,
         text_search = '',
         columns    = None,
         group_by   = None,
         order_by   = None,
         joinedload = None,
         exclude_omitted = True,
         # simple clauses
         id         = qshot.NO_VALUE,
         code       = qshot.NO_VALUE,
         project    = qshot.NO_VALUE,
         #project_id = qshot.NO_VALUE,
         #projectname= qshot.NO_VALUE,
         asset      = qshot.NO_VALUE,
         #asset_id   = qshot.NO_VALUE,
         shot       = qshot.NO_VALUE,
         #shot_id    = qshot.NO_VALUE,
         step       = qshot.NO_VALUE,
         status     = qshot.NO_VALUE,
         usernames  = qshot.NO_VALUE,
         start_date = qshot.NO_VALUE,
         due_date   = qshot.NO_VALUE,
         duration   = qshot.NO_VALUE,
         link_type  = qshot.NO_VALUE,

         #caller = '',

         *expressions,
         **kwargs
    ):
	"""
	Basic examples: ::

	    >>> q1 = find(project='knutsen', asset='ludvigsen')
		>>> q1.all()
		[Task(code='ludvigsen_design', id=21576),
		 Task(code='ludvigsen_model', id=21668),
		 Task(code='ludvigsen_proxy', id=22896),
		 (etc...)

		 >>> q2 = find(project='knutsen', asset='ludvigsen', step='model')
		 >>> q2.all()
		 [Task(code='ludvigsen_model', id=21668)]
	"""
	LOG.debug('api.task.find %s' % conditions)
	expressions = list(expressions)

	ARGS = {}
	for k, v in locals().copy().items():
		if k == 'ARGS':
			continue
		elif v == -1:
			ARGS[k] = None
			'no_value break'
		elif v == qshot.NO_VALUE:
			ARGS[k] = None
		elif isinstance(v, _BinaryExpression):
				expressions.append(v)
				# may 18:  Set BinaryExpression args to None, not -1
				ARGS[k] = None
		else:
			ARGS[k] = v

	QUERY_ARGS = {}
	for k in ('conditions', 'text_search', 'columns', 'group_by', 'order_by',
	          'exclude_omitted', 'joinedload', 'expressions'):
		QUERY_ARGS[k] = ARGS.pop(k)

	del(conditions, dates, columns, group_by, order_by, joinedload,
	    exclude_omitted, id, code, project, asset, shot, expressions,
	    step, status, usernames, start_date, due_date, duration, link_type)

	# TASK SPECIFIC sanity check
	if ARGS['asset'] not in (None, -1) and ARGS['link_type'] not in ('Asset',-1, None,''):
		raise ValueError("Cannot filter by asset when 'link_type' is set to '%s'" % ARGS['link_type'])
	if ARGS['shot'] not in (None, -1) and ARGS['link_type'] not in ('Shot',-1, None,''):
		raise ValueError("Cannot filter by shot when 'link_type' is set to '%s'" % ARGS['link_type'])

	# Resolve links. This may fire off separate queries, so lots of optimisation
	# to do here. We should cache the entities, and use id if that is whats passed.
	if isinstance(ARGS['asset'], (int,long)):
		QUERY_ARGS['expressions'].append(
		        TABLE.asset_id == ARGS['asset'])
	elif isinstance(ARGS['shot'], (int,long)):
		QUERY_ARGS['expressions'].append(
		        TABLE.shot_id == ARGS['shot'])
	else:
		if ARGS['project']  == -1:
			ARGS['project'] = None
			#'no_value break'
		if ARGS['project']  == qshot.NO_VALUE:
			ARGS['project'] = None
		if ARGS['project']:
			ARGS['project'] = base.resolve_entity('Project', ARGS['project'])
			"""
			something really isnt working here:
			DOESNT WORK:
			   QUERY_ARGS['expressions'].append(Task.project_id==ARGS['project'].id)
			WORKS:
			   QUERY_ARGS['expressions'].append(Task.project_id==ARGS['project'].id)
			"""
			QUERY_ARGS['expressions'].append(TABLE.project_id==ARGS['project'].id)

		for k in ('shot', 'asset'):
			if ARGS[k] not in (-1,'',None):
				ARGS[k] = base.resolve_entity(k.capitalize(), ARGS[k], project=ARGS['project'])
				QUERY_ARGS['expressions'].append(getattr(TABLE, k+'_id') == ARGS[k].id)

	#kwargs = {}
	for k, v in ARGS.items():
		if k in TABLE.columns():
			if k not in ('asset', 'shot', 'project')\
			   and v not in (-1, None, ''):
				QUERY_ARGS['expressions'].append(getattr(TABLE, k) == ARGS.pop(k))
				#QUERY_ARGS[k] = ARGS.pop(k)

##		if k not in ('conditions', 'caller', 'text_search', 'dates', 'columns',
##		             'group_by', 'order_by', 'exclude_omitted', 'joinedload',
##		             'extract', 'execute', 'magic', 'expressions', 'kwargs'):
##			if v != -1:
##				kwargs[k] = v

	# --------------------------------------------------------------------------
	queryset = api_query.QuerySet(ENTITY_TYPE, **QUERY_ARGS)
	q = queryset.query
	# --------------------------------------------------------------------------

	if ARGS['dates']: # TASK SPECIFIC, though not really
		date_query = api_query.DateQuery(q, ARGS['dates'])
		date_query.print_()
		q = date_query.query

	queryset.query = q
	return queryset



def _check_records(records):
	if not records:
		return {}
	elif isinstance(user_records, (list, tuple)):
		return dict((x.id, x) for x in records)
	elif isinstance(records, dict):
		return records
	else:
		raise TypeError("'records' must be dict or list")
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
# 2.6
def create(entity,
           step =  '',
           status = NULL,
           artist = NULL,
           code   = NULL,
           project = NULL,
           pipeline_task = True,
           allow_no_artist = False,
           commit =  True,
           **kwargs):

	if pipeline_task:
		if not entity:
			raise qshot.ArgumentError('pipeline_task must specify entity')

		if not isinstance(entity, (m.DeclarativeBase, dict)):
			raise TypeError('yeah, i know. improve this')

		entity = base.resolve_entity(entity['entity_type'], entity)
		LOG.info('Create task %s %s %s' %  (entity.projectname, entity.code, step))

		if entity.entity_type not in ('Asset', 'Shot'):
			raise base.IntegrityError('Tasks can only be linked to shots or assets (for now)')

		for x,y in [('status',status), ('artist',artist),('code',code)]:
			if y in (-1,'',None):
				raise qshot.ArgumentError('%s=%s' % (x,y))

	if not pipeline_task:
		if project:
			project = base.resolve_entity('Project', project)
		else:
			project = None
	else:
		project = entity.project

	if code in (-1,'',None, NULL):
		# todo: Should just raise if creating new task and equivalent task
		# already exist for given entity/step?
		if pipeline_task:
			# auto set code on pipeline tasks
			code = entity.code+'_'+str(step).lower()
		else:
			raise qshot.ArgumentError('Task.code missing')

	task = Task(code = code,
                project = project,
                step = step)

	if pipeline_task:
		task[entity.entity_type.lower()] = entity
	else:
		task.link_type = kwargs.pop('link_type')

	update(task,
	       artist=artist,
	       status=status,
	       allow_no_artist=allow_no_artist,
		   commit=False, **kwargs)

	task.add_to_session()
	if commit:
		task.commit()
	return task


def update(tasks,
           artist     = NULL,
           status     = NULL,
           bid_days   = NULL,
           days_adjust= NULL,
           duration   = NULL,  # 48471 deprecate Task.duration/duration_str
           duration_str = NULL,# 48471 deprecate Task.duration/duration_str
           progress   = NULL,
           worked     = NULL,
           start_date = NULL,
           due_date   = NULL,
           custom_task= False,
           user_records = None,
           allow_no_artist = False,
           commit = True):
	'''Helper function for updating multiple tasks at once.'''
	tm = time.time()
	if not isinstance(tasks, (list, tuple)):
		tasks = [tasks]
	tasks = base.resolve_entities('Task', tasks)
	#tasks = tasks or []
	updated = []
	#linked_entities = linked_entities or []

	#if artist:
	# TODO 2014-01
##	breakdown_hack = ''
##	if isinstance(artist, str) and 'Day' in artist:
##		# solan breakdown hack 986598
##		breakdown_hack = artist
##		artist = -1
	if not allow_no_artist and artist in (-1,'',None) and 'qshot-dev' in __file__:
		raise qshot.ArgumentError('NULL')

	if artist not in ('', -1, None, [], NULL):
		artist_record = base.resolve_user(artist, records=user_records)
	else:
		artist_record = None

	for task in tasks:
##		if breakdown_hack:
##			# solan breakdown hack 986598
##			task.usernames = breakdown_hack
##			updated.append(task)

		if artist not in (-1, NULL):
			if artist_record:#artist not in (None,[]):
				#if task.users != [artist_record]:
				task.users = [artist_record] # fires off a lot of queries!
				task.usernames = artist_record.shortname
			else:
				task.users = []
				task.usernames = ''
##			LOG.debug(u'%s.users = [%s]'  % (task.__repr__(),
##			                u','.join([usr.__repr__() for usr in artist_record])))

			updated.append(task)

		def set_value(task, key, value):
			#if value is None:
			#	raise qshot.ArgumentError('%s=None' % key)
			if value not in (-1, NULL):
				if not hasattr(task, key):
					raise AttributeError("Table 'Task' has no column '%s'"%key)
				LOG.debug(u'%s.%s = %s' % (task, key, value))
				if task[key] != value:
					setattr(task, key, value)
					updated.append(task)

		if not isinstance(status, basestring) and status not in (NULL, None,-1, qshot.NULL):
			# maybe this solves the status set to NULL issue
			status = status['code']
		set_value(task, 'status', status)
		set_value(task, 'duration', duration)
		set_value(task, 'bid_days', bid_days)
		set_value(task, 'days_adjust', days_adjust)
		#set_value(task, 'duration_str', duration_str)# 48471 deprecate Task.duration/duration_str
		set_value(task, 'worked', worked)
		set_value(task, 'progress', progress)
		set_value(task, 'custom_task', custom_task)

		# may 19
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

		if SET_TASK_DURATION:
			if start_date not in (None,-1) or due_date not in (None,-1) :
				if task.start_date not in (None,-1) and task.due_date not in (None,-1) :
					# todo: move to model
					__set_task_duration(task, False)

	if commit:
		Task.session.commit() # RAISE DATABASE HERE

		message = 'Saved %i task%s in %s seconds\n' \
			% (len(set(updated)), ('','s')[len(updated)>1], time.time()-tm)
		LOG.critical(message)
		print message

	return list(set(updated))

# SATAN # 48471 deprecate Task.duration/duration_str
if SET_TASK_DURATION:
	def __set_task_duration(task, commit=True):
		import qshot.lib.helpers as h
		import datetime as dt

		# probably redundant; model already asserts that all dates are datetime, not date
		if isinstance(task.start_date, dt.date):
			task.start_date = dt.datetime.combine(task.start_date, dt.datetime.min.time())
		if isinstance(task.due_date, dt.date):
			task.due_date = dt.datetime.combine(task.start_date, dt.datetime.min.time())

		if task.start_date > task.due_date:
			return
		if task.start_date == task.due_date:
			duration = '1d'
		else:
			duration = h.time_pretty(task.due_date-task.start_date,
				                     shortnames=True, h=False, m=False, s=False)
		task.duration_str = duration # 48471 deprecate Task.duration/duration_str

		if commit:
			task.commit()


#def create(link, step, status='wtg'

def create_or_update(step, entities, **kwargs):
	'''
	Given a list of entities (Asset, Shot, etc) and/or Tasks for a single step,
	updates those that are tasks with given values. For those entities that are
	*not* tasks, creates NEW tasks with given values.

	This does not check if entities already have tasks of given step.

	This function is SUPER LAME, it only accepts arguments as ('Shot',id) etc.
	That gonna change.'''

	# separate the tasks from assets/shots
	# todo: check that production entities are of same type, or handle both
	if not isinstance(entities, (list, tuple)):
		entities = [entities]
	task_ids = [e[1] for e in entities if e[0]=='Task']
	linked_entity_types = [e[0] for e in entities if e[0]!='Task']
	linked_entity_ids = [e[1] for e in entities if e[0]!='Task']

	if len(set(linked_entity_types))>1:
		raise ArithmeticError('More than one entity type')

	if task_ids:
		TASKS = Task.find(Task.id.in_(task_ids))
	else:
		TASKS = []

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
		LOG.critical(u'Create Task %s' % e.code+'_'+step.lower())
		new_task = Task(code = e.code+'_'+step.lower(),
		                project = e.project,
		                step = step)
		#link_type = entity_type
		setattr(new_task, e.__tablename__.lower(), e)
		TASKS.append(new_task)
		new_tasks.append(new_task)

		Task.session.add(new_task)
	#Task.session.commit()

	#del(e, new_task, task_ids, linked_entity_ids)

	return update(TASKS, **kwargs)

if __name__=='__main__':
	import qshot
	task = create(None, None,
	              code='Do this shit and then do that shit, oh baby',
	              project = 'elias',
	              artist = 'jo',
	              pipeline_task = False)
	task


def create_if(entity, step, **kwargs):
	'''refactored create_or_update(). Less lame'''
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

def get_users_per_step(entity_type='', projectname='', step='', count=True,
                       thumbnail=False, print_timing=False):
	"""Helper function to get all users with tasks on given step on given project.

	For example, ``get_users_per_step('Asset', 'knutsen', 'model')`` will produce the
	following query, and return a dict looking something like this: ::


	    SELECT User.id AS "id", User.name AS "name", User.shortname AS "shortname",
		      User.active AS "active", COUNT(User.id) AS "task_count", User.sg AS "sg"
		FROM (SELECT Task.id AS `Task_id`  FROM Task
		    WHERE Task.retired = 0
		        AND Task.link_type='Asset'
		        AND Task.projectname='knutsen'
		        AND Task.step='model'
		) AS anon_1
		INNER JOIN `x_Task_User` AS `x_Task_User_1` ON anon_1.`Task_id` = `x_Task_User_1`.`Task_id`
		INNER JOIN USER ON User.id = `x_Task_User_1`.`User_id`
		GROUP BY User.id
		ORDER BY User.name

		# result:
		['active': 1,
		 'entity_type': 'Asset',
		 'id': 826,
		 'name': u'Chuckie Banana',
		 'shortname': u'Chuckie',
		 'task_count': 10}]

	"""
	# This is just taking too bloody long
	LOG.debug("get_users_per_step('%s', '%s', '%s', %s, %s)"
	          % (entity_type,projectname,step,count,thumbnail))

	tt = '\t\t'
	count = ('', 'COUNT(User.id) AS "task_count", ')[count]
	thumbnail = ('', 'User.path_thumbnail AS "path_thumbnail", ')[thumbnail]

	format_strings = {'count': ('COUNT(User.id) AS "task_count", '
	                            if count else ''),
	                  'thumbnail': ('User.path_thumbnail AS "path_thumbnail", '
	                                if thumbnail else '')}
	##('', 'User.path_thumbnail AS "path_thumbnail", ')[thumbnail])]
	query = ['''
		SELECT	User.id AS "id", User.name AS "name", User.shortname AS "shortname",
		User.active AS "active", {count}{thumbnail}User.sg AS "sg"
		FROM (SELECT Task.id AS `Task_id`  FROM Task
	    	WHERE Task.retired = 0'''.format(**format_strings)]

	if entity_type:
		query.append("\t\tAND Task.link_type='%s'"%entity_type)
	if projectname:
		query.append("\t\tAND Task.projectname='%s'"%projectname)
	if step:
		query.append("\t\tAND Task.step='%s'"%step)

	query.append(''') AS anon_1
		INNER JOIN `x_Task_User` AS `x_Task_User_1` ON anon_1.`Task_id` = `x_Task_User_1`.`Task_id`
		INNER JOIN USER ON User.id = `x_Task_User_1`.`User_id`
		GROUP BY User.id
		ORDER BY User.name /* 8798 */''')

	query = '\n'.join(query)
	tm = time.time()
	result = sqh.execute(query,
		                 print_timing = print_timing,
		                 print_query = _logg.print_calls['startup'],
		                 caller = '\napi.task.task.find.CachedQueries')
	tm = round(time.time()-tm, 3)
	if tm > 0.2:
		LOG.important('get_users_per_step() took %s seconds' % tm)

	for r in result:
		r['entity_type'] = entity_type
		r['step'] = step
		r['projectname'] = projectname
		#r['user_task_count_conditions'] = {'step': step, 'projetname': projectname}

	return result


_ALL_BLOODY_USERS = {'Shot':{}, 'Asset':{}, 'Sequence':{}}
def get_all_project_users(entity_type='', projectname='', count=True,
                          thumbnail=False, print_timing=False):
	"""``get_users_per_step()`` is just taking too bloody long. It's been fixed in 3.0"""
	if not _ALL_BLOODY_USERS[entity_type].get(projectname):
		users = get_users_per_step(entity_type, projectname, step='', count=count,
		                           thumbnail=thumbnail, print_timing=True)
		_ALL_BLOODY_USERS[entity_type][projectname] = users
	return _ALL_BLOODY_USERS[entity_type][projectname]

def get_user_task_count_by_step(entity_type, projectname, print_timing=False):
	'''Calls ``get_users_per_step`` for each task step on given ``entity_type``
	in given ``project``.'''
	#_debug('%s, %s' % (entity_type, projectname))
	tm = time.time()
	users = {}
	#tm = time.time()
	if _ALL_BLOODY_USERS:
		bloody_users = get_all_project_users(entity_type, projectname)
		for step in config_tasks.get_steps(entity_type,projectname):
			users[step] = bloody_users
	else:
		for step in config_tasks.get_steps(entity_type,projectname):
			users[step] = get_users_per_step(entity_type, projectname, step, print_timing)

	if print_timing:
		print 'get_user_task_count_by_step', entity_type, round(time.time()-tm, 4)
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
	sqh.execute('SHOW PROCESSLIST', print_query=True, print_timing=True)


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