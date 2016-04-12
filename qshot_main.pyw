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
import _qshot_core as core
QtCore, QtGui, Qt, qapp = core._init_qt()
#from qshot.qt import QtGui, QtCore, Qt
#import qshot.gui

_MAIN = None

def qshot_main():
	global _MAIN
	if not _MAIN:
		splashcreen  = core.show_splashscreen('qshot_2.5.5.jpg')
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
		_MAIN = qshot.gui.main.QshotWindow()
		import qshot.qt.darkscheme as darkscheme
		darkscheme.applyScheme(_MAIN)
		_MAIN.show()
		print 'Load Qshot', round(time.time()-tm, 3)
		print 'Total:', round(time.time()-TM, 3)
		splashcreen.hide()
		# no dont delete it, a few loading scripts will continue calling it, so just keep it hidden
		##splashcreen.deleteLater()
	else:
		_MAIN.show()
	return _MAIN

if __name__=='__main__':
	import _qshot_core as core
	QtCore, QtGui, Qt, qapp = core._init_qt()
	qshot_main()
	sys.exit(qapp.exec_())