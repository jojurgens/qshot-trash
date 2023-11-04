from __future__ import print_function
import warnings
import qshot
from qshot import api
from qshot.sql.model import Task

def oh_my_god_what_a_mess(note, step, tasks=None):  # THIS IS USED!
	if not step:
		note.tasks = []
		return

	elif tasks:
		tasks = api.resolve('Task', tasks)

	elif note.linked_entity_type=='Asset':
		linked_entities = note.assets
		linked_ids = [x.id for x in note.assets]
		tasks = Task.find(Task.asset_id.in_(linked_ids),
		                  Task.step == step)
	elif note.linked_entity_type=='Shot':
		linked_entities = note.shots
		linked_ids = [x.id for x in note.shots]
		tasks = Task.find(Task.shot_id.in_(linked_ids),
	                      Task.step == step,
	                      precommit = qshot._NOCOMMIT)
	elif note.linked_entity_type=='Slate':
		return
	else:
		raise Exception('%s not implemented' % note.linked_entity_type)

	if not linked_ids:
		warnings.warn('No linked entities found')

	if not tasks:
		# Since we know the note's parent entity and the step, we can create
		# any missing tasks. We currently only support creating tasks on a
		# single parent entity, but that be fixed in the future when we start
		# supporting notes with multiple entity links.
		task = api._create_task(linked_entities[0],
								step = step,
								status = 'wtg',
								project = note.project,
								commit=False)
		tasks = [task]
		#note.commit()
		#note.tasks = tasks
		#note.commit()
		#note.shots
		#note.versions
	elif tasks:
		note.tasks = tasks
	note.set_thumbnail()
	note.commit()


def __link_tasks_to_note(note, tasks, append=False): # NOT IN USE!
	"""Links a list of tasks to the current note"""
	# 2.x/3.0 versions of this method are slightly different - should combine
	if qshot.config.debug2.AUTO_LINK_NOTE_TASKS != 'duplicate_method':
		return step
	note.DONT_SET_THUMBNAIL =  True
	if not tasks:
		return None
	if not all([isinstance(t, Task) for t in tasks]):
		raise TypeError('tasks not Task')

	all_tasks = tasks
	if append:
		print('NOT TESTED e30ejd')
		tasks = tasks[:]
		#all_tasks.extend(note.tasks)
		all_tasks.extend([t for t in note.tasks if t not in tasks])

	if len(set([t.step for t in all_tasks])) != 1:
		raise Exception('Tasks with different step')

	task_entities = [t.entity for t in all_tasks]
	task_entities = list(set(task_entities))
	task_entity_type = [t.__tablename__ for t in task_entities]
	task_entity_type = list(set(task_entity_type))
	if len(task_entity_type) != 1:
		raise Exception('tasks connected to different types')

	if not tasks:
		raise Exception('no matching tasks')

	if append:
		print('NOT TESTED e30ejd')
		note.tasks.extend([t for t in tasks if t not in note.tasks]) # new ones first or last?
	else:
		note.tasks = tasks

	note.linked_entity_type = task_entity_type[0]
	note.step = tasks[0].step

	if hasattr(note, 'DONT_SET_THUMBNAIL'):
		note.set_thumbnail()
	return True

def __goddamn_note_tasks(note): # NOT IN USE!
	step = note.step
	#note.DONT_SET_THUMBNAIL =  True
	if not step:
		# set Note.tasks to None if step is None. # Fixme: too much magic?
		note.tasks = []
		return step

	tasks = None
	if note.linked_entity_type=='Asset':
		linked_entities = note.assets
		linked_ids = [x.id for x in note.assets]
		if getattr(note, '_auto_create_tasks', False):
			tasks = Task.find(Task.asset_id.in_(linked_ids),
		                      Task.step == step)
	elif note.linked_entity_type=='Shot':
		linked_entities = note.shots
		linked_ids = [x.id for x in note.shots]
		if getattr(note, '_auto_create_tasks', False):
			tasks = Task.find(Task.shot_id.in_(linked_ids),
		                      Task.step == step,
		                      precommit = qshot._NOCOMMIT)
	else:
		raise Exception('not implemented')

	if not linked_ids:
		warnings.warn('No linked entities found')

	if getattr(note, '_auto_create_tasks', False) and not tasks:
		# Since we know the note's parent entity and the step, we can create
		# any missing tasks. We currently only support creating tasks on a
		# single parent entity, but that be fixed in the future when we start
		# supporting notes with multiple entity links.
		from qshot.api import task as api_task
		task = api_task._create_task(linked_entities[0],
		                            step = step,
		                            status = 'wtg',
		                            project = note.project,
		                            commit=False)
		tasks = [task]
		note.commit()
		note.tasks = tasks
		note.commit()
		note.shots
		note.notes
		note.versions
		pass
	elif tasks:
		note.tasks = tasks

	del(note.DONT_SET_THUMBNAIL)
	# Set thumbnail to same as on task or Asset/Shot
	note.set_thumbnail()