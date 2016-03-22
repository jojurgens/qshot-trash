"""
To run this in Maya: ::

import sys, time
if r'C:\qvisten_pipeline\qshot-dev' not in sys.path:
  sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
  sys.path.append(r'C:\qvisten_pipeline\python\py27-x64')
  sys.path.append(r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2016')

import qshot_APP
if not qshot_APP._APP:
  qshot_APP.qshot_APP()
else:
  qshot_APP.qshot_APP()
"""

import os, sys, time
import _qshot_core as core

_APP = None

def qshot_config():
	TM = time.time()
	global _APP
	if not _APP:
		#splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot_beta\splashscreens\qconfig.jpg")
		splashcreen  = core._show_splashscreen('qconfig.jpg')
		import qshot
		qshot.NO_SPLASHSCREEN = True

		import qshot.entities.config.page.config_page as config_page
		print 'Import Qshot Config', round(time.time()-TM, 3)
		tm = time.time()

		_APP = config_page.ConfigEditorApp()
		_APP.show()
		print 'Load Gui', round(time.time()-tm, 3)
		print 'Total:', round(time.time()-TM, 3)
		splashcreen.hide()
		splashcreen.deleteLater()
	else:
		_APP.window.show()
	return _APP

if __name__=='__main__':
	QtCore, QtGui, Qt, qapp = core._init_qt()
	qshot_config()
	sys.exit(qapp.exec_())