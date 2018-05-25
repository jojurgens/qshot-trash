# -*- coding: utf-8-*-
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
	import _qshot_bootstrap
	_qapp, _SPLASHSCREEN = _qshot_bootstrap.show_qshot_splashscreen()

	# Start logging as early as possible
	_LOGLEVEL = _qshot_bootstrap.setup_logging()
	import qshot.loggers2 as loggers2
	loggers2.QSHOT_LOGGER.critical('CLEAR_LOG')
else:
	import qshot.loggers2 as loggers2
	from _qshot_bootstrap import SPLASHSCREEN as _SPLASHSCREEN

# ------------------------------------------------------------------------------

import qshot
qshot.QGRID_ENTITY = False
import qshot.loggers2 as loggers2

_LOGNAME = loggers2.getLogName(__file__)
if __name__=='__main__':
	# Start logging as early as possible
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument("-logging", nargs='?', default='0')
	parser.add_argument("-vagina", nargs='?', default='0')
	_LOGLEVEL = int(parser.parse_args().logging)

	if _LOGLEVEL:
		loggers2.QSHOT_LOGGER.setLevel(_LOGLEVEL)
		loggers2.addSocketHandler()

		# Redirect printing to logger
		PRINTLOGGER = loggers2.getLogger('qshot.PRINT')
		sys._original_sys_stdout = sys.stdout
		sys.stdout = PRINTLOGGER
	loggers2.QSHOT_LOGGER.critical('CLEAR_LOG')

else:
	_LOGLEVEL = 0
_tm = time.time()
_SPLASHSCREEN.showMessage('Loading Scripts', True)

tm = time.time()
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt, __version__

import qshot.startup
import qshot.application
import qshot.config as CONFIG
import qshot.commands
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
if _LOGLEVEL:
	qshot.loggers2.QSHOT_LOGGER.info('Initial imports in {0:.2f} sec'.format(time.time()-tm))

# ==============================================================================

