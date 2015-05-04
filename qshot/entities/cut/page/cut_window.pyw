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
class CutListWindow(QtGui.QMainWindow):
	def __init__(self):
		super(CutListWindow, self).__init__(None)#app_id = qshot.__id__)
		tm = time.time()
		self.DICT = self.__dict__
		self._app_id = ('qshot', 'CutListWindow2')
		self.config_global = main_config.Config(self,
		                                        standalone=True,
		                                        app_id=self._app_id)
		print 'load config', round(time.time()-tm, 3)
		self.build()
		self.setWindowTitle('Qshot Conform (%s)' % qshot.__detailed_version__)
		self.setWindowIcon(qicons.launcher.conform_blue.QIcon)

	def build(self):
		ARGS = {
		    'app_id': qshot.__id__,
		    'config_global': self.config_global}

		tm = TM = time.time()
		self.page = Page(None, projectname='knutsen',
		                 project=main_config._DEFAULT_PROJECTS['knutsen'],
		                 **ARGS)
		scheme.applyScheme(self.page.widget)
		self.page.build()
		self.setCentralWidget(self.page.widget)
		pageLayout = self.page.widget.layout()
		pageLayout.addWidget(QtGui.QPushButton('sdksjdkjsdksjd'))
		self._setupHotkeys()
		self.page.note_widget.setDisabled(True)

	def show(self):
		try:
			self.restoreGeometry(self.config_global.main_window['geometry'])
			self.restoreState(self.config_global.main_window['state'], 1)
		except:
			print 'Restoring window geometry failed'
		tabWidget = self.page.note_widget.parent().parent()
		widget    = self.page.note_widget.parent().parent().parent().parent()
		splitter  = self.page.note_widget.parent().parent().parent().parent().parent()
		super(CutListWindow, self).show()
		self.restoreSettings()

	def closeEvent(self, event):
		qsettings = self.config_global.save()
		self.page.filterBar.reel_combo.saveSettings()

		tabWidget = self.page.note_widget.parent().parent()
		splitter  = self.page.note_widget.parent().parent().parent().parent().parent()

		qsettings.setValue('splitter_geo', splitter.saveGeometry())
		qsettings.setValue('splitter_state', splitter.saveState())
		qsettings.setValue('tabWidget_geo', tabWidget.saveGeometry())
		#qsettings.setValue('tabWidget_state', tabWidget.saveState())
		qsettings.setValue('window_geo', self.saveGeometry())
		qsettings.setValue('window_state', self.saveState())
		qsettings.setValue('splitterSizes', splitter.sizes())
		#super(CutListWindow, self).closeEvent(event)
		sys.exit(0)

	#@qshot.catch_errors
	def restoreSettings(self):
		#self.config_global.restore()
		splitter = self.page.note_widget.parent().parent().parent().parent().parent()
		tabWidget = self.page.note_widget.parent().parent()
		qsettings = QtCore.QSettings(*self._app_id)
		if qsettings.value('window_geo'):
			splitter.restoreGeometry(qsettings.value('splitter_geo'))
			splitter.restoreState(qsettings.value('splitter_state'))
			tabWidget.restoreGeometry(qsettings.value('tabWidget_geo'))
			#tabWidget.restoreState(qsettings.value('tabWidget_state'))
			self.restoreGeometry(qsettings.value('window_geo'))
			self.restoreState(qsettings.value('window_state'), 1)
			#splitter.setSizes(qsettings.value('splitterSizes'))
			self.FUCKING_SPLITTER_SIZE = qsettings.value('splitterSizes')

	def _setupHotkeys(self):
		# we just use functions instead of lambdas a few places so we can set breakpoint
		def seqPromp(*x):
			page = self.current_page()
			page.set_focus_searchfield()

		def open_dir(*x):
			page = self.current_page()
			page.cmd_open_dir()

		def hotkey_pressed(key):
			# pass on to current page
			if hasattr(self.current_page(), '_on_hotkey_pressed'):
				self.current_page()._on_hotkey_pressed(key)

		def clear_grid_selection():
			self.current_page().GRID.CONTROLLER.clearSelection(True)


		self._hotkeyActions = [
		    ('Ctrl+Space', lambda: self.cmd_play(False),     'Play all in Rv'),
		    ('Space',      lambda: self.cmd_play(True), 'Play selected in Rv'),
		    ('Ctrl+F',     seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    ('Ctrl+O',     open_dir, 'Open folder'),
		    #('F5',         self.reload_page, 'Reload'),
		    #('Ctrl-R',     self.reload_page, 'Reload'),
		    ('Esc',        lambda: hotkey_pressed('esc'),    'Hide Qtray, disable custom filter or deselect all rows'),
		    ('Ctrl+S',     lambda: hotkey_pressed('Ctrl+S'), 'Save Note'),
		    ('Ctrl+N',     lambda: hotkey_pressed('Ctrl+N'), 'Create Note'),
		    ('Ctrl+R',     lambda: hotkey_pressed('Ctrl+R'), 'Reply to Note')
		]
		for hotkey, callback, x in self._hotkeyActions:
			if hotkey=='-' or callback is None:
				continue
			action = QtGui.QAction(self)
			action.setShortcut(hotkey)
			action.triggered.connect(callback)
			self.addAction(action)

		def set_thumbnail_size(sz):
			self.__debug('set_thumbnail_size %i'%sz)
			self.current_page()._set_thumbnail_size(sz)

	def cmd_play(self, slectedOnly):
		self.page.cmd_play(slectedOnly)

	def current_page(self):
		return self.page


def standaloneCutlist(SPLASH):
	tm_build = time.time()
	#
	tm_build = time.time()
	gui = CutListWindow()
	#gui.show()
	QtGui.QApplication.processEvents()
	tm_build = round(time.time()-TM_TOTAL, 3)

	tm_load = time.time()
	gui.page.load()
	gui.show()
	SPLASH.hide()

	print '-'*80
	print 'Imports    ', TM_IMPORT
	print 'Built in   ', tm_build
	print 'Load in    ', round(time.time()-tm_load, 3)
	print 'Total      ', round(time.time()-TM_TOTAL, 3)
	return gui

if __name__=='__main__':
	#app = QtGui.QApplication([])
	#app.processEvents()
	gui = standaloneCutlist(SPLASH)
	sys.exit(APP.exec_())
	sys.exit(APP.exec_())