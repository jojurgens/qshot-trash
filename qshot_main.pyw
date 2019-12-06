import os, sys, time

if 'qshot_deploy' in __file__:
	deploy_dir = os.path.dirname(os.path.dirname(__file__))
	sys.path.append(deploy_dir)
	import qshot_deploy

import _qshot_core as core
QtCore, QtGui, Qt, qapp = core._init_qt()
_MAIN = None

def qshot_main():
	global _MAIN
	if not _MAIN:
		splashcreen  = core.show_splashscreen()
		TM = time.time()
		import qshot
		print 'Import Qshot', round(time.time()-TM, 3)
		tm = time.time()
		import qshot.api
		print 'Import Qshot API', round(time.time()-tm, 3)

		# hack to make splashscreen messages update
		import qshot.gui.splashscreen
		qshot.gui.splashscreen.SPLASH = splashcreen

		tm = time.time()
		import qshot.gui.main
		print 'Import Qshot Loader', round(time.time()-tm, 3)

		tm = time.time()
		_MAIN = qshot.gui.main.QshotWindow(errorlogger='rollbar')
		import qshot.qt.darkscheme as darkscheme
		darkscheme.applyScheme(_MAIN)
		_MAIN.show()

		print 'Load Qshot', round(time.time()-tm, 3)
		print 'Total:', round(time.time()-TM, 3)

		# Don't delete it, a few scripts will continue calling it, so just keep it hidden
		splashcreen.hide()
	else:
		_MAIN.show()
	return _MAIN

if __name__=='__main__':
	import _qshot_core as core
	QtCore, QtGui, Qt, qapp = core._init_qt()
	qshot_main()
	sys.exit(qapp.exec_())