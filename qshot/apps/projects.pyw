from __future__ import print_function
import os, sys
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
	qapp = QtGui.QApplication([])

	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\qprojects.jpg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()

	import qshot.qt.darkscheme as scheme
	import qshot.entities.project.page.project_page as prpage
	import time
	tm = time.time()
	qapp = QtGui.QApplication.instance()
	gui = prpage.ProjectWindow(None)
	scheme.applyScheme(gui)
	gui.show()
	SPLASH.hide()
	print( 'BUILD WINDOW', round(time.time()-tm, 3))
	sys.exit(qapp.exec_())