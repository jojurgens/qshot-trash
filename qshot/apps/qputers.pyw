import os, sys, imp


if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

	import qshot
	qshot._QGRID_ENTITY = False

	from qshot.qt import QtGui, QtCore, Qt
	qapp = QtGui.QApplication([])

	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, Qt.AlignBottom|Qt.AlignLeft, Qt.blue)
	_splash_pix = QtGui.QPixmap(qshot.PACKAGE_ROOT+"/splashscreens\qconfig.jpg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()

import qshot.entities.computer.page.computer_window as computer_window

if __name__=='__main__':
	computer_window.launch(SPLASH)