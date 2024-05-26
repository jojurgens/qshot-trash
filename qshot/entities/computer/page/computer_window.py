import os, sys, time
TM_TOTAL = TM_IMPORT = time.time()

# ------------------------------------------------------------------------------

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

	import qshot
	qshot._QGRID_ENTITY = False

	from _init_qt import show_qshot_splashscreen
	qapp, SPLASH = show_qshot_splashscreen(
		'qshot_2.5',
		applyStyle = None, #_qshot_bootstrap.GUI_STYLE,
		max_dimensions = [500, 600]
	)
else:
	SPLASH = None

# ------------------------------------------------------------------------------

import qshot
import qshot.core
import qshot.qt
from qshot.qt import QtGui, QtCore, Qt
from qshot.config import default_projects
import qshot.icons2 as qicons
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme
import qshot.entities.computer.page.computer_page as page
import qshot.qt.window as qtwindow
TM_IMPORT = round(time.time()-TM_IMPORT, 3)

APP_ID = [qshot.__id2__,'qputers']

class Window(qtwindow.FunkyWindow):
	def __init__(self):
		super(Window, self).__init__(
			None,
			windowId=APP_ID,
			autoSaveSettings = True,
			autoRestoreSettings = True,
			processGroupId = 'qputers',
			defaultSize=(1400, 1000)
		)
		self.DICT = self.__dict__
		qshot.qt.set_windows_app_id('qputers')

	def bootstrap(self, APPX):
		self.app18 = qshot.connect_app2018(self, APPX, 'Window')
		self.config_global = main_config.GuiConfig(self, app=self.app18,
		                                           standalone=True)
		self.app18.window = self

	def _build(self):
		no_project = default_projects['NO_PROJECT']
		self.page = page.Page(
			None, self.app18,
			objectName2018='PuterPage',
			project = no_project,
			gridConfig = {}
		)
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

class ComputerGuiApp(qshot.core.Application):
	def page(self):
		return self.window.page

def launch(splashscreen=None):
	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	QtGui.QApplication.processEvents() # ok

	qshot._QGRID_ENTITY = False
	app = ComputerGuiApp(id_2018=APP_ID)
	gui = Window()
	gui.bootstrap(app)
	app.gui.apply_dark_scheme(widget=gui)
	gui._build()
	gui.show()
	if splashscreen:
		splashscreen.hide()

	sys.exit(qapp.exec_())

if __name__=='__main__':
	launch(SPLASH)