# -*- coding: utf-8-*-

import time
from qshot.sql.model import Asset, Shot, Task, User

from qshot.loggers import register_logger
__debug = register_logger('qshot.sql.save').debug
__critical = register_logger('qshot.sql.save').critical

def set_value(entity_type, entity_id, key, value):
	__debug('set_value: %s(%s).%s = %s' % (entity_type, entity_id, key, value))
	import qshot.sql.model as model
	cls = model.TABLES[entity_type]
	print 'SELECT id, code, %s FROM `%s` WHERE id=%s' % (key, entity_type, entity_id)
	entity = cls.find_one(cls.id==entity_id)
	setattr(entity, key, value)
	entity.session.commit()
	return entity.extract()


def save_task_commentHACK(column, rowdata, value):
	entity_type = rowdata[0]['entity_type']
	step = column.step
	entities = []
	for row in rowdata:
		task = [t for t in row.get('tasks',[]) if t['step']==step]
		if task:
			entities.append(('Task', task[0]['id']))
		else:
			entities.append((row['entity_type'],row['id']))

	save_task(entity_type, step, entities, comment=value)


def save_task(entity_type, step, entities, artist=-1, status=-1, comment=-1,
              comment_status=-1, meta_override=None):
	tm = time.time()
##	message = ("save_task(%(ids)s, artist='%(artist)s', status='%(status)s', "
##	           "comment='%(comment)s', comment_status='%(comment_status)s')") % locals()
##	print message
##	__critical(message)
##	del(message)

	task_ids = [e[1] for e in entities if e[0]=='Task']
	linked_entity_ids = [e[1] for e in entities if e[0]!='Task']

	entities = []
	if linked_entity_ids:
		if entity_type=='Shot':
			entities.extend(Shot.find(Shot.id.in_(linked_entity_ids)))
		elif entity_type=='Asset':
			entities.extend(Asset.find(Asset.id.in_(linked_entity_ids)))
		else:
			raise NotImplementedError(entity_type)

	TASKS = Task.find(Task.id.in_(task_ids))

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
		Task.session.commit()

	del(e, new_task, task_ids, linked_entity_ids)

	updated = []
	for task in TASKS:
		try:
			taskname = unicode(task)
		except:
			taskname = '%TASK %i unicode error' % task.id

		if artist != -1:
			if artist:
				artist_record = User.find_one(User.id==artist)
				users_value = [artist_record]
				usernames_value = artist_record.shortname
			else:
				users_value = []
				usernames_value = ''
			#users_value = users_value[0].__repr__()
			__debug(u'%s.users = [%s]'  % (task.__repr__(),
			                u','.join([usr.__repr__() for usr in users_value])))

			task.users = users_value
			task.usernames = usernames_value
			updated.append(task)

		if status != -1:# and status != task.status:
			__debug(u'%s.status = %s' % (task, status))

			task.status = status
			updated.append(task)

		if comment != -1:# and comment != task.comment:
			__debug(u'%s.comment = %s' % (task, comment))
			task.comment = comment
			updated.append(task)

		if comment_status != -1:# and comment_status != task.comment_status:
			__debug(u'%s.comment_status = %s' % (task, comment_status))
			task.comment_status = comment_status
			updated.append(task)

	Task.session.commit() # RAISE DATABASE HERE

	message = 'Saved %i task%s in %s seconds\n' \
	    % (len(set(updated)), ('','s')[len(updated)>1], time.time()-tm)
	__critical(message)
	print message

	return list(set(updated))


def _save_task__get_shot_meta(colname, override):
	fuckshitcunt= {
            colname: {
                'author': override.get('user',
                                os.getenv('USERNAME', os.getenv('USER'))),
                'date':   override.get('date',
                                dt.datetime.now()),
            }}
	return fuckshitcunt