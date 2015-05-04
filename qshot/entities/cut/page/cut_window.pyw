from cut_page import *

if __name__=='__main__':
	APP = QtGui.QApplication([])

	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\qshot_conform.jpg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()

	#gui = standaloneCutlist(SPLASH)

#import qshot.qt.window2 as qt_window




if __name__=='__main__':
	#app = QtGui.QApplication([])
	#app.processEvents()
	gui = cutlistWindow(SPLASH)
	sys.exit(APP.exec_())
	sys.exit(APP.exec_())