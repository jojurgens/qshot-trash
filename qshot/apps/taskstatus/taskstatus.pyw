if __name__ == '__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, sys
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

import qshot
from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id

_splashscreen = None
if __name__=='__main__':
	qtapp = QtGui.QApplication([])
	font = QtGui.qApp.font();
	font.setPixelSize(12)
	QtGui.qApp.setFont(font)
	try:
		_splash_pix = QtGui.QPixmap(qshot.Path(__file__).parent / 'splashscreen.png')
		_splashscreen = QtGui.QSplashScreen(_splash_pix)
		_splashscreen.showMessage('Task Status', QtCore.Qt.AlignTop|QtCore.Qt.AlignRight,
		                          QtCore.Qt.black)
		_splashscreen.show()
	except:
		pass

import qshot.apps.taskstatus.app as app
import qshot.apps.taskstatus.gui as gui

if __name__=='__main__':
	from qshot.lib.qdebug import make_debug_hotkeys
	if qshot.DEV2022:
		from qshot import loggers
		loggers.addSocketHandler()
		loggers.QSHOT_LOGGER.setLevel(loggers.DEBUG)
	app = app.StatusApp()
	window = app.build_gui()
	make_debug_hotkeys(window)
	app.gui.apply_dark_scheme()
	_splashscreen.hide()
	window.show()

	qapp = QtGui.QApplication.instance()
	sys.exit(qapp.exec_())