from random import randint
import qshot.sql.api as api
import qshot.sql.model as m
import qshot.sql.helpers as sqh
#import qshot.sql.events as events
#events.NO_EVENTS2 = True
import qshot.sql.config as config
#m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)


def test_task_note_count():
	p = m.Project.find_one(m.Project.code=='test_project')
	task1,task2,task3 = map(lambda i: m.Task(code=str(i), step='anim', project=p), (0,1,3))
	note1,note2,note3 = map(lambda i: m.Note(code=str(i), project=p), (0,1,3))

	task1.notes = [note1, note2]
	task2.notes = [note3]
	task1.note_count

	assert task1.note_count == {}
	assert task2.note_count == {}
	assert task3.note_count == {}

	m.Task.commit()

	assert task1.note_count['open'] == 2
	assert task2.note_count['open'] == 1
	assert task3.note_count == {}

	task1.notes = []
	assert task1.note_count['open'] == 2
	m.Task.commit()
	assert task1.note_count == {}

	taskX = m.Task('x', project=p)
	noteX = m.Note(code='X', project=p)
	noteX.tasks = [taskX]
	assert taskX.note_count == {}
	m.Task.commit()
	assert taskX.note_count['open'] == 1


def test_task_note_count__when_step_is_changed():
	p = m.Project.find_one(m.Project.code=='test_project')
	task = m.Task(code=str(i), project=p)
	note = m.Note(code='xx', project=p), (0,1,3))

	task1,task2,task3 = map(lambda i: m.Task(code=str(i), step='anim', project=p), (0,1,3))
	note1,note2,note3 = map(lambda i: m.Note(code=str(i), project=p), (0,1,3))








if __name__=='__main__':
	test_task_note_count()
	#test_note__link_tasks_to_note()