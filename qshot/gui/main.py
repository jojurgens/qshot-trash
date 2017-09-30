
# -*- coding: utf-8-*-
"""
In that Empire, the Art of Cartography attained such Perfection that the map
of a single Province occupied the entirety of a City, and the map of the
Empire, the entirety of a Province. In time, those Unconscionable Maps no
longer satisfied, and the Cartographers Guilds struck a Map of the Empire
whose size was that of the Empire, and which coincided point for point with
it. The following Generations, who were not so fond of the Study of
Cartography as their Forebears had been, saw that that vast Map was Useless,
and not without some Pitilessness was it, that they delivered it up to the
Inclemencies of Sun and Winters. In the Deserts of the West, still today,
there are Tattered Ruins of that Map, inhabited by Animals and Beggars; in
all the Land there is no other Relic of the Disciplines of Geography.
"""
__all__ = ['main','QshotWindow']
"""
'%Y-%m-%d'
'%Y-%m-%d %H.%M.%S'
'%a, %B %d' - 'Fri, April 21'
"""

import os, sys, time
import warnings
TOTAL_TIME = time.time()
print('%s\n%s\n' % (sys.executable, __file__))

# ------------------------------------------------------------------------------
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
	from _qshot_bootstrap import _show_splashscreen
	_qapp, _splashscreen = _show_splashscreen()
# ------------------------------------------------------------------------------

import qshot
qshot.QGRID_ENTITY = False
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt, __version__

import qshot.startup
import qshot.application

_tm = time.time()
import qshot
import qshot.startup

from _qshot_bootstrap import SPLASHSCREEN
SPLASHSCREEN.showMessage('Loading Scripts', True)

import qshot.config as CONFIG
import qshot.configg.gui as config_gui
import qshot.gui.header as header
import qshot.qt.window as qtwindow
import qshot.icons2 as qicons
import qshot.gui.main_pages
import qshot.gui.misc as misc
import qshot.gui.main_config as main_config
import qshot.gui.header as header
import qshot.ui.icons.qrc
from qshot.lib.dicts import DictMixin

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
_loggers.timing('Startup', 'Main Imports', _tm)

# ==============================================================================

