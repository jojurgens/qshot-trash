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
# ------------------------------------------------------------------------------

import qshot
import qshot.core
from qshot.qt import QtGui,QtCore,Qt
from qshot.config import default_projects
import qshot.qt.spyder.icon_manager as ima
import qshot.entities.computer.page.form.computer_form as form


if __name__=='__main__':
	import  qshot
	qapp = QtGui.QApplication([])
	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(qshot.PACKAGE_ROOT+"/splashscreens\qconfig.jpg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()
	QtGui.QApplication.processEvents() # ok

import qshot.icons2 as qicons
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme
import qshot.entities.computer.page.computer_menu as computer_menu
TM_IMPORT = round(time.time()-TM_IMPORT, 3)


class Page(entity_page.EntityPage):
	page_type = 'Computer'

	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'show_all_when_no_filters': True,
	        'side_tabs': [
	            ('Form', {'class': form.Form,
	                      'trf_pageType': 'Computer',
	                      'trf_hello': '12qdqde',
	                      'code': 'computer',
	                      'name': 'Machine Info',
	                      'icon': 'shotgun.User'})]
	    },
	    'classes': {
	        'GridContextMenuX': computer_menu.ViewContextMenu,
	        'GridContextMenuX_module': computer_menu
	    },
	}
	def _afterBuild(self):
		self._initialLoad(force=True)

##	def reloadGridFromPage(self, caller='', *x, **xx):
##		#if self.toolBar._qubeOnly.isChecked():
##		#	filters = [['tagstr', 'is_not', '']]#: self.toolBar._qubeOnly.isChecked()}
##		#else:
##		#	filters = []
##		self.loadManager.gigaLoad(filters=filters)



class Window(QtGui.QMainWindow):
	def __init__(self):
		super(Window, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__

	def bootstrap(self, APPX):
		self.app18 = qshot.connect_app2018(self, APPX, 'Window')
		self.config_global = main_config.GuiConfig(self, app=self.app18,
		                                           standalone=True)
		self.app18.window = self


	def _build(self):
##		ARGS = {
##			'app_id': ['qshot', 'ComputerPage-1'],
##			'config_global': self.config_global}

		tm = TM = time.time()
		no_project = default_projects['NO_PROJECT']
		self.page = Page(None, self.app18,
		                 objectName2018='PuterPage',
		                 project = no_project,
		                 #projectname = no_project['code'],
				         #config_global = self.config_global,
				         #config_page = {'hideSidePanelFuckYouVeryMuch': True,
		                 #               'project': no_project,
		                 #               'projectname': no_project['code']},
		                #hideSidePanelFuckYouVeryMuch = True,
		                 #               'project': no_project,
		                 #               'projectname': no_project['code']}
				         gridConfig = {})
		self.page.buildPage()

		scheme.applyScheme(self)
		self.setCentralWidget(self.page.widget)
		self.setWindowTitle('QPuters')
		self.setWindowIcon(ima.icon2('desktop', color=QtGui.QColor(66, 66, 66)))

		# why is right tabs showing up. just fix it
		#self.GUI.mainSplitter_contentRight.hide()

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

def launch():
	qshot._QGRID_ENTITY = False
	appx = ComputerGuiApp(id_2018=[qshot.__id2__,'QPuters2'])
	gui = Window()
	gui.bootstrap(appx)
	appx.gui.apply_dark_scheme(widget=gui)
	gui._build()
	gui.show()

	qapp = QtGui.QApplication.instance()
	sys.exit(qapp.exec_())


if __name__=='__main__':
	launch()
