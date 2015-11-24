import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
from qshot.qt import QtGui, QtCore, Qt
if __name__=='__main__':
	APP = QtGui.QApplication([])

	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\qshot_conform.jpg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()

qshot.NO_SPLASHSCREEN = True
from qshot.entities.cut.page.cut_page import cutlistWindow


if __name__=='__main__':
	#app = QtGui.QApplication([])
	#app.pro2cessEvents()
	gui = cutlistWindow(SPLASH)
	sys.exit(APP.exec_())
	sys.exit(APP.exec_())