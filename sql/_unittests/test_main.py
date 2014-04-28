# set sys.path
# ------------------------------------------------------------------------------
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------
from random import randint
import qshot.sql.api as api
import qshot.sql.model as m
import qshot.sql.config as config

SQLITE = True

def test1():
	config.AUTO_ADD = False
	config.AUTO_COMMIT = False
	name = 'unittest_%04d' % randint(0,9999)

	if config.UNITTEST_SQLITE:
		m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	if config.PRINT_SESSION_ID:
		print 'Project',m.Project._SESSION
		print 'Shot',   m.Shot._SESSION
		print 'Task',   m.Task._SESSION

	project = api.create_project('prj_'+name)
	seq     = api.create_seq('sq_'+name, project=project)
	shot    = api.create_shot('sh_'+name, sequence=seq)

	project.session.add_all([project, seq, shot])
	assert (project.id, seq.id, shot.id) == (None, None, None)
	project.session.commit()
	assert [x is not None for x in (project.id, seq.id, shot.id)] == [True,True,True]

	assert project.sequences == [seq]
	assert project.shots == [shot]

	assert seq.project_id == project.id
	assert seq.project is project

	assert shot.project_id == project.id
	assert shot.project is project
	assert seq.shots == [shot]

	assert shot.project_id == project.id
	assert shot.project is project
	assert shot.sequence_id == seq.id
	assert shot.sequence is seq
	assert shot.seqname == 'sq_'+name


def test2():
	name = 'unittest_%04d' % randint(0,9999)
	config.AUTO_ADD = True
	config.AUTO_COMMIT = True

	if config.UNITTEST_SQLITE:
		m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	project = api.create_project(code = 'prj_'+name,
	                             name = 'Project_'+name.capitalize(),
	                             product = 'Tasty Chocolates',
	                             type = 'commercial',
	                             technique = '3d')
	seq1 = api.create_seq(name+'_seq01', project=project)
	seq2 = api.create_seq(name+'_seq02', project=project)
	shots = []
	for i in range(5):
		shots.append(api.create_shot(name+'_seq01_s00%i'%i, sequence=seq1))
	for i in range(5):
		shots.append(api.create_shot(name+'_seq01_s00%i'%i, sequence=seq2))

	shot1_tasks = [
		api.create_task(shots[0], 'anim',  'rej', 'bobby'),
		api.create_task(shots[0], 'light', 'hld', 'billy'),
		api.create_task(shots[0], 'light', 'wtg', 'bobby')]
	shot2_tasks = [
		api.create_task(shots[0], 'anim',  'fin', 'bobby'),
		api.create_task(shots[0], 'light', 'ip',  'bobby'),
		api.create_task(shots[0], 'light', 'wtg', 'billy')]
	#SESSION.commit()

	# !!! cannot use Shot.query or Shot.find, because it's using the default
	# MySql session. Todo: make this tests
	#SESSION.query(m.Shot).filter(m.Shot.sequence==seq1).all()
	seq1_shots = m.Shot.find(m.Shot.sequence==seq1)
	seq1_shots

if __name__=='__main__':
	test1()
	test2()