import time
from qshot.api._base import resolve_entity, resolve_entities
import qshot.sql.model as m
from sqlalchemy.sql.expression import _BinaryExpression
import qshot.sql.helpers as sqh
import qshot.api.query as query
Task = m.Task

from qshot.loggers import register_logger, get_logname
__debug = register_logger(get_logname(__file__)).debug
__critical = register_logger(get_logname(__file__)).critical

def find(conditions = None,  # args to queryset
         dates      = None,
         text_search = '',
         columns    = None,
         group_by   = None,
         order_by   = None,
         joinedload = None,
         exclude_omitted = True,

         # args to this function
         extract = False,
         execute = False,
         magic   = True,

         # simple clauses
         id         = -1,
         code       = -1,
         project    = -1,
         #project_id = -1,
         #projectname= -1,
         asset      = -1,
         #asset_id   = -1,
         shot       = -1,
         #shot_id    = -1,
         step       = -1,
         status     = -1,
         usernames  = -1,
         start_date = -1,
         due_date   = -1,
         duration   = -1,
         link_type  = -1,

         caller = '',

         *binary_expressions
    ):
	binary_expressions = list(binary_expressions)

	ARGS = locals().copy()
	for k, v in ARGS.items():
		if isinstance(v, _BinaryExpression):
			binary_expressions.append(v)
			ARGS[k] = -1

	del(conditions, dates, columns, group_by, order_by, joinedload,
	    exclude_omitted, id, code, project, asset, shot,
	    step, status, usernames, start_date, due_date, duration,
	    link_type, extract, execute, magic, caller)

	# sanity check
	if ARGS['asset'] != -1 and ARGS['link_type'] not in ('Asset',-1, None,''):
		raise ValueError("Cannot filter by asset when 'link_type' is set to '%s'" % link_type)
	if ARGS['shot'] != -1 and ARGS['link_type'] not in ('Shot',-1, None,''):
		raise ValueError("Cannot filter by shot when 'link_type' is set to '%s'" % link_type)

	# Resolve links. This may fire off separate queries, so lots of optimisation
	# to do here. We should cache the entities, and use id if that is whats passed.
	ARGS['project'] = resolve_entity('Project', ARGS['project'])
	ARGS['asset']   = resolve_entity('Asset', ARGS['asset'], ARGS['project'])
	ARGS['shot']    = resolve_entity('Asset', ARGS['shot'], ARGS['project'])

	kwargs = {}
	for k, v in ARGS.items():
		if k not in ('conditions', 'caller', 'text_search', 'dates', 'columns',
		             'group_by', 'order_by', 'exclude_omitted', 'joinedload',
		             'extract', 'execute', 'magic', 'binary_expressions'):
			if v != -1:
				kwargs[k] = v

	queryset = query.QuerySet('Task', ARGS['conditions'],
	                          text_search = ARGS['text_search'],
	                          columns = ARGS['columns'],
	                          group_by = ARGS['group_by'],
	                          order_by = ARGS['order_by'],
	                          exclude_omitted = ARGS['exclude_omitted'],
	                          joinedload = ARGS['joinedload'])
	q = queryset.query

	if ARGS['dates']:
		date_query = query.DateQuery(q, ARGS['dates'])
		q = date_query.query

	for k, v in kwargs.items():
		if k == 'project':
			# but what the FUCK:
			#q = q.filter(Task.project == v)
			# gives us '`Task`.project_id = NULL'
			q = q.filter(Task.project_id == v.id)
			assert isinstance(v, m.Project)
		elif k=='shot':
			q = q.filter(Task.shot_id == v.id)
		elif k=='asset':
			q = q.filter(Task.asset_id == v.id)

		else:
			q = q.filter(getattr(Task, k) == v)

	if binary_expressions:
		q = q.filter(*binary_expressions)

	queryset.query = q

	if ARGS['extract']:
		return [t.extract() for t in queryset.all()]
	elif ARGS['execute']:
		return queryset.all()
	else:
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


def update(tasks,
           artist = -1,
           status = -1,
           duration = -1,
           duration_str = -1,
           progress = -1,
           worked = -1,
           start_date = -1,
           due_date = -1,
           user_records = None,
           commit = True):
	'''Helper fuction for updating multiple tasks at once.'''
	tm = time.time()
	if not isinstance(tasks, (list, tuple)):
		tasks = [tasks]
	#tasks = tasks or []
	updated = []
	#linked_entities = linked_entities or []

	#if artist:
	# TODO 2014-01
	if artist not in ([],None,'', -1):
		artist_record = resolve_entity('User', artist, records=user_records)
	else:
		artist_record = artist
	#asset_records = _check_records(asset_records)
	#shot_records  = _check_records(shot_records)

##	if artist !=- 1 and not isinstance(artist, m.User):
##		if isinstance(artist, (int,long)):
##			artist_id = artist
##		elif isinstance(artist, dict):
##			artist_id = artist['id']
##
##		artist_record = user_records.get(artist_id)
##		if not artist:
##			artist_record = m.User.find_one(m.User.id==artist_id)
##	del(user_records)

	for task in tasks:
		if artist != -1:
			if artist:
				task.users = [artist_record]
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
				setattr(task, key, value)
				updated.append(task)

		set_value(task, 'status', status)
		set_value(task, 'duration', duration)
		set_value(task, 'duration_str', duration_str)
		set_value(task, 'worked', worked)
		set_value(task, 'progress', progress)
		set_value(task, 'start_date', start_date)
		set_value(task, 'due_date', due_date)

##		if status != -1:# and status != task.status:
##			__debug(u'%s.status = %s' % (task, status))
##			task.status = status
##			updated.append(task)
##
##		if duration != -1:
##			__debug(u'%s.status = %s' % (task, status))
##			task.status = status
##			updated.append(task)

	if commit:
		Task.session.commit() # RAISE DATABASE HERE

		message = 'Saved %i task%s in %s seconds\n' \
			% (len(set(updated)), ('','s')[len(updated)>1], time.time()-tm)
		__critical(message)
		print message

	return list(set(updated))


def create_or_update(step, entities, **kwargs):
	'''Given a list of entities (Asset, Shot, etc) and/or Tasks for a single step,
	updates those that are tasks with given values. For those entities that are
	*not* tasks, creates NEW tasks with given values.

	This does not check if entities already have tasks of given step; it
	assumes that the caller has figured that out already.'''

	# separate the tasks from assets/shots
	# todo: check that production entities are of same type, or handle both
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
		else:
			raise NotImplementedError(entity_type)


	e, new_task, new_tasks = None,None,[]
	for e in entities:
		__critical(u'Create Task %s' % e.code+'_'+step.lower())
		new_task = Task(code = e.code+'_'+step.lower(),
		                project = e.project,
		                step = step,
		                link_type = entity_type)
		setattr(new_task, e.__tablename__.lower(), e)
		TASKS.append(new_task)
		new_tasks.append(new_task)

		Task.session.add(new_task)
	#Task.session.commit()

	#del(e, new_task, task_ids, linked_entity_ids)

	update(TASKS, **kwargs)



if __name__=='__main__':
	prj = m.Project.find_one(m.Project.id==98)
	shots = prj.shots
	assets = prj.shots
	tasks_p = find(project='big_buck_bunny', link_type='Shot', status='ip', execute=True)

	tasks_s = find(shot=shots[0], status='ip', execute=True)

	tasks_a = find(Task.status=='ip', project='big_buck_bunny', asset='rabbit',
	               execute=True)
	tats = 1
