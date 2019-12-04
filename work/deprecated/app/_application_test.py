import os
from application import Application
from qshot.lib.helpers import assert_raises

app_defaults = {'id_2018': ['QsTest', 'app'],
                'save_prefs_to_db': False}


def set_project():
	app1 = Application(**app_defaults)
	assert app1.project is None

	app2 = Application(project='kutoppen', **app_defaults)
	assert app2.project.id == 999

	app2.set_project('elias')
	assert app2.project.id == 1001

	app2.set_project(999)
	assert app2.project.code=='kutoppen'

	app3 = Application(project=999, **app_defaults)
	assert app3.project.code=='kutoppen'

	app4 = Application(project=app3.project, **app_defaults)
	assert app4.project is app3.project

	app2.set_project(app3.project)
	assert app2.project is app3.project

	app5 = Application(**app_defaults)
	assert app5.project is None
	assert_raises(Exception, app1.set_project, None)

	app = Application(**app_defaults)
	app.set_project(set_default=True)
	assert app.project.id == 999

if __name__=='__main__':
	set_project()
	print 'done'
