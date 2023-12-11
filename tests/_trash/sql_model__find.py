import qshot.api as api
from qshot.api import _create_task
import qshot.sql.model as m
from qshot.api.sequence import create_sequence
from qshot.api.shot import create_shot


def test_db():
	from random import randint


	project = m.Project('prj')
	seq1     = create_sequence('sq1', project=project, return_type='record')
	seq2     = create_sequence('sq2', project=project, return_type='record')

	shot1 = create_shot('q1_sh1', sequence=seq1, title='hello banana')
	shot1_tasks = [
		_create_task(shot1, 'anim', 'fin', 'Milt Kahl'),
		_create_task(shot1, 'light', 'fin', 'Gordon Willis'),
		_create_task(shot1, 'comp', 'wtg', 'Frans Hals')]

	shot2 = create_shot('q1_sh2', sequence=seq1)
	shot2_tasks = [
		_create_task(shot2, 'anim', 'apr', 'Ollie Johnston'),
		_create_task(shot2, 'light', 'ip', 'Gordon Willis'),
		_create_task(shot2, 'comp', 'wtg', 'Gordon Willis')]

	shot3 = create_shot('q2_sh3', sequence=seq2, comments='hello banana')
	shot3_tasks = [
		_create_task(shot3, 'anim', 'fin', 'Ollie Johnston'),
		_create_task(shot3, 'light', 'fin', 'Gregg Toland'),
		_create_task(shot3, 'comp', 'wtg', 'Frans Hals')]

	shot4 = create_shot('q2_sh4', sequence=seq2)
	shot4_tasks = [
		_create_task(shot4, 'anim', 'fin', 'Milt Kahl'),
		_create_task(shot4, 'light', 'fin', 'Gregg Toland'),
		_create_task(shot4, 'comp', 'wtg', 'Auguste Renoir')]

	shot5 = create_shot('q2_sh5', sequence=seq2)
	shot5_tasks = [
		_create_task(shot5, 'anim', 'fin', 'Milt Kahl'),
		_create_task(shot5, 'light', 'fin', 'Billy Bitzer'),
		_create_task(shot5, 'comp', 'wtg', 'Bobby Banana')]

	return locals()


def test_find_shots_by_tasks():
	db = test_db()
	project = db['project']
	shot1, shot2, shot3, shot4, shot5 =\
	    db['shot1'], db['shot2'], db['shot3'], db['shot4'], db['shot5']
	#shot2.tasks = shot2_tasks
	#m.Task.shot



	#project.session.commit()

	a = find.find_shots_by_task(project,
		               [{'assignee': 'Gordon Willis', 'step':'light'}])
	a2 = find.find_shots_by_task(project,
		               [{'assignee': 'Ollie Johnston', 'step':'anim'}])
	b = find.find_shots_by_task(project,
		               [{'assignee': 'Gordon Willis', 'step':'comp'}])
	c = find.find_shots_by_task(project,
		               [{'assignee': 'Gordon Willis', 'step':'light'}])
	# global filter
	#d = find.find_shots_by_task(project,
	#	               [{'assignee': ('Frans Hals','Ollie Johnston')}])
	e = find.find_shots_by_task(project,
		               [{'assignee': ('Gordon Willis', 'Auguste Renoir'), 'step':'comp'}])
	f = find.find_shots_by_task(project,
		               [{'assignee': 'Ollie Johnston', 'step':'anim'},
		                {'assignee': 'Gordon Willis', 'step':'comp'}])
	g = find.find_shots_by_task(project,
		               [{'assignee': 'Milt Kahl', 'step':'anim'},
		                {'assignee': ('Gordon Willis', 'Auguste Renoir'), 'step':'comp'}])
	h = find.find_shots_by_task(project,
		               [{'assignee': ('Milt Kahl', 'Ollie Johnston'), 'step':'anim'},
		                {'assignee': ('Bobby Banana', 'Frans Hals'), 'step':'comp'}])


	assert a == [shot1, shot2]
	assert a2 == [shot2, shot3]
	assert b == [shot2]
	assert c == [shot1, shot2]
	#assert d == [shot1, shot2, shot3]
	assert e == [shot2, shot4]
	assert f == [shot2]
	assert f == [shot2]
	assert g == [shot4]
	assert h == [shot1, shot3, shot5]


def test_find_shots():
	import qshot.sql._find.find_tasks as ff

	db = test_db()
	project = db['project']
	shot1, shot2, shot3, shot4, shot5 =\
	    db['shot1'], db['shot2'], db['shot3'], db['shot4'], db['shot5']

	args = dict(
	    project = project,
	    exclude_omitted = True,
	    print_query = True,
	    db_filters = {'all_seqs': False,
	                  'comments': '',
	                  'seqnames': [],
	                  'tasks': [{'assignee': ('Milt Kahl', 'Ollie Johnston'), 'step':'anim'},
	                            {'assignee': ('Bobby Banana', 'Frans Hals'), 'step':'comp'}]})


	a = find.find_shots(**args)
	assert a == [shot1, shot3, shot5]

	args['db_filters']['seqnames'] = ['sq1']
	b = find.find_shots(**args)
	assert b == [shot1]

	args['db_filters']['seqnames'] = []
	args['db_filters']['tasks'] = [{'assignee': 'Milt Kahl', 'step':'anim'}]
	c = find.find_shots(**args)
	assert c == [shot1, shot4, shot5]

	args['db_filters']['comments'] = 'hello banana'
	d = find.find_shots(**args)
	assert d == [shot1]

	args['db_filters']['tasks'] = []
	e = find.find_shots(**args)
	assert e == [shot1, shot3]

	shot1


if __name__=='__main__':
	test_db()
	test_find_shots()
	test_find_shots_by_tasks()