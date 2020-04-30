import os, sys, time
TM_TOTAL = TM_IMPORT = time.time()

# ------------------------------------------------------------------------------

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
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
else:
	SPLASH = None

# ------------------------------------------------------------------------------

import qshot
import qshot.core
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt
from qshot.config import default_projects
import qshot.lib.debug
import qshot.qt.spyder.icon_manager as ima
import qshot.icons2 as qicons
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme
import qshot.entities.computer.page.computer_page as page
TM_IMPORT = round(time.time()-TM_IMPORT, 3)

class Window(QtGui.QMainWindow):
	def __init__(self):
		super(Window, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__
		qshot.qt.set_windows_app_id('qputers')

	def bootstrap(self, APPX):
		self.app18 = qshot.connect_app2018(self, APPX, 'Window')
		self.config_global = main_config.GuiConfig(self, app=self.app18,
		                                           standalone=True)
		self.app18.window = self

	def _build(self):
		tm = TM = time.time()
		no_project = default_projects['NO_PROJECT']
		self.page = page.Page(None, self.app18,
							  objectName2018='PuterPage',
							  project = no_project,
							  gridConfig = {})
		self.page.buildPage()

		scheme.applyScheme(self)
		self.setCentralWidget(self.page.widget)
		self.setWindowTitle('QPuters - Qshot %s' % qshot.__version__)
		##self.setWindowIcon(self.style().standardIcon(QtGui.QStyle.SP_ComputerIcon))
		self.setWindowIcon(qicons.launcher.computer.QIcon)

		if not qshot.DEBUGMODE:
			# Temp hide right tabs until form actually works
			self.page.GUI.page_layout.mainSplitter_contentRight.hide()


	def view(self):
		return self.page.pageGrid.view3()

	def show(self):
		self.restoreSettings()
		super(Window, self).show()
		#SPLASH.hide()

	def closeEvent(self, event):
		qsettings = self.config_global.save()
		qsettings.setValue('Window_geo', self.saveGeometry())
		qsettings.setValue('Window_state', self.saveState())

	def restoreSettings(self):
		qsettings = QtCore.QSettings(*self.app18.__id__)
		if not qsettings.allKeys():
			self.resize(1500, 800)
		if qsettings.value('Window_geo'):
			self.restoreGeometry(qsettings.value('Window_geo'))
			self.restoreState(qsettings.value('Window_state'), 1)

class ComputerGuiApp(qshot.core.Application):
	def page(self):
		return self.window.page

def launch(splashscreen=None):
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	QtGui.QApplication.processEvents() # ok

	qshot._QGRID_ENTITY = False
	appx = ComputerGuiApp(id_2018=[qshot.__id2__,'QPuters3'])
	gui = Window()
	gui.bootstrap(appx)
	appx.gui.apply_dark_scheme(widget=gui)
	gui._build()
	gui.show()
	if splashscreen:
		splashscreen.hide()

	sys.exit(qapp.exec_())

if __name__=='__main__':
	launch(SPLASH)