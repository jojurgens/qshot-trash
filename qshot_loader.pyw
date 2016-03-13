"""
To run this in Maya: ::

import sys, time
if r'C:\qvisten_pipeline\qshot-dev' not in sys.path:
  sys.path.append(r'C:\qvisten_pipeline\qshot-dev')
  sys.path.append(r'C:\qvisten_pipeline\python\py27-x64')
  sys.path.append(r'C:\qvisten_pipeline\python\py27-x64\PyQt-maya2016')

import qshot_loader
if not qshot_loader._LOADER:
  qshot_loader.qshot_loader()
else:
  qshot_loader.qshot_loader()
"""

import os, sys, time
import _qshot_core as core
import database_config as main_config

_LOADER = None

def qshot_loader():
	global _LOADER
	if not _LOADER:
		splashcreen  = core._show_splashscreen('qshot_loader.jpg')
		TM = time.time()
		import qshot
		print 'Import Qshot', round(time.time()-TM, 3)
		tm = time.time()
		import qshot.api
		print 'Import Qshot API', round(time.time()-tm, 3)


		tm = time.time()
		import qshot.apps.published.published_window as pub
		print 'Import Qshot Loader', round(time.time()-tm, 3)
		tm = time.time()
		_LOADER = pub.PublishApp()
		_LOADER.show()
		print 'Load Loader', round(time.time()-tm, 3)
		print 'Total:', round(time.time()-TM, 3)
		splashcreen.hide()
		splashcreen.deleteLater()
	else:
		_LOADER.window.show()
	return _LOADER

if __name__=='__main__':
	QtCore, QtGui, Qt, qapp = core._init_qt()
	qshot_loader()
	sys.exit(qapp.exec_())