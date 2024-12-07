from qshot.qt import QtGui

if __name__=='__main__':
	qapp = QtGui.QApplication([])

	import qshot.gui.manage as qshot_manage
	qapp, splashscreen = qshot_manage._showSplashScreen()
	QSHOT = qshot_manage.launch(None, splashscreen)

	import qshot.apps.taskstatus.app as taskstatus
	TASKSTATUS = [taskstatus.StatusApp()]
	TASKSTATUS.append(TASKSTATUS[0].build_gui())
	TASKSTATUS[1].show()

	from qshot.apps.qclock.__main__ import run as qclock_run
	QCLOCK = qclock_run(exec_=False)

	import qload.launch
	QLOAD = qload.launch.launch(project='spermageddon')

	import qload_beta.launch
	QLOAD = qload_beta.launch.launch(project='fullgass')

	from qshot.entities.project.form.create_project_form import dialog_factory as create_project_form
	CR_PROJECT = create_project_form(
		mode='create', add_debug_hotkeys=True, exec_=False
	)

	from qshot.gui.explorer.entity_types.shot_explorer import _demo
	ex = _demo(exec_=False)

	print('HAPPY BALLS')
	qapp.exec_()
