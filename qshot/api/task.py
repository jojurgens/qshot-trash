import time
import datetime as dt
import qshot
import qshot._config as CONFIG
import qshot.configg.gui as CONFIG2
import qshot.api._base as base
import qshot.sql.model as m
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.sql.helpers as sqh
import qshot.api.find as api_find
import qshot.api.query as api_query
import qshot.config_tasks as config_tasks
Task = m.Task

ENTITY_TYPE = 'Task'
TABLE = m.Task
SET_TASK_DURATION = False

from qshot.loggers import register_logger, get_logname, TIMING_QUERY
__debug = register_logger(get_logname(__file__)).debug
__critical = register_logger(get_logname(__file__)).critical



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

def create(entity,
           step =  '',
           status = -1,
           artist = -1,
           code = -1,
           commit =  True,
           **kwargs):
	if not isinstance(entity, (m.DeclarativeBase, dict)):
		raise TypeError('yeah, i know. improve this')
	entity = base.resolve_entity(entity['entity_type'], entity)
##	elif len(args)==2:
##		assert isinstance(args[0], (basestring))
##		assert isinstance(args[0], (basestring, int, long, dict, m.DeclarativeBase))
##		entity = base.resolve_entity(*args)
##	else:
##		raise ArithmeticError('Must pass entity_type and identifier, or entity')

	#for k,v in (('step',step), (status,'status')):
	if not step:
		raise base.IntegrityError('Task.step may not be NULL')

	if entity.entity_type not in ('Asset', 'Shot'):
		raise base.IntegrityError('Tasks can only be linked to shots or assets (for now)')

	#status = status or 'wtg'
	#artist = artist or []

	if not isinstance(entity, m.DeclarativeBase): # msut improve
		raise TypeError("'entity' must be an SqlAlchemy instance")

	if code in ('',None):
		code
	if code in (-1,'',None):
		code = entity.code+'_'+step.lower()

		task = Task(code = code,
		            project = entity.project,
		            step = step) # may
	#            status = status,
	#            artist = artist)
	#if not artist:
	#	task.usernames = '' # hack
	#setattr(task, entity.entity_type.lower(), )
	task[entity.entity_type.lower()] = entity
##	if entity.entity_type=='Asset':
##		task.asset = entity
##	elif entity.entity_type=='Shot':
##		task.shot = entity

	task.add_to_session()
	if artist not in (None,-1) or status not in (None,-1) or kwargs:
		update(task, artist=artist, status=status, commit=commit, **kwargs)
	return task


