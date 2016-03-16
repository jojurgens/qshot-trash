import time
TM_IMPORT = TM_TOTAL = time.time()
import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

#import qshot
#qshot.SCHEME = 'light'
from qshot.qt import QtGui,QtCore,Qt

if __name__=='__main__':
	import qshot
	qshot.NO_SPLASHSCREEN = True
	qapp = QtGui.QApplication([])
	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot_beta\splashscreens\qconfig.jpg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()

import qshot.entities.config.page.config_page as config_page

if __name__=='__main__':
	gui = config_page.standaloneCutlist()
	SPLASH.hide()
	qapp.exec_()