import qshot.sql.model as m
import qshot.sql.events as events
events.NO_EVENTS = True
import qshot.sql.config as config
m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

def test_task__auto_set_link_type():
	ass = m.Asset('ass')
	#ass.add_to_session()
	task1 = m.Task('task1', step='anim', asset=ass)
	task2 = m.Task('task1', step='comp') # should raise Task.before_insert

	assert task1.link_type == 'Asset'
	assert task2.link_type is None

	ass.tasks.append(task2)
	assert task2.link_type == 'Asset'

	task1.asset = None
	assert task1.link_type is None

	task1.asset = ass
	assert task1.link_type == 'Asset'
	assert task2.link_type == 'Asset'
	ass.tasks = []
	assert task1.link_type is None
	assert task2.link_type is None

	m.Project.session.flush()

if __name__=='__main__':
	test_note__link_tasks_to_note()