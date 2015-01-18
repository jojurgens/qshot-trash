# -*- coding: utf-8-*-

import time
from qshot.sql.model import DeclarativeBase, TABLES, Asset, Shot, Task, User

from qshot.loggers import register_logger
__debug = register_logger('qshot.sql.save').debug
__critical = register_logger('qshot.sql.save').critical

def set_value(entity_type, entity_id, key, value):
	tm = time.time()
	__debug('set_value: %s(%s).%s = %s' % (entity_type, entity_id, key, value))
	import qshot.sql.model as model
	cls = model.TABLES[entity_type]
	#prinxt 'SELECT id, code, %s FROM `%s` WHERE id=%s' % (key, entity_type, entity_id)
	entity = cls.find_one(cls.id==entity_id)
	setattr(entity, key, value)
	entity.commit()
	data = entity.extract()
	print 'Save (%s sec) %s(%s).%s = %s' % (round(time.time()-tm, 3),
	                                        entity_type, entity_id, key, value)
	return data

def set_multi_value(entity_type, ids, key, value, append=False, separator=''):
	"""Sets given value on matching entity/entities. ``ids`` can be a single int,
	in which case only a single record is updated, or a list of entities to update.

	If column type is string and ``append`` is True, given value is added to each record's valueSets given ``value`` on ``column`` on table of ``entity_type`` matching ``id``
	given ``value`` on ``entity_type``'s table *same* value on several records at once.
	If ``append`` adds to string or adds entities etc"""
	__debug('set_multi_value: %s(%s).%s = %s' % (entity_type, ids, key, value))
	import qshot.sql.model as model
	cls = model.TABLES[entity_type]
	#prinxt 'SELECT id, code, %s FROM `%s` WHERE id=%s' % (key, entity_type, entity_id)
	records = cls.find(cls.id.in_(ids))
	for rec in records:
		setattr(rec, key, value)
	cls.commit()
	return [r.extract() for r in records]


##def _check_records(records):
##	if not records:
##		return {}
##	elif isinstance(user_records, (list, tuple)):
##		return dict((x.id, x) for x in records)
##	elif isinstance(records, dict):
##		return records
##	else:
##		raise TypeError("'records' must be dict or list")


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
##
##def _create_tasks_check_entities(entities):
##	entity_ids = None
##	if all([[isinstance(x, DeclarativeBase) for x in entities]]):
##		pass
##	elif all([[isinstance(x, (int, long)) for x in entities]]):
##		entity_ids = entities
##	elif all([[isinstance(x, dict) for x in entities]]):
##		entity_ids = [x['id'] for x in entities]
##	else:
##		raise TypeError("All members of 'entities' msy be SqlAlchemy record, int or dict")
##	if entity_ids:
##		table = TABLES[link_type]
##		entities = table.find(getattr(table, 'id').in_(entity_ids))
##	return entities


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


##def update_tasks(tasks, commit=True, artist=-1, status=-1,
##                 duration=-1, start_date=-1, due_date=-1,
##                 user_records = None):
##	'''Helper fuction for updating multiple tasks at once.'''
##	tm = time.time()
##	if not isinstance(tasks, (list, tuple)):
##		raise TypeError("'tasks' must be list")
##	#tasks = tasks or []
##	updated = []
##	#linked_entities = linked_entities or []
##
##	user_records  = _check_records(user_records)
##	#asset_records = _check_records(asset_records)
##	#shot_records  = _check_records(shot_records)
##
##	if artist !=- 1 and not isinstance(artist, User):
##		if isinstance(artist, id):
##			artist_id = artist['id']
##		elif isinstance(artist, dict):
##			artist_id = artist['id']
##
##		artist = user_records.get(artist_id)
##		if not artist:
##			artist = User.find_one(User.id==artist_id)
##	del(user_records)
##
##	for task in tasks:
##		if artist != -1:
##			if artist:
##				#artist_record = user_records.get(artist)
##				#if not artist_record:
##				#	artist_record = User.find_one(User.id==artist))
##				users_value = [artist_record]
##				usernames_value = artist_record.shortname
##			else:
##				users_value = []
##				usernames_value = ''
##			#users_value = users_value[0].__repr__()
##			__debug(u'%s.users = [%s]'  % (task.__repr__(),
##			                u','.join([usr.__repr__() for usr in users_value])))
##
##			task.users = users_value
##			task.usernames = usernames_value
##			updated.append(task)
##
##		def set_value(task, key, value):
##			if value != -1:
##				if not hasattr(task, key):
##					raise AttributeError("Table 'Task' has no column '%s'"%key)
##				__debug(u'%s.%s = %s' % (task, key, value))
##				setattr(task, key, value)
##				updated.append(task)
##
##		set_value(task, 'status', status)
##		set_value(task, 'duration', duration)
##		set_value(task, 'start_date', start_date)
##		set_value(task, 'due_date', due_date)
##
####		if status != -1:# and status != task.status:
####			__debug(u'%s.status = %s' % (task, status))
####			task.status = status
####			updated.append(task)
####
####		if duration != -1:
####			__debug(u'%s.status = %s' % (task, status))
####			task.status = status
####			updated.append(task)
##
##	if commit:
##		Task.session.commit() # RAISE DATABASE HERE
##
##		message = 'Saved %i task%s in %s seconds\n' \
##			% (len(set(updated)), ('','s')[len(updated)>1], time.time()-tm)
##		__critical(message)
##		print message
##
##
##	return list(set(updated))
##
##{'comment': -1,
## 'status': u'rej',
## 'artist': -1,
## 'entity_type': 'Asset',
## 'entities': [('Task', 21849)],
## 'step': u'model',
## 'meta_override': None,
## 'comment_status': -1}
##
##{'comment': -1,
## 'status': u'apr',
## 'artist': -1,
## 'entity_type':
## 'Asset', 'entities': [('Asset', 4281)],
## 'step': u'shading',
## 'meta_override': None,
## 'comment_status': -1}
##
##
##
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