class QshotWindow(qtwindow.MainWindow):
	_windowTitle = 'Qshot %s' % qshot.__detailed_version__.replace('_', ' ')
	_log = loggers2.getLogger(_LOGNAME+'.QshotWindow')
	signal_somethingHappened = QtCore.Signal(str, dict)
	"""Emitted by several different methods, like setPage, setProject,
	selectionChanged. This is mainly useful to tell the host app that the gui
	sstate has changed - when Qshot is launched inside Maya, Nuke, Rv etc.
	Not really in use at this point.

	**viewDoubleClicked(view, index)"""

	bump_to_parent = QtCore.Signal(str, object)

	def __init__(self, parent=None, junior=False):
		self.DICT = self.__dict__

		super(QshotWindow, self).__init__(parent)

		# Group windows separately in Windows Taskbar, instead of under one Python icon
		qshot.qt.set_windows_app_id('Qshot3')

		self._hotkeyActions = None
		self._unMaximisedSize = None
		self.BUILDING_WINDOW = True
		self._imageViewers = {'gallery':None,
		                      'gallery_windows': None,
		                      'note': None,
		                      'explorer': None}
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
		self.config_global = main_config.GuiConfig(self, app=APPX,
		                                           clear_settings=clear_settings)
		APPX.global_config = self.config_global

		self.config_global.mainwindow_instance = self
		self.config_global.junior = self._junior
		del(self._junior)

		self.appx = APPX
		APPX.window = self
		APPX.register_widget('PublishedWindow', self)
		import qshot.application
		isinstance(self.appx, qshot.application.QshotApp)

	def _build(self):
		if qshot.LoggedInUser.name == 'Unknown User':
			import widgets.loginWidget as login
			dlg = login.LoginDialog(self)
			dlg.userSelected.connect(qshot.LoggedInUser.change_user)
			dlg.exec_()

		tm = time.time()
		self.pageLoader = PageLoader(self)

		# make sure database connection works. If not, an error message will be
		# shown, and the mainWindow won't be built
		if qshot.QT_VERSION != 'PyQt5':
			check_db = misc.test_database_connection(self)
			if not check_db:
				_SPLASHSCREEN.hide()
				self.DATABASE_ERROR = True
				return

		# BUILD GUI
		_SPLASHSCREEN.showMessage('Building GUI', True)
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

		# Set up signals and hotkeys
		self._setupSignals()
		self._setup_page_signals()
		self._setupHotkeys()

		# select what to show initially
		self.windowSetProject(setPage=False)
		self.pageLoader._setInitialPage()
		_SPLASHSCREEN.showMessage('QshotWindow: %s seconds' % round(time.time()-tm, 4))

		# Qt options:
		# Show tooltips when hovering, even if window doesn't have focus
		self.setAttribute(Qt.WA_AlwaysShowToolTips)

		# Don't animate combo dropdown - actually this isn't on, because it made
		# some custom combo widgets fail. Can't remember which ones...
		#QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, True)

		self.setWindowTitle(self._windowTitle)
		self.setWindowIcon(qicons.film.clapper_red.QIcon)
		_SPLASHSCREEN.showMessage('QshotWindow: %s seconds' % round(time.time()-tm, 4))


	def _setup_page_signals(self):
		self._log.debug('')
		#self.pages.signal_data_loaded.connect(lambda *x:self.signal_data_loaded.emit(*x))
		self.pages.signal_gridSelectionChanged.connect(self.gridSelectionChangedSlot)
		self.pages.signal_afterGridSelectionChanged.connect(self.afterGridSelectionChangedSlot)

		self.pages.signal_data_loaded.connect(
		    lambda *x: self._afterLoad)

		self.pages.signal_somethingHappened.connect(
		    lambda *x:self.signal_somethingHappened.emit(*x))
		def somethingHappened(what, args):
			print 'somethingHappened', args
		self.signal_somethingHappened.connect(somethingHappened)

		self.pages.signal_go_to_project.connect(
		    lambda *x: self.windowSetProject(*x))
		self.pages.signal_command.connect(
		    lambda *x: self._command_delegator(*x))

