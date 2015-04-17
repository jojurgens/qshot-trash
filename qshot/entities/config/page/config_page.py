import time
TM_IMPORT = TM_TOTAL = time.time()
import qshot.gui.pages.entity_page
from qshot.api.dbx import execute
from qshot.qt import QtGui,QtCore,Qt
import qshot.gui.main_config as main_config
import qshot.qt.darkscheme as scheme
TM_IMPORT = round(time.time()-TM_IMPORT, 3)

class Page(qshot.gui.pages.entity_page.EntityPage):
	page_type = 'Config'

	_config_overrides = {
	    'config': {
	        'auto_load': True
	    }
	}
	def load(self, *args, **kwargs):
		data = execute('SELECT * FROM Config')
		for d in data:
			if not d['entity_type']:
				d['entity_type'] = 'Config'
		self.GRID._on_data_loaded(data,
				                  caller='ConfigPage.load',
				                  emit_selection_changed=False)

	def reload(self, *args, **kwargs):
		self.load()

class CutListWindow(QtGui.QMainWindow):
	def __init__(self):
		super(CutListWindow, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__
		self._app_id = qshot.__id__
		self.config_global = main_config.Config(self)
		print 'load config', round(time.time()-tm, 3)
		self.build()
		self.setWindowTitle('Qshot Config')
		#self.setWindowIcon(qicons.launcher.conform_blue.QIcon)

	def build(self):
		ARGS = {
		    'app_id': qshot.__id__,
		    'config_global': self.config_global}

		tm = TM = time.time()
		self.page = Page(None, projectname=None,
		                 app_id = self._app_id,
		                 config_global = self.config_global)
		scheme.applyScheme(self.page.widget)
		self.page.build()
		self.setCentralWidget(self.page.widget)

	def show(self):
		self.restoreSettings()
		super(CutListWindow, self).show()

	def closeEvent(self, event):
		qsettings = self.config_global.save()
		self.page.filterBar.reel_combo.saveSettings()
		qsettings.setValue('ConfigWindow_geo', self.saveGeometry())
		qsettings.setValue('ConfigWindow_state', self.saveState())

	#@qshot.catch_errors
	def restoreSettings(self):
		qsettings = QtCore.QSettings(*self._app_id)
		if qsettings.value('window_geo'):
			self.restoreGeometry(qsettings.value('ConfigWindow_geo'))
			self.restoreState(qsettings.value('ConfigWindow_state'), 1)

def standaloneCutlist():
	tm_build = time.time()
	#
	tm_build = time.time()
	gui = CutListWindow()
	#gui.show()
	QtGui.QApplication.processEvents()
	#tm_build = round(time.time()-TM_TOTAL, 3)

	tm_load = time.time()
	gui.page.load()
	gui.show()

	print '-'*80
	print 'Imports    ', TM_IMPORT
	print 'Built in   ', tm_build
	print 'Load in    ', round(time.time()-tm_load, 3)
	print 'Total      ', round(time.time()-TM_TOTAL, 3)
	return gui

if __name__=='__main__':
	app = QtGui.QApplication([])
	gui = standaloneCutlist()
	app.exec_()