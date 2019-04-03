# ------------------------------------------------------------------------------
# set sys.path
import os, sys, imp, time
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
# ------------------------------------------------------------------------------

from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot import Path

_splashscreen = None
if __name__=='__main__':
	qtapp = QtGui.QApplication([])
	font = QtGui.qApp.font();
	font.setPixelSize(12)
	QtGui.qApp.setFont(font)
	try:
		_splash_pix = QtGui.QPixmap(Path(__file__).parent / 'splashscreen.png')
		_splashscreen = QtGui.QSplashScreen(_splash_pix)
		_splashscreen.showMessage('Task Status', QtCore.Qt.AlignTop|QtCore.Qt.AlignRight,
		                          QtCore.Qt.black)
		_splashscreen.show()
	except:
		pass

import qshot.apps.taskstatus.app as app
import qshot.apps.taskstatus.gui as gui
import qshot.qt.darkscheme as scheme

if __name__=='__main__':
	if 'qshot-dev' in __file__:
		import qshot.loggers2
		qshot.loggers2.addSocketHandler()
		qshot.loggers2.setLevel(qshot.loggers2.DEBUG)
	app = app.StatusApp(errorlogger='rollbar' if 'qshot-dev' not in __file__ else '')
	window = app.build_gui()
	app.gui.apply_dark_scheme()
	_splashscreen.hide()
	window.show()

	qapp = QtGui.QApplication.instance()
	sys.exit(qapp.exec_())