"""
To run this in Maya: ::

import sys, time
if r'C:\qvisten_pipeline\qshot-dev' not in sys.path:
  sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
  sys.path.append(r'C:\qvisten_pipeline\python\py27-x64')
  sys.path.append(r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2016')

import qshot_MAIN
if not qshot_MAIN._MAIN:
  qshot_MAIN.qshot_MAIN()
else:
  qshot_MAIN.qshot_MAIN()
"""

import os, sys, time
#import qshot.core as qsc
import qshot.core._qt as _qt

_MAIN = None

def qshot_main():
	QtCore, QtGui, Qt, qapp = _qt._init_qt()
	global _MAIN
	if not _MAIN:
		splashcreen  = _qt.show_splashscreen('qshot_3.0.jpg')
		TM = time.time()
		import qshot
		qshot.QGRID_ENTITY = False

		# hack to make splashscreen messages update
		import qshot.gui.splashscreen
		qshot.gui.splashscreen.SPLASH = splashcreen

		print 'Import Qshot', round(time.time()-TM, 3)
		tm = time.time()
		import qshot.api
		print 'Import Qshot API', round(time.time()-tm, 3)

		tm = time.time()
		import qshot.gui.main
		print 'Import Qshot Loader', round(time.time()-tm, 3)

		tm = time.time()
		_MAIN = qshot.gui.main.QshotGuiApp(errorlogger='rollbar')
		_MAIN.show()

		print 'Load Qshot', round(time.time()-tm, 3)
		print 'Total:', round(time.time()-TM, 3)

		# Hide, don't delete it, a few scripts will continue calling it, so just keep it hidden
		splashcreen.hide()
	else:
		_MAIN.show()
	return _MAIN

if __name__=='__main__':
	#import qshot.core._qt as _qt
	#QtCore, QtGui, Qt, qapp = _qt._init_qt()
	app = qshot_main()
	sys.exit(app.gui.qapplication.exec_())