class QshotWindow(qtwindow.MainWindow):
	_windowTitle = 'Qshot %s' % qshot.__detailed_version__.replace('_', ' ')
	_log = _loggers.register_logger(_LOGNAME+'.QshotWindow')

	signal_somethingHappened = QtCore.Signal(str, dict)
	"""Emitted by several different methods, like setPage, setProject,
	selectionChanged. This is mainly useful to tell the host app that the gui
	sstate has changed - when Qshot is launched inside Maya, Nuke, Rv etc

	**viewDoubleClicked(view, index)"""

	bump_to_parent = QtCore.Signal(str, object)

	def __init__(self, parent=None, junior=False):
		self._log.info('START')
		self.DICT = self.__dict__

		super(QshotWindow, self).__init__(parent)

		# Group windows separately in Windows Taskbar, instead of under one Python icon
		qshot.qt.set_windows_app_id('Qshot3')

		self._hotkeyActions = None
		self._unMaximisedSize = None
		self.BUILDING_WINDOW = True
		self._imageViewers = {'gallery':None, 'note':None, 'explorer': None}
		self.pasteBuffer = {}

		self.project = None
		self.projectname = ''
		self._junior = junior

		# Used by self._hideThings(); keeps track of whether gui elements
		# have been temporarily hidden
		self.parts_of_gui_hidden = False

		# DEPRECATED
		# Stores child windows that have been opened.
		# Todo 2015-05-13: How to store page and project specific things
		# Todo 2016-06-01: Yeah I'm gonna deprecate this
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH = []
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT = {'task_history':[],
		                                                      'TaskStatus': [],
		                                                      'QTake': [],
		                                                      'sm_schedule_board':[],
		                                                      'exportMovieWindow': []}

		# Popup info-widget. This is stored all over the place app wide -
		# should just be in App
		self.popup = None


	def bootstrap(self, APPX, clear_settings=False):
		#self._app_id_refactor = APPX.__id__ # damnit
		import qshot.gui.main_config as main_config
		self.config_global = main_config.GuiConfig(self, APPX,
		                                           clear_settings=clear_settings)

		self.config_global.mainwindow_instance = self
		self.config_global.junior = self._junior
		del(self._junior)

		self.appx = APPX
		APPX.window = self
		APPX.register_widget('PublishedWindow', self)
		import qshot.application
		isinstance(self.appx, qshot.application.QshotApp)

	def _build(self):
		tm = time.time()


		self.pageLoader = PageLoader(self)

		# INIT SUPER
		#qtwindow.MainWindow.__init__(self, parent, **kwargs)


		# make sure database connection works. If not, an error message will be
		# shown, and the mainWindow won't be built
		if qshot.QT_VERSION != 'PyQt5':
			check_db = misc.test_database_connection(self)
			if not check_db:
				SPLASHSCREEN.hide()
				self.DATABASE_ERROR = True
				return

		# BUILD GUI
		SPLASHSCREEN.showMessage('Building GUI', True)
		self._log.debug('Execute ui file')

		# execute the Qt Designer UI file
		self.gui = header.Header(self, self.appx)
		self.gui.signal_command.connect(self._command_delegator)
		self.gui.appCommand.connect(lambda *x: self.appx.app_command(*x))

		self.statusbar_contents = header.StatusBarContents(self, self.statusBar())

		self.pages = qshot.gui.main_pages.PageManager(self.gui.centralwidget, self.appx)
		self.gui.verticalLayout.addWidget(self.pages)
		self.gui.restartWarningWidget.hide()

		self.restoreWindowSettings()

		# SET UP SIGNALS AND STUFF
		self._setupSignals()
		self._setup_page_signals()
		#self._setup_database_error_callbacks()
		self._setupHotkeys()

		# select what to show initially

		self.setProject(setPage=False)
		self.pageLoader._setInitialPage()
		SPLASHSCREEN.showMessage('QshotWindow: %s seconds' % round(time.time()-tm, 4))

		# Qt options:
		# Show tooltips when hovering, even if window doesn't have focus
		self.setAttribute(Qt.WA_AlwaysShowToolTips)

		# Don't animate combo dropdown
		QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, True)

		self.setWindowTitle(self._windowTitle)
		self.setWindowIcon(qicons.film.clapper_red.QIcon)
		SPLASHSCREEN.showMessage('QshotWindow: %s seconds' % round(time.time()-tm, 4))


	def _setup_page_signals(self):
		self._log.debug('')
		#self.pages.signal_data_loaded.connect(lambda *x:self.signal_data_loaded.emit(*x))

		if CONFIG.EMIT_INDEXES:
			self.pages.signal_view_selection_changed_INDEXES.connect(
			    lambda *x: self.on_view_selection_changed_INDEXES(*x))
			self.pages.signal_after_view_selection_changed_INDEXES.connect(
			    lambda *x: self.on_after_selection_changed_INDEXES(*x))

		if CONFIG.EMIT_DATA:
			self.pages.signal_view_selection_changed_DATA.connect(
			    lambda *x: self.on_view_selection_changed_DATA(*x))
			self.pages.signal_after_view_selection_changed_DATA.connect(
			    lambda *x: self.on_after_selection_changed_DATA(*x))

		if CONFIG.EMIT_VIEW:
			self.pages.signal_view_selection_changed_VIEW.connect(
			    lambda *x: self.on_view_selection_changed_VIEW(*x))
			self.pages.signal_after_view_selection_changed_VIEW.connect(
			    lambda *x: self.on_after_selection_changed_VIEW(*x))

		self.pages.signal_data_loaded.connect(
		    lambda *x: self._afterLoad)

		self.pages.signal_somethingHappened.connect(
		    lambda *x:self.signal_somethingHappened.emit(*x))
		def somethingHappened(what, args):
			print 'somethingHappened', args
		self.signal_somethingHappened.connect(somethingHappened)

		self.pages.signal_go_to_project.connect(
		    lambda *x: self.setProject(*x))
		self.pages.signal_command.connect(
		    lambda *x: self._command_delegator(*x))

		# todo: get rid of signal_set_window_title
		self.pages.signal_set_window_title.connect(
		    lambda *x: self.statusbar_contents.set_info)

		self.gui.previousButton.clicked.connect(lambda *x: self.pageLoader.go(-1))
		self.gui.nextButton.clicked.connect(lambda *x: self.pageLoader.go(1))
		#self.gui.url.hide()

	# ==========================================================================

	def __build(self): pass

	# Calling _afterShow() will initiate loading of pages. This may fail, but
	# we still want to actually show the window, so raise afterwards
	@qshot.catch_errors
	def show(self):
		self._log.debug('')
		if hasattr(self, 'DATABASE_ERROR'):
			return
		self._beforeShow()
		self._shown =  False
		self.showNormal()
		self._shown = True # 2.6.5x
		self._afterShow()


	def _beforeShow(self):
		self._log.debug('')
		self.centralWidget().setStyleSheet(CONFIG.look['stylesheets']['tooltip'])

		if hasattr(self.config_global, 'OVERRIDE_offset_window'):
			from random import randint
			self.move(self.pos().x() + randint(1, 200),
			          self.pos().y() + randint(1, 100))
			self._log.debug('OVERRIDE_offset_window hack')
			#delattr(self.config_global, 'OVERRIDE_offset_window')


	def _afterShow(self):
		# Log startup timing
		self.appx.gui._timing['startup'] = time.time()-TOTAL_TIME
		#self.appx.gui._timing['startup_text'] = \
		#    'Started Qshot in %s seconds' % round(self.appx.gui._timing['startup'],1)
		#self._log.info(self.appx.gui._timing['startup_text'])
		#print self.appx.gui._timing['startup_text'],'\n', ('-'*80)

		# Set as window title as well, to easily see if we're doing our job
		windowTitle = ('Qshot {version} (startup: {startup:.1f} - scheme: {scheme:.2f}'
		               .format(version = qshot.__version_string__,
		                       startup = self.appx.gui._timing['startup'],
		                       scheme = self.appx.gui._timing['scheme']['total_nostyle']))
		if self.appx.gui._timing['scheme']['apply_style']:
			windowTitle += '/style: {0:.2f})'.format(self.appx.gui._timing['scheme']['apply_style'])
		else:
			windowTitle += ')'
		print('STARTED SHOT: ' + windowTitle)
		self.setWindowTitle(windowTitle)

		if hasattr(self, 'BUILDING_WINDOW'):
			del(self.BUILDING_WINDOW)
		SPLASHSCREEN.hide()

		## Repaint the window in order to show it before load starts -
		## using QtGui.QApplication may cause crashing
		self.repaint()
		self.gui._afterShow()

		# 2.6.5: def on_window_shown():
		page = self.page()
		if hasattr(page, '_initialLoad'):
			# Page._initialLoad() is always called after a page has been build.
			# However, if the MainWindow is still being built, we delay loading
			# data, so we have to call initial_load() again from here
			page._initialLoad()
			self.setCursor(Qt.ArrowCursor)
			page._internal['initialLoadDone'] = True
		# 2.6.5: self.signal_window_shown.connect(on_window_shown)

		import qshot.gui.header as header # avoid circular
		header._setupRestartWarning(self)


	def restart(self):
		self._log.debug('')
		self.appx.restart(self)

	# ==========================================================================

	def __signals(self): pass

	def _setupSignals(self):
		if not hasattr(self, 'gui'):
			# If no gui yet, _setupSignals has been called by outdated
			# qtwindow.MainWindow, which is being deprecated
			return
		self._log.debug('QshotWindow > super')
		super(QshotWindow, self).initSlots()
		self._log.debug('super > QshotWindow')

		self.gui.projectMenu.project_menu_changed.connect(self.setProject)

		self.gui.logoButton.clicked[bool].connect(self.pageLoader.toggleProject)
		self.gui.logoButton.setStyleSheet('background-color: transparent')


	def _hideThings(self):
		# Bug: self.parts_of_gui_hidden is an app wide setting; should be page specific
		page_layout = self.page().GUI.page_layout
		showhide = not self.parts_of_gui_hidden

		for name in ('centerSplitter_bottomWidget', 'mainSplitter_rightWidget'):
			widget = page_layout[name]
			if widget:
				if self.parts_of_gui_hidden:
					widget.show()
				else:
					widget.hide()
		self.parts_of_gui_hidden = not self.parts_of_gui_hidden

	#@qshot.catch_errors
	def setFontSize(self, x='', processEvents=True):
		self._log.debug('')
		cnf = self.config_global

		font = QtGui.QApplication.instance().font();
		size = font.pixelSize()
		if not x:
			if getattr(cnf, 'fontSize', None):
				size = int(cnf.fontSize)
				if size==-1:
					cnf.fontSize=None
					return
			else:
				return
		else:
			if size == -1:
				size = 11
			if x=='+':
				size += 1
			elif x=='-':
				size -= 1
			else:
				size = int(x)
		font.setPixelSize(size)
		QtGui.qApp.setFont(font)
		print 'setFontSize(%i)' % size
		if x=='-1':
			cnf.fontSize = None
		else:
			cnf.fontSize = str(size)

