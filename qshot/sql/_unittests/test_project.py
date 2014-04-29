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

def _setup_project_users():
	name = 'unittest_%04d' % randint(0,9999)

	if config.UNITTEST_SQLITE:
		m.set_sqlite_session('sqlite', in_memory=config.UNITTEST_IN_MEMORY)

	project = api.create_project('prj_'+name)
	user1   = api.create_user('usr', name+'a')
	user2   = api.create_user('usr', name+'b')
	project.users = [user1, user2]
	project.session.commit()
	return project

def test1():
	_setup_project_users()

	project = m.Project.query().one()
	extract = project.extract()
	extract


def test2():
	_setup_project_users()
	users = m.User.query().all()
	extract = users[0].extract(), users[1].extract()
	extract

if __name__=='__main__':
	test1()
	test2()