def update(tasks,
           artist = -1,
           status = -1,
           bid_days = -1,
           duration = -1,
           duration_str = -1,
           progress = -1,
           worked = -1,
           start_date = -1,
           due_date = -1,
           user_records = None,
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
	breakdown_hack = ''
	if isinstance(artist, str) and 'Day' in artist:
		# solan breakdown hack 986598
		breakdown_hack = artist
		artist = -1
	elif artist not in (-1, None, []):
		if isinstance(artist, basestring) and 'Tangseth' in artist:
			artist = 'Oyvind Tangseth'
		artist_record = base.resolve_user(artist, records=user_records)

	for task in tasks:
		if breakdown_hack:
			# solan breakdown hack 986598
			task.usernames = breakdown_hack
			updated.append(task)

		if artist != -1:
			if artist not in (None,[]):
				if task.users == [artist_record]:
					task
				task.users = [artist_record] # fires off a lot of queries!
				task.usernames = artist_record.shortname
			else:
				task.users = []
				task.usernames = ''
##			__debug(u'%s.users = [%s]'  % (task.__repr__(),
##			                u','.join([usr.__repr__() for usr in artist_record])))

			updated.append(task)

		def set_value(task, key, value):
			if value != -1:
				if not hasattr(task, key):
					raise AttributeError("Table 'Task' has no column '%s'"%key)
				__debug(u'%s.%s = %s' % (task, key, value))
				if task[key] != value:
					setattr(task, key, value)
					updated.append(task)

		if not isinstance(status, basestring) and status not in (None,-1):
			status = status['code']
		set_value(task, 'status', status)
		set_value(task, 'duration', duration)
		set_value(task, 'bid_days', bid_days)
		#set_value(task, 'duration_str', duration_str)
		set_value(task, 'worked', worked)
		set_value(task, 'progress', progress)

		# may 19
		def set_date(task, key, value):
			# todo: move to odel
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
		__critical(message)
		print message

	return list(set(updated))

# SATAN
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
		task.duration_str = duration

		if commit:
			task.commit()


#def create(link, step, status='wtg'

def create_or_update(step, entities, **kwargs):
	'''
	Given a list of entities (Asset, Shot, etc) and/or Tasks for a single step,
	updates those that are tasks with given values. For those entities that are
	*not* tasks, creates NEW tasks with given values.

	This does not check if entities already have tasks of given step; it
	assumes that the caller has figured that out already.

	This function is SUPER LAME, it only accepts arguments as ('Shot',id) etc. That gonna change.'''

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
		__critical(u'Create Task %s' % e.code+'_'+step.lower())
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
                       thumbnail=False, print_timing=False, scoped_session=False):
	"""Helper function to get all users with tasks on given step on given project.

	For example, ``get_users_per_step('Asset', 'knutsen', 'model')`` will produce the
	following query, and return a dict looking something like this: ::

	    SELECT User.id AS "id", User.name AS "name", User.shortname AS "shortname",
		      User.active AS "active", COUNT(User.id) AS "task_count", User.sg AS "sg"
		FROM (SELECT Task.id AS `Task_id`  FROM Task
		    WHERE (Task.retired != 1 OR Task.retired IS NULL)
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
	#if not CONFIG.debug['load_asset_sidebar']:
	#	return []
	__debug('%s, %s, %s' % (entity_type, projectname, step))
	TIMING_QUERY.append("get_users_per_step('%s', '%s', '%s', %s, %s)"
	                    % (entity_type,projectname,step,count,thumbnail))
	if print_timing: print TIMING_QUERY[-1]

	tt = '\t\t'
	count = ('', 'COUNT(User.id) AS "task_count", ')[count]
	thumbnail = ('', 'User.path_thumbnail AS "path_thumbnail", ')[thumbnail]

	query = ['''
		SELECT	User.id AS "id", User.name AS "name", User.shortname AS "shortname",
		User.active AS "active", {count}{thumbnail}User.sg AS "sg"
		FROM (SELECT Task.id AS `Task_id`  FROM Task
	    	WHERE (Task.retired != 1 OR Task.retired IS NULL)'''.format(**locals())]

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
	result = sqh.execute(query,
		                 print_timing = print_timing,
		                 print_query = CONFIG2.print_calls['startup'],
		                 caller = '\napi.task.task.find.CachedQueries',
	                     scoped_session = scoped_session)
	for r in result:
		r['entity_type'] = entity_type
		r['step'] = step
		r['projectname'] = projectname
		#r['user_task_count_conditions'] = {'step': step, 'projetname': projectname}
	#print '^'*90p; print query
	return result



def get_user_task_count_by_step(entity_type, projectname,
                                print_timing=False, scoped_session=False):
	'''Calls ``get_users_per_step`` for each task step on given ``entity_type``
	in given ``project``.'''
	#_debug('%s, %s' % (entity_type, projectname))
	tm = time.time()
	import qshot.config_tasks as cfg
	users = {}
	#tm = time.time()
	for step in config_tasks.get_steps(entity_type,projectname):
		users[step] = get_users_per_step(entity_type, projectname, step,
		                                 print_timing, scoped_session=scoped_session)

	TIMING_QUERY.append("get_user_task_count_by_step - '%s' - '%s"
	                    % (entity_type, round(time.time()-tm, 4)))
	if print_timing: print TIMING_QUERY[-1]
	return users



##def create_tasks(link_type, step, entities, commit = True,
##                 artist=-1, status='wtg',
##                 duration=-1, start_date=-1, due_date=-1,
##                 user_records = None):
##	'''Helper function for creating multiple task with specified ``step``
##	- one for each entity listed in ``entities``. Sets assignees, status etc
##	if specified'''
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
##		__critical(u'Create Task %s' % e.code+'_'+step.lower())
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
##		__critical(u'Create Task %s' % e.code+'_'+step.lower())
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
##		elif artist != -1:
##			if artist:
##				artist_record = User.find_one(User.id==artist)
##				users_value = [artist_record]
##				usernames_value = artist_record.shortname
##			#else:
##			#	users_value = []
##			#	usernames_value = ''
##			#users_value = users_value[0].__repr__()
##			__debug(u'%s.users = [%s]'  % (task.__repr__(),
##			                u','.join([usr.__repr__() for usr in users_value])))
##
##			task.users = users_value
##			task.usernames = usernames_value
##			updated.append(task)
##
##		if status != -1:# and status != task.status:
##			__debug(u'%s.status = %s' % (task, status))
##			task.status = status
##			updated.append(task)
##
##	Task.session.commit() # RAISE DATABASE HERE
##
##	message = 'Saved %i task%s in %s seconds\n' \
##	    % (len(set(updated)), ('','s')[len(updated)>1], time.time()-tm)
##	__critical(message)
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