##		styleSheet = self.pages.styleSheet()
##		if styleSheet:
##			styleSheet = styleSheet.replace('font-size:%ipx' % cnf.fontSize, '')
##			self.pages.setStyleSheet(styleSheet)

		if processEvents:
			self.repaint()

##	def setFontSize(self, x=''):
##		cnf = self.config_global
##		DEFAULT_SIZE = 11
##		if (x == '-' and  cnf.fontSize==DEFAULT_SIZE+1)\
##		   or (x == '+' and cnf.fontSize==DEFAULT_SIZE-1):
##			x = 'restore'
##
##		if x in (-1, '', 'restore'):
##			styleSheet = self.pages.styleSheet()
##			if styleSheet:
##				styleSheet = styleSheet.replace('font-size:%ipx' % cnf.fontSize, '')
##				self.pages.setStyleSheet(styleSheet)
##			cnf.fontSize = None
##		else:
##			if x and not cnf.fontSize:
##				cnf.fontSize = DEFAULT_SIZE
##			if x=='+':
##				cnf.fontSize += 1
##			elif x=='-':
##				cnf.fontSize -= 1
##
##			if cnf.fontSize:
##				self.pages.setStyleSheet('font-size:%ipx' % cnf.fontSize)


	def _setupHotkeys(self):
		# we just use functions instead of lambdas a few places so we can set breakpoint
		def seqPromp(*x):
			page = self.page()
			if hasattr(page, 'set_focus_searchfield'):
				page.set_focus_searchfield()

		def open_dir(*x):
			page = self.page()
			if hasattr(page, 'cmd_open_dir'):
				page.cmd_open_dir()

		def hotkey_pressed(key):
			# pass on to current page
			page = self.page()
			if hasattr(page, '_on_hotkey_pressed'):
				page._on_hotkey_pressed(key)

		def escPressed(*x):
			if self.gui.launcher and self.gui.launcher.isVisible():
				self.gui.launcher.hide()
			for k in ('gallery','note'):
				imgViewer = self._imageViewers[k]
				if imgViewer and imgViewer.isVisible():
					imgViewer._restoreMainWindow()
			else:
				hotkey_pressed('esc')

		def clear_grid_selection():
			page = self.current_page()
			if hasattr(page, 'GRID'):
				page.GRID.CONTROLLER.clearSelection(True)


		self._hotkeyActions = [
		    ('Ctrl+Space', lambda: self.cmd_play(),     'Play all in Rv'),
		    ('Space',      lambda: self.cmd_play(True), 'Play selected in Rv'),

		    ('`',      lambda: self._hideThings(),   'Toggle showing bottom and right panels'),
		    ('|',      lambda: self._hideThings(),   'Toggle showing bottom and right panels'), # same as ` on Norwegian keyboards

		    ('Ctrl+Left',  lambda: hotkey_pressed('Ctrl+Left'),  'Previous Something'),
		    ('Ctrl+Right', lambda: hotkey_pressed('Ctrl+Right'), 'Next Something'),

		    ('Alt+Left',  lambda: self.pageLoader.go(-1), 'Go to previous page'),
		    ('Alt+Right', lambda: self.pageLoader.go(1), 'Go to previous page'),

		    ('-','-','-'),
		    #('F',          seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    ('Ctrl+F',     seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    #('Q',          seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    #('O',          open_dir, 'Open folder'),
		    ('Ctrl+O',     open_dir, 'Open folder'),
		    ('-','-','-'),


		    ('Alt+C',         lambda: self.appx.copy_link(),   'Copy Link'),
		    ('Alt+V',         lambda: self.appx.paste_link(),  'Paste Link'),
		    ('Control+Alt+A', lambda: self.setPage('Asset'    , self.project), 'Go to Asset page'),
		    ('Control+Alt+Q', lambda: self.setPage('Sequence' , self.project), 'Go to Sequence page'),
		    ('Control+Alt+S', lambda: self.setPage('Shot'     , self.project), 'Go to Shot page'),
		    ('Control+Alt+T', lambda: self.setPage('Task'     , self.project), 'Go to Task page'),
		    ('Control+Alt+N', lambda: self.setPage('Note'     , self.project), 'Go to Note page'),
		    ('Control+Alt+V', lambda: self.pages.set_page(self.project, 'Version'),  'Go to Version page'),
		    ('Control+Alt+K', lambda: self.setPage('Take'     , self.project), 'Go to Take page'),
		    ('Control+Alt+G', lambda: self.setPage(qshot.ASSETFILE, self.project), 'Go to Gallery page'),
		    ('-','-','-'),

		    #('F1',         self.show_help, 'Show Help'),
		    ('F5',         self.reloadPage, 'Reload'),
		    ('Ctrl-R',     self.reloadPage, 'Reload'),
		    ('-','-','-'),

		    ('Esc', escPressed, 'Hide Qtray, disable custom filter or deselect all rows'),
		    ('Ctrl+Alt+Backspace',  lambda: self._log.debug('CLEAR_LOGVIEW!'), 'Debug stuff'),

		    ('Alt+Backspace', lambda: hotkey_pressed('Backspace'), 'xxx'),
		    ('Ctrl+Backspace', lambda: hotkey_pressed('Ctrl+Backspace'), 'xxxx'),

		    ('Ctrl+S',     lambda: hotkey_pressed('Ctrl+S'), 'Save Note'),
		    ('Ctrl+N',     lambda: hotkey_pressed('Ctrl+N'), 'Create Note'),
		    ('Ctrl+K',     lambda: hotkey_pressed('Ctrl+K'), 'Close Note'),
		    ('Ctrl+R',     lambda: hotkey_pressed('Ctrl+R'), 'Reply to Note'),
		    ('Ctrl+G',     lambda: hotkey_pressed('Ctrl+G'), 'Context dependent'),
		    #('Ctrl+E',     lambda: hotkey_pressed('Ctrl+E'), 'Context dependent'),
		    #('Ctrl+D',     lambda: hotkey_pressed('Ctrl+D'), ''),

		    ('Ctrl+E',     lambda: hotkey_pressed('Ctrl+E'), 'Export Quicktime'),
		    ('Ctrl+Alt+E', lambda: hotkey_pressed('Ctrl+Alt+E'), ''),

		    ('Ctrl++',     lambda: self.setFontSize('+'), 'Increase Font Size'),
		    ('Ctrl+-',     lambda: self.setFontSize('-'), 'Decrease Font Size'),

##		    ('Ctrl+C', lambda: self.appx.execute_command('copy_link'), 'Copy Link'),
##		    ('Ctrl+V', lambda: self.appx.execute_command('paste_link'), 'Paste Link')
		]
		if qshot.BETA_26['copy_paste']:
			self._hotkeyActions.extend([
			    ('Control+C', lambda: hotkey_pressed('Ctrl+C'), 'Copy Link'),
			    ('Control+V', lambda: hotkey_pressed('Ctrl+V'), 'Paste Link')])

		if CONFIG.devoptions.TAB_NAVIGATION:
			# Control-tab navigation between pages. Don't do it while gui is
			# disabled (meaning another page is already loading).
			def cyclePages(direction):
				if self.gui._active:
					self.pages.cyclePages(direction)
			self._hotkeyActions.extend([
			    ('Ctrl+Tab',       lambda: cyclePages(1),'Cycle pages'),
			    ('Ctrl+Shift+Tab', lambda: cyclePages(-1),'Cycle pages')])

		# hotkey actions
		for hotkey, callback, x in self._hotkeyActions:
			if hotkey != '-' and callback is not None:
				action = QtGui.QAction(self)
				action.setShortcut(hotkey)
				action.triggered.connect(callback)
				self.addAction(action)

	def _afterLoad(self, data):
		self._log.debug('')
		self.signal_data_loaded.emit(data)
		self.statusbar_contents.set_info('', self.page())

	# ==========================================================================

	def __pages(self): pass

	def setProject(self, project=None, setPage=True):
		self.pageLoader.x_setProject(project, setPage)

	def setPage(self, pageType, project=None, setProject=True,
	            after_switch_args=None, add_to_history=True, clear=False,
	            select_initial_entity=None, caller='MainWindow'):
		kwargs = locals().copy(); del(kwargs['self'])
		return self.pageLoader.x_setPage(**kwargs)

	def currentPage(self):
		warnings.warn('Deprecated method: QshotWindow.currentPage()')
		return self.pageLoader.x_page()

	def page(self):
		#print 'DEPRECATED METHOD: page()'
		return self.pageLoader.x_page()

	def reloadPage(self):
		self.pageLoader.x_reloadPage()


	def setDirtyPage(self, page_type, projectname):
		"""This is only used right now to update the sequence page when the user
		selects a sequence thumbnail in the shot page - and when adding stiff to
		the project gallery. Quick hack that ought to be implemented in a much
		better way"""
		self._log.debug('')
		self.pageLoader.x_setDirtyPage(page_type, projectname)

	def pasteLink(self, url=''):
		self.pageLoader.pasteLink(url)

	# ==========================================================================

	def __save_restore_setting(self): pass

	def showEvent(self, event):
		self._log.debug('')
		super(QshotWindow, self).showEvent(event)
		if not self._shown:
			# silly hack shit
			width, height = self.width(), self.height()
			self.resize(width, height-1)
			qshot.startup._update_session_info('result', 'started')
			qshot.startup.check_drive_mapping(self)


	def closeEvent(self, event):
		self._log.debug('')
		for k in ('gallery','note'):
			imgViewer = self._imageViewers[k]
			if imgViewer and imgViewer.isVisible():
				imgViewer._restoreMainWindow()
				event.ignore()
				return

		if self.isMaximized():
			self.showNormal()
			self.hide()

		self.settingsWrite()
		if 'python' not in qshot.EXECUTABLE:
			event.ignore()
			self.hide()
		else:
			self.appx.shutdown()
			event.accept()
			qshot.startup._update_session_info('result', 'closed')
			# SYS_EXIT 3.0
			if not self.appx\
			   and 'profile' not in sys.argv \
			   and 'coverage' not in sys.argv\
			   and 'python' in qshot.EXECUTABLE:
				sys.exit(0)


	@qshot.catch_errors
	def settingsWrite(self):
		'''Overrides ``qshot.qt.window.MainWindow.settingsWrite()``.
		QSettings are handled by ``GuiConfig``'''
		self._log.debug('')
		self.config_global.save()

	@qshot.catch_errors
	def restore_settings(self):
		self._log.debug('')
		self.config_global.restore()
		QtGui.QMessageBox.information(self.gui.centralwidget,
		                              'Restored defaults',
		                              'Restart Qshot to see changes',
		                              QtGui.QMessageBox.Ok)

	@qshot.catch_errors
	def restoreWindowSettings(self):
		self._log.debug('')
		cnf = self.config_global.get('main_window')
		if not cnf:
			return
		if cnf.get('geometry'):
			self.restoreGeometry(cnf['geometry'])
		if cnf.get('state'):
			self.restoreState(cnf['state'], 1)
		else:
			self.resize(1300, 1000)
		self.setFontSize(processEvents=False)

	# ==========================================================================

	def __show_messages_popups(self): pass

	def show_message2(self, what, title, message):
		self._log.debug(message)
		messageBox = QtGui.QMessageBox.information
		if what=='warning':
			messageBox = QtGui.QMessageBox.warning
		if what in ('error', 'critical'):
			messageBox = QtGui.QMessageBox.critical

		messageBox(self.gui.centralwidget, title,  message,
		           QtGui.QMessageBox.Ok)


	def show_message(self, title, message):
		self._log.debug(message)
		QtGui.QMessageBox.information(self.gui.centralwidget, title,  message,
		                              QtGui.QMessageBox.Ok)


	def show_error(self, title, message):
		self._log.debug(message)
		warnings.warn('deprecated QshotWindow.show_error')
		QtGui.QMessageBox.critical(self.gui.centralwidget, title,  message,
		                           QtGui.QMessageBox.Ok)


	def show_question(self, title, message):
		self._log.debug(message)
		reply = QtGui.QMessageBox.question(self.gui.centralwidget,
		                        title, message,
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.No)
		return reply==QtGui.QMessageBox.Yes


	def show_help(self, *x):
		self._log.debug('')
		html = '<b>HotKeys:</b><br><table>'
		for hotkey, x, text in self._hotkeyActions:
			if hotkey=='-':
				html += '</table><hr color=grey><table>'
			else:
				html += '<tr><td width=100>%s</td><td>%s</td></tr>' % (hotkey, text)
		html += '</table>'
		self.textWindow('Help', html, font='')

	# ==========================================================================

	def __view_selection_changed_signals(self): pass

	def on_view_selection_changed_VIEW(self, page, view, selected):
		self._log.debug('')
		self.statusbar_contents.set_info('', page) #

	def on_after_selection_changed_VIEW(self, page, view, selected):
		self

	def ON_SELECTION_CHANGED_SIGNAL(self, data):
		data

	def on_view_selection_changed_DATA(self, page, view, selectedRows):
		"""Called when Controller.signal_selectionChanged_DATA is emitted.
		Calls ``self.statusbar_contents()`` to set the statusbar text.

		The same signal is picked up by EntityPage._on_grid_selection_changed_DATA"""
		self._log.debug('')
		if time.time()-view.TITFUCK > 0.2:
			print 'RECEIVED SELECTION SIGNAL', time.time()-view.TITFUCK
		self.statusbar_contents.set_info('', page,
		                    selectedRows=[x['sourcedata'] for x in selectedRows])

