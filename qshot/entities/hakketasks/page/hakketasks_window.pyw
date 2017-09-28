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

from qshot.qt import QtGui,QtCore,Qt
if __name__=='__main__':
	import qshot
	qshot.NO_SPLASHSCREEN = True
	qappl = QtGui.QApplication([])
	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\splashscreens\klatremus.jpg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()

import qshot.entities.hakketasks.page.hakketasks_page as page

if __name__=='__main__':
	import qshot.application
	import qshot.gui.main_config as main_config

	# First initialize the application
	app2017 = qshot.application.QshotApp(None, name='qshot')
	app2017.set_project('hakkebakke')
	config_global = main_config.GuiConfig(None, app2017)

	# Initialize the gui
	import hakketasks_page
	gui = hakketasks_page.HakkeWindow(None, app2017, config_global)
	gui.build()
	gui.show()
	qappl.exec_()