##		# todo: get rid of signal_set_window_title
##		self.pages.signal_set_window_title.connect(
##		    lambda *x: self.statusbar_contents.set_info)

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
		try:
			windowTitle = ('Qshot {version} (startup: {startup:.1f} - scheme: {scheme:.2f}'
				           .format(version = qshot.__version_string__,
				                   startup = self.appx.gui._timing['startup'],
				                   scheme = self.appx.gui._timing['scheme']['total_nostyle']))
			if self.appx.gui._timing['scheme']['apply_style']:
				windowTitle += '/style: {0:.2f})'.format(self.appx.gui._timing['scheme']['apply_style'])
			else:
				windowTitle += ')'
		except KeyError:
			windowTitle = 'Qshot %s' % qshot.__version_string__

		print('STARTED QSHOT: ' + windowTitle)
		self.setWindowTitle(windowTitle)

		if hasattr(self, 'BUILDING_WINDOW'):
			del(self.BUILDING_WINDOW)
		_SPLASHSCREEN.hide()

		## Repaint the window in order to show it before load starts -
		## using QtGui.QApplication may cause crashing
		self.repaint()
		self.gui._afterShow()

		page = self.page()
		if hasattr(page, '_initialLoad'):
			# Page._initialLoad() is always called after a page has been build.
			# However, if the MainWindow is still being built, we delay loading
			# data, so we have to call initial_load() again from here
			page._initialLoad()
			self.setCursor(Qt.ArrowCursor)
			page._internal['initialLoadDone'] = True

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
		super(QshotWindow, self).initSlots()
		self._log.debug('super > QshotWindow')

		self.gui.projectMenu.project_menu_changed.connect(self.windowSetProject)

		self.gui.logoButton.clicked[bool].connect(self.pageLoader.toggleProject)
		self.gui.logoButton.setStyleSheet('background-color: transparent')


	def _hideThings(self):
		# Bug: self.parts_of_gui_hidden is an app wide setting; should be page specific
		self._log.debug('')
		page_layout = self.page().GUI.page_layout
		showhide = not self.parts_of_gui_hidden

		for name in ('centerSplitter_bottomContent', 'mainSplitter_contentRight'):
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
		if not getattr(QtGui, 'qApp', None):
			return # pyside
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
		def focusFind(*x):
			self._log.debug('')
			page = self.page()
			if hasattr(page, 'set_focus_searchfield'):
				page.set_focus_searchfield()

		def open_dir(*x):
			self._log.debug('')
			page = self.page()
			if hasattr(page, 'cmd_open_dir'):
				page.cmd_open_dir()

		def hotkey_pressed(key):
			self._log.debug(key)
			# pass on to current page
			page = self.page()
			if hasattr(page, '_on_hotkey_pressed'):
				page._on_hotkey_pressed(key)

		def escPressed(*x):
			self._log.debug('')
			if self.gui.launcher and self.gui.launcher.isVisible():
				self.gui.launcher.hide()
			for k in ('gallery','note','explorer'):
				imgViewer = self._imageViewers[k]
				if imgViewer and imgViewer.isVisible():
					imgViewer._restoreMainWindow()
			else:
				hotkey_pressed('esc')

		def clear_grid_selection():
			self._log.debug('')
			page = self.current_page()
			if hasattr(page, 'pageGrid'):
				page.pageGrid.clearSelection(True)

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
		    ('Ctrl+F',     focusFind, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    ('Ctrl+O',     open_dir, 'Open folder'),
		    ('-','-','-'),
		    ('Alt+C',         lambda: self.appx.copy_link(),   'Copy Link'),
		    ('Alt+V',         lambda: self.appx.paste_link(),  'Paste Link'),
		    ('Control+Alt+A', lambda: self.windowSetPage('Asset'    , self.project), 'Go to Asset page'),
		    ('Control+Alt+Q', lambda: self.windowSetPage('Sequence' , self.project), 'Go to Sequence page'),
		    ('Control+Alt+S', lambda: self.windowSetPage('Shot'     , self.project), 'Go to Shot page'),
		    ('Control+Alt+T', lambda: self.windowSetPage('Task'     , self.project), 'Go to Task page'),
		    ('Control+Alt+N', lambda: self.windowSetPage('Note'     , self.project), 'Go to Note page'),
		    ('Control+Alt+V', lambda: self.windowSetPage('Version'  , self.project), 'Go to Version page'),
		    ('Control+Alt+K', lambda: self.windowSetPage('Take'     , self.project), 'Go to Take page'),
		    ('Control+Alt+G', lambda: self.windowSetPage(qshot.constants.GALLERY, self.project), 'Go to Gallery page'),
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
		    ('Ctrl+G',     lambda: hotkey_pressed('Ct rl+G'), 'Context dependent'),
		    #('Ctrl+E',     lambda: hotkey_pressed('Ctrl+E'), 'Context dependent'),
		    #('Ctrl+D',     lambda: hotkey_pressed('Ctrl+D'), ''),

		    ('Ctrl+E',     lambda: hotkey_pressed('Ctrl+E'), 'Export Quicktime'),
		    ('Ctrl+Alt+E', lambda: hotkey_pressed('Ctrl+Alt+E'), ''),

		    ('Ctrl++',     lambda: self.setFontSize('+'), 'Increase Font Size'),
		    ('Ctrl+-',     lambda: self.setFontSize('-'), 'Decrease Font Size'),

##		    ('Ctrl+C', lambda: self.appx.execute_command('copy_link'), 'Copy Link'),
##		    ('Ctrl+V', lambda: self.appx.execute_command('paste_link'), 'Paste Link')
		]
		if CONFIG.debug2.copy_paste_hotkeys:
			self._hotkeyActions.extend([
			    ('Control+C', lambda: hotkey_pressed('Ctrl+C'), 'Copy Link'),
			    ('Control+V', lambda: hotkey_pressed('Ctrl+V'), 'Paste Link')])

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

	def windowSetProject(self, project=None, setPage=True):
		self.pageLoader.x_setProject(project, setPage)

	def windowSetPage(self, pageType, project=None, setProject=True,
	                  after_switch_args=None, add_to_history=True, clear=False,
	                  select_initial_entity=None, caller='MainWindow', newStyleCustomPage2017=False):
		kwargs = locals().copy(); del(kwargs['self'])
		return self.pageLoader.x_setPage(**kwargs)

	def currentPage(self):
		qshot.RAISE_HELL('Deprecated method: QshotWindow.currentPage()')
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
	def settingsWrite(self, echo=False):
		'''Overrides ``qshot.qt.window.MainWindow.settingsWrite()``.
		QSettings are handled by ``GuiConfig``'''
		self._log.debug('')
		self.appx.save_preferences(echo=echo)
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

	def __grid_signals(self, data): pass

	def gridSelectionChangedSlot(self, gridSelectionData):
		##print 'MainWindow.gridSelectionChangedSlot'
		self.statusbar_contents.setStatusbarInfo(gridSelectionData['page'],
		                                         gridSelectionData['selectedRowsData'])

	def afterGridSelectionChangedSlot(self, gridSelectionData):
		self

	# ==========================================================================

	def __commands(self): pass


	def cmd_play(self, slected_only=False, **kwargs):
		self._log.debug('')
		page = self.page()
		if CONFIG.use_view_under_mouse:
			viewUnderMouse = page.pageGrid.viewUnderMouse()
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

		elif what  in ('jump_to', 'jump_to2'):
			if self.page().page_type == 'Shot':
				page = self.page()
			else:
				page = self.windowSetPage('Shotw', self.project,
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
					page.pageGrid.viewManager.selectRowsById(args['shot_ids'],
						                                       emit_selection_changed = True,
						                                       highlight = 1000,
						                                       highlightColor = (56,132,54))
					modelIndexes = page.pageGrid.VIEW.getSelectedIndexes()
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

			pageType = self.page().page_type
			version = qshot.__detailed_version__.replace('_', ' ')
			if pageType in qshot.gui.main_pages.PageManager.pages['standalone_pages']:
				title = 'Qshot %s - %ss' % (version, pageType)
			else:
				title = 'Qshot %s - %s %ss' % (version, projectname, pageType)
			self.setWindowTitle(title)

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
			qshot.commands.export_webpage(what, entities)

		elif what=='set_dirty':
			page = self.page()
			if page.pageType==args['page_type'] and page.projectname==args['projectname']:
				page.reloadGridFromPage()
			else:
				warnings.warn('set_dirty not implemented on hidden pages')

		elif what == 'export_excel':
			grid = self.page().pageGrid
			headers, data, x = grid.copyData(setClipboard=False)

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
		self._log.info('Set project: %s' % project)
		w = self.w
##		w.statusbar_contents.set_info('', 'setProject')
		if not project:
			project = w.project or w.config_global['initial_project']
			self._log.debug('project:'+project['code'])

		if isinstance(project, basestring):
			project = w.config_global.projects.get(project)
		if  'config' not in project:
			self._log.warn("BUG SHITBANG 2015-04-12 - project['comfig'] MISSING!!")
			project['config'] = {} # breakpoint
		w.projectname = project['code']
		w.project = project

		w.gui._update_projectbutton(project)
		w.gui.projectChanged(project['code'])

		if setPage:
			#self._log.debug('call self.x_page().setPage(%s, %s)' % (project['code'], curentPage.page_type))
			curentPage = self.x_page()

			if curentPage is None:
				self._log.RAISE('curentPage not set; can\'t set project')
				return
			elif curentPage.page_type in ('Project', 'Task', 'MyTasks',
			                                'Note', 'User', 'Help', 'Ticket'):
				self._log.nag("Set page to 'Overview'")
				self.x_setPage('Overview', project)
			elif curentPage.page_type in ('User', 'Render', 'Machines'):
				self._log.nag("Don't set project specific page")
				pass # single page (use setting)
			else:
				self._log.nag("Set project specific page")
				self.x_setPage(curentPage.page_type, project)

		if hasattr(w, 'url_field'):
			w.url_field.setText('p=%s'%project['id'])


	def x_setPage(self, pageType, project=None, setProject=True,
	            caller='PageLoader', addToHistory=True,
	            newStyleCustomPage2017=False, **kwargs):
		self._log.info('%s, %s' % (pageType, unicode(project)))

		if caller=='PagesMenu':
			self.w.gui.setCheckedLink('Pages', True)
		else:
			self.w.gui.setCheckedLink(pageType, True)
		if project is None:
			# TODO: When adding standalone pages, project should be set to False
			project = self.w.project

		if isinstance(project, basestring):
			project = CONFIG.default_projects[project]
		if setProject:
			self.x_setProject(project, setPage=False)

		currPage = self.x_page()

		page = self.w.pages.setPageXXX(project, pageType, caller=caller,
		                               newStyleCustomPage2017=newStyleCustomPage2017,
		                               **kwargs)

		if page not in (None, False) and addToHistory:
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
			project = h[1]
			if project:
				tip.append('%i: %s/%s' % (i,h[0],project['code']))
			else:
				tip.append('%i: %s/%s' % (i,h[0],'None'))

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
		try:
			page = self.w.config_global.get('initial_page')
			self._log.debug(page)
##			if w.gui._note_count[1]:
##				if page!='Help':
##					page = 'Note'
##				#self.w.show_infXXo_popup('You have %i unread notes'%w.gui._note_count[1], 10)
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
		except Exception as err:
			# Something went wrong, so just show the default page This method
			# cannot be allowed to fail, as the entire gui will fail to load then
			self._log.exception(err)
			self.x_setPage('Help')
			if qshot.DEV:
				self.w.appx.raise_exception(err)

	def pasteLink(self, url=''):
		url, valid = QtGui.QInputDialog.getText(self.w, 'Paste Url', 'Paste Url:',
		                                        QtGui.QLineEdit.Normal, '')
		if valid:
			print url


	def toggleProject(self, *x):
		self._log.debug('')
		default = CONFIG.default_projects['solan3']
		alternate = CONFIG.default_projects['kutoppen']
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
def main(splashscreen=_SPLASHSCREEN, logging=False, coverage=False, profile=False):
	if splashscreen and not isinstance(splashscreen, QtGui.QSplashScreen):
		raise TypeError('splashscreen')

	def RUN():
		import qshot.gui.manage as manage
		app, gui = manage.launch(None, splashscreen)
		_qapp.exec_()

	if coverage:
		from qshot import Path
		from coverage import Coverage
		cov_dir = Path(qshot.ROOT_PACKAGE, 'scripts/coverage')
		out_dir = Path(cov_dir, 'output').mkdir()
		cover = Coverage(config_file=qshot.ROOT_PACKAGE+'/scripts/coverage/coverage.ini')
		cover.start()
		cover = True

		RUN()

		print 'Writing coverage report. Please wait...'
		cover.stop()
		cover.html_report(directory=out_dir)
		print out_dir
		Path(out_dir).startfile()

	elif profile:
		import cProfile
		cProfile.run("main()", filename=r"C:\qvisten_pipeline\qshot-dev\profile.prof")
		os.system(r"C:\Python27\Scripts\snakeviz.exe C:\qvisten_pipeline\qshot-dev\profile.prof")
		profile = True
		RUN()

	else:
		RUN()

if __name__=='__main__':
	import argparse
	parser = argparse.ArgumentParser()

	parser.add_argument("action")
	parser.add_argument("projectname")
	parser.add_argument("-logging", nargs='?', default='0')

	main()