##		url = self.appx.copy_link(setClipboard=False)
##		if len(url)>160:
##			self.gui.url.setText(url[:150]+'...')
##		else:
##			self.gui.url.setText(url)

	def on_after_selection_changed_DATA(self, page, view, selected):
		self.ANAL_DATA = page, view, selected

	def on_view_selection_changed_INDEXES(self, page, view, selected):
		self._log.debug('')
		self.statusbar_contents.set_info('', page) #
		self.ANAL_INDEXES = page, view, selected

	def on_after_selection_changed_INDEXES(self, page, view, selected):
		self

	# ==========================================================================

	def __commands(self): pass


	def cmd_play(self, slected_only=False, **kwargs):
		self._log.debug('')
		page = self.page()
		if CONFIG.use_view_under_mouse:
			viewUnderMouse = page.CONTROLLER.viewUnderMouse()
			viewUnderMouse.signal_command.emit('play', {'slectedOnly':slected_only})
		else:
			if hasattr(page, 'cmd_play'):
				page.cmd_play(slected_only, **kwargs)
			else:
				print('%s pages do not support playback' % page.page_type)


	def _command_delegator(self, what, args):
		self._log.debug(what)
		if what == 'show_qtake':
			import qshot.entities.take.page.take_actions as take_actions
			gui = take_actions.show_qtake_ONE_AND_ONLY(self, **args)
			import weakref
			self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT['QTake'].append(weakref.proxy(gui))

		elif what in ('after_take_edited',
		              'after_shoot_finished','after_shoot_approved'):
			import qshot.entities.shot.page.shot_actions as shot_actions
			shot_actions.after_shoot_finished(self)

		elif what  in ('jump_to', 'jump_to2'):
			if self.page().page_type == 'Shot':
				page = self.page()
			else:
				page = self.setPage('Shotw', self.project,
				                    setProject = True,
				                    clear = True,
				                    after_switch_args = {'cancel_initial_load': True})

			if what=='jump_to':
				seqs = [q for q in args['sequences']]
				page.sidebar.gui.clearGuiFilters()
				page.sidebar.accordions['seqlist'].setShowClearButton(True, repaint=True)

				page.sidebar.boxes['seqlist'].content.selectEntListShit(seqs)
				page.megaLoadFromPage(caller='jump_to', load_secret='QshotWindow.jump_to')
				if args.get('shot_ids'):
					page.CONTROLLER.viewManager.selectRowsById(args['shot_ids'],
						                                       emit_selection_changed = True,
						                                       highlight = 1000,
						                                       highlightColor = (56,132,54))
					modelIndexes = page.CONTROLLER.VIEW.getSelectedIndexes()
			else:
				ids = 'id:%s' % ','.join(map(str, args['shot_ids']))
				page.setCustomSearch(ids)

			QtGui.QApplication.processEvents() # ok

		elif what == 'TaskStatuSelectionChanged': # @2qr21
			entity_type, projectname, steps_statuses = args
			page = self.page()
			if page.page_type == entity_type and page.projectname==projectname\
			   and entity_type=='Shot':
				page.sidebar._change_task_status2(steps_statuses)
			elif page.page_type=='Task':
				sb = page.sidebar
				sb.clear_filters(blockSignals=True)

				statuses = []
				for statuslist in steps_statuses.values():
					statuses.extend(statuslist)
				statuses = list(set(statuses))

				conditions = [['projectname', 'is', [projectname]],
							  ['step', 'is', steps_statuses.keys()],
							  ['status', 'is', statuses],
							  ['link_type','is',entity_type]]
				page.load({'conditions': {'conditions': conditions,
							              'operator': 'and'},
						   'operator': 'and'})

		elif what=='page_selected':
			if self.__dict__.get('BUILDING_WINDOW'):
				# Don't run this when gui is still being built
				return
			# todo: How does this work w page being built
			page = self.page()
			projectname = ''
			if page not in ('Project','Task','Note','People'):
				projectname = self.project['name']
			if 'qshot-dev' in __file__:
				import qshot
				self.setWindowTitle('Qshot %s - %s %ss' \
			                    	% (qshot.__version_string__.replace('_', ' '),
			                      	   projectname, self.page().page_type))
			self.settingsWrite()

		elif what == 'pasteLink':
			self.pasteLink()

		elif what == 'setDirtyPage':
			self.pageLoader._setDirtyPage(**args)

		elif what == 'setFontSize':
			self.setFontSize(args)

		elif what in ('export_entity_gallery_webpage', 'export_entitylist_webpage'):
			page = self.page()
			entities = page.ENTITY_LIST2
			import qshot.commands
			qshot.commands.export_webpage(what, entities)

		elif what=='set_dirty':
			page = self.page()
			if page.pageType==args['page_type'] and page.projectname==args['projectname']:
				page.reloadGridFromPage()
			else:
				warnings.warn('set_dirty not implemented on hidden pages')

		elif what == 'export_excel':
			page = self.page()
			controller = self.parent().parent().CONTROLLER
			headers, data, x = controller.copyData(setClipboard=False)

			import qshot.commands
			def callback(x):
				print x
			qshot.commands.export_excel(what, headers, data, callback)

		else:
			self.appx.execute_command(what, args)

	def _debug_info(self):
		return self.page()._debug_info()


class PageLoader(object):
	_log  = _loggers.register_logger(_LOGNAME+'.PageLoader')
	def __init__(self, window):
		self._log.debug('')
		self.w = window
		self.history = []
		self.history_current = 0


	def x_setProject(self, project=None, setPage=True):
		self._log.info(unicode(project))
		w = self.w
		self._log.debug('')
##		w.statusbar_contents.set_info('', 'setProject')
		if not project:
			project = w.project or w.config_global['initial_project']
			self._log.debug('project:'+project['code'])

		if isinstance(project, basestring):
			project = w.config_global.projects.get(project)
		if  'config' not in project:
			print "\n\nBUG SHITBANG 2015-04-12 - project['comfig'] MISSING!!\n"
			project['config'] = {} # breakpoint
		w.projectname = project['code']
		w.project = project

		w.gui._update_projectbutton(project)
		w.gui._showTakesLink(project['code'] in config_gui.projects['has_takes'])

		if setPage:
			#self._log.debug('call self.x_page().setPage(%s, %s)' % (project['code'], curentPage.page_type))
			curentPage = self.x_page()

			if curentPage is None:
				self._log.debug('')
				print('ERROR: curentPage not set; can\'t set project')
				return
			elif curentPage.page_type in ('Project', 'Task', 'MyTasks',
			                                'Note', 'User', 'Help', 'Ticket'):
				self._log.debug('')
				self.x_setPage('Overview', project)
			elif curentPage.page_type in ('User', 'Render', 'Machines'):
				self._log.debug('')
				pass # single page (use setting)
			else:
				self._log.debug('')
				self.x_setPage(curentPage.page_type, project)

		if hasattr(w, 'url_field'):
			w.url_field.setText('p=%s'%project['id'])

		if w.projectname=='solan':
			w.gui.pageLink_Take.show()
			w.gui.pageLinkSep_Take.show()


	def x_setPage(self, pageType, project=None, setProject=True,
	            caller='PageLoader', addToHistory=True, **kwargs):
		self._log.info('%s, %s' % (pageType, unicode(project)))
		"""Now, THIS is the way to do it"""
		if caller=='PagesMenu':
			self.w.gui.setCheckedLink('Pages', True)
		else:
			self.w.gui.setCheckedLink(pageType, True)
		project = project or self.w.project
		if isinstance(project, basestring):
			project = CONFIG.default_projects[project]
		if setProject: # todo 2015-04-09: Check if this resets already set project
			self.x_setProject(project, setPage=False)

		try:
			currPage = self.x_page()
			currPage.sub_tabs._window.hide()
		except:
			pass
		page = self.w.pages.setPageXXX(project, pageType, caller=caller, **kwargs)

		if addToHistory:
			self._addToHistory(pageType, project)
		try:
			window = page.sub_tabs._window
			if window.showHideHack:
				page.sub_tabs._window.show()
		except:
			pass
		return page


	def _addToHistory(self, pageType, project):
		# this may have some issues with double entries, but i dont remember how it works
		#if pages.history_current != -1:
##		self.history = self.history[:self.history_current+1]
##		sys.excepthook = shitfuck
##		if not self.history or self.history[-1] != (pageType, project):
##			self.history.append((pageType, project))
##
		if self.history_current != -1:
			self.history = self.history[:self.history_current+1]
			self.history_current = -1
		if not self.history or self.history[-1] != (pageType, project):
			self.history.append((pageType, project))

		tip = []
		for i,h in enumerate(self.history):
			tip.append('%i: %s/%s' % (i,h[0],h[1]['code']))
		self.w.gui.nextButton.setStyleSheet('color:yellow')
		self.w.gui.previousButton.setStyleSheet('color:yellow')
		self.w.gui.nextButton.setToolTip('\n'.join(tip))
		self.w.gui.previousButton.setToolTip('\n'.join(tip))

	def go(self, where):
		self._log.debug('history_go')
		if (self.history_current, where) == (-1, 1):
			return

		page, project = self.history[self.history_current + where]
		print '%s/%s -- %s/%s' % (self.history_current + where, len(self.history), project, page)
		self.x_setPage(page, project, addToHistory=False)
		self.history_current = self.history_current + where


	def x_page(self):
		return self.w.pages.currentPage()

	def x_reloadPage(self):
		self._log.debug('')
		self.w.pages.currentPage().reloadGridFromPage()


	def x_setDirtyPage(self, page_type, projectname):
		"""This is only used right now to update the sequence page when the user
		sets a sequence thumbnail in the shot page - and when adding stuff to
		the project gallery. Quick hack that ought to be implemented in a much
		better way"""
		page = self.w.pages[page_type].get(projectname)
		if page:
			page.reloadGridFromPage('setDirtyPage', busyCursor=False)

	def _setInitialPage(self):
		page = self.w.config_global.get('initial_page')
		self._log.debug(page)
##		if w.gui._note_count[1]:
##			if page!='Help':
##				page = 'Note'
##			#self.w.show_infXXo_popup('You have %i unread notes'%w.gui._note_count[1], 10)
		if 'rv' in sys.executable:
			page = 'Shot'
		else:# or  # default initial page> move
			if 'maya' in sys.executable and not page:
				# maya silliness: default value isnt used
				page = 'Project'
			if page=='Task':
				page = 'MyTasks' # hahaha

		if page in ('emptyWidget', None, ''):
			page = 'Help'
		self._log.debug('set initial page: %s' % page)
		self.x_setPage(page)

	def pasteLink(self, url=''):
		url, valid = QtGui.QInputDialog.getText(self.w, 'Paste Url', 'Paste Url:',
		                                        QtGui.QLineEdit.Normal, '')
		if valid:
			print url


	def toggleProject(self, *x):
		self._log.debug('')
		default = CONFIG.default_projects['solan3']
		alternate = CONFIG.default_projects['elias']
		if self.w.projectname not in (default['code'],alternate['code']):
			self.x_setProject(default)
		elif self.w.projectname==alternate['code']:
			self.x_setProject(default)
		else:
			self.x_setProject(alternate)


	def __historyMenu__showMenu(self, pos):
		for ac in self.actions():
			self.removeAction(ac)
		from qshot.qt.qthelpers import makeAction
		history = self.parent().pages.history
		if len(history)<2:
			return
		history = history[:-1]
		history.reverse()
		for entry in history:
			if entry[1] in ('Help', 'Project', 'User', 'MyTasks', 'Note', 'Ticket'):
				projectname = ''
			else:
				projectname = entry[0]['name'] + ' - '
			makeAction(self, '%s%s' % (projectname, entry[1]))

		self.exec_(QtGui.QCursor.pos())

ROLLBAR = False
if __name__=='__main__':
	if len(sys.argv) > 1:
		if 'profile' in sys.argv[1] or 'snake' in sys.argv[1]:
			import cProfile
			cProfile.run("main()", filename=r"C:\qvisten_pipeline\qshot-dev\profile.prof")
			os.system(r"C:\Python27\Scripts\snakeviz.exe C:\qvisten_pipeline\qshot-dev\profile.prof")
		elif 'coverage' in sys.argv:
			from qshot import Path
			import coverage
			cov_dir = Path(__file__).parent / 'coverage/test_data'
			cov_dir.mkdir()
			cov_dir = str(cov_dir)
			cov = coverage.coverage()
			cov.start()

	import manage
	app, gui = manage.launch(None, _splashscreen)
	_qapp.exec_()

	if 'coverage' in sys.argv:
		print 'Writing coverage report'
		cov.stop()
		cov.html_report(directory=cov_dir)
		print cov_dir
		Path(cov_dir).startfile()