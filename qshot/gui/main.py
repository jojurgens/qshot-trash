# -*- coding: utf-8-*-
from __future__ import print_function

__all__ = ['main','QshotWindow']

"""
# Split files:
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\sql\_maintenance\maintenance.py
model > tasks stuff
main_pages > PageSet


QClock
  FunkyFloat broken
  py3: Row deselectd after form update
  Reload icon missing
Not attachment rightclick menu
Bulk create tasks - shots/1509
QClock
  FunkyFloat broken
  Row deselectd after form update
  Reload icon missing

"""

# BUGS March 2020
"""
Creating thubnails on movie-based versions shorter than 6 frames (kutoppen q000.8_s001.0)
qt.widgets.editDataTable kind'a broken
multi-edit > tags doesn update grid
Task Rv playback broken

Maya:
   requests missing
   VLC fail

Streamline edit changes - should update frames, seconds, bid days etc in gui immediately
Query frames if total_frames not defined in TaskStatus config
Tags not updating until refresh
Stupid checkboxcombo not showing selection first time
XMultiTagEdit - shitty, tabbing is broken (focusNextPrevChild)
Refresh checkBoxCombo on select (eg tags, asset combos need to show newly created items)
Selection lost when sorting
Fix Show Selected
##"Mark" shots
"""

# 2022
"""
EntityWindow closes when Esc pressed (Skattefunn)
delegate getColors2019 receives colConfig argument twice with different names!
Tasks with days_adjust show correctly in Task Summary but not in Task grid (task_summary_delegate,line 297)


Git log filters not working
QLoad PublishFile columnconfig

# deprecate
__project_gallery_add_remove
edit_in_photoshop
"""
# bukkene 1010, sperm 1439, sabel2 1476

import os, sys, time
import warnings
import weakref
import six
TOTAL_TIME = time.time()

# ------------------------------------------------------------------------------
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import _qshot_bootstrap
_parser = _qshot_bootstrap.global_argparse(name='Qshot', experimental=True)
ARGS, _ = _parser.parse_known_args()
del _parser, _
# ------------------------------------------------------------------------------

import qshot
import qshot.api


qshot._QGRID_ENTITY = False

from qshot import TYPE_CHECKING
import _qshot_bootstrap
from qshot.qsix import basestring, map2
from qshot import constants as c
from qshot import loggers
import qshot._timing as _timing
qshot._RUNNING_GUI = True

_tm = time.time()
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.style as qtstyle
import qshot.qt.window as qtwindow

import qshot.qgrid.constants as qgconst
import qshot.startup
import qshot.application
import qshot.config as CONFIG
import qshot.icons2 as qicons
import qshot.config.dbconfig as dbconfig
from qshot.apps import qproject

import qshot.ui.icons.qrc
_timing._time_load('main packages', _tm)

import qshot.application
import qshot.gui.header as header
import qshot.gui.main_pages
import qshot.gui.misc as misc
import qshot.gui.main_config as main_config

loggers.QSHOT_LOGGER.info('Initial imports in {0:.2f} sec'.format(time.time()-_tm))
_timing._time_load('main packages - all', _tm)
_PREFSLOG = loggers.getLogger('qshot.PREFS.gui_main')

if TYPE_CHECKING:
	_SPLASHSCREEN = None # type: QtGui.QSplashScreen | None # set by manage.py

# ==============================================================================



class QshotWindow(qtwindow.FunkyWindow):
	_windowTitle = 'Qshot %s' % qshot.__version__.replace('_', ' ')
	_log = loggers.getLogger(__name__+'.QshotWindow')

	def __init__(self, parent=None, app=None, projectname='', page=''):
		if qshot.DEBUGMODE: self.DICT = self.__dict__
		isinstance(app, qshot.application.QshotApp)
		# bizarre error here with PyQt5 - requires arg `app`
		super(QshotWindow, self).__init__(parent)
		self.app = app
		self._admin = False

		# Group windows separately in Windows Taskbar, instead of under one Python icon
		qshot.qt.set_windows_app_id('Qshot3-%s' % qshot.EXECUTABLE)

		self._hotkeyActions = None

		self.config_global = main_config.GuiConfig(self, app=app,
		                                           clear_settings=False,
		                                           projectname=projectname,
		                                           page=page)

		self.config_global.mainwindow_instance = self
		self.config_global.junior = False

		# Stores child windows/dialogs as weakrefs. Note that the majority of
		# dialogs/windows should be stored under each page, so that we can hide
		# them when the parent page is hidden
		self._dialogs = {
		    c.DLG_TASKHISTORY:[],
		    c.DLG_TASKSTATUS: [],
		    c.DLG_QTAKE: [],
		    'imageViewers': {
		        'gallery':None,
		        'gallery_windows': None,
		        'note': None,
		        'explorer': None
		    }
		}
		self.BUILDING_WINDOW = True

	def _build(self):
		if qshot.LoggedInUser.name == 'Unknown User':
			from qshot.gui.widgets.loginWidget import LoginDialog
			dlg = LoginDialog(self)
			dlg.userSelectedSignal.connect(qshot.LoggedInUser.set_user)
			dlg.exec_()

		tm = time.time()

		# make sure database connection works. If not, an error message will be
		# shown, and the mainWindow won't be built
		if qshot.qt.QT_VERSION != 'PyQt5':
			check_db = misc.test_database_connection(self)
			if not check_db:
				_SPLASHSCREEN.hide()
				self.DATABASE_ERROR = True
				return

		_SPLASHSCREEN._showSplashMessage('Building window')
		self._log.debug('Execute ui file')

		self.gui = header.Header(self, self.app)
		self.statusbar_contents = header.StatusBarContents(self, self.statusBar())
		self.pageManager = qshot.gui.main_pages.PageManager(self.gui.centralwidget, self.app)
		self.dialogManager = qshot.gui.main_pages.DialogManager(self)

		self.pageLoader = PageLoader(self)
		self.restoreWindowSettings()

		# Set up signals and hotkeys
		self._setupSignals()
		self._hotkeys = self.HotKeys(self)
		self._hotkeys.setup()

		# select what to show initially
		self.setProject(setPage=False)
		self.pageLoader._setInitialPage()

		# Qt options:
		# Show tooltips when hovering, even if window doesn't have focus
		self.setAttribute(Qt.WA_AlwaysShowToolTips)

		# Don't animate combo dropdown - actually this isn't on, because it made
		# some custom combo widgets fail. Can't remember which ones...
		## QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, True)

		extraSpacerLayout = QtGui.QVBoxLayout()
		extraSpacerLayout.setContentsMargins(10,0,0,0)
		extraSpacerLayout.addWidget(self.pageManager)
		self.gui.verticalLayout.addLayout(extraSpacerLayout)
		self.setWindowTitle()
		self.setWindowIcon(qicons.film.clapper_red.QIcon)

	def _setupSignals(self):
		self.gui.signal_command.connect(self._command_delegator)
		self.gui.projectMenu.projectMenuChanged.connect(self.setProject)

		self.gui.logoButton.clicked[bool].connect(self.pageLoader.toggleProject)
		self.gui.logoButton.setStyleSheet('background-color: transparent')

		pm = self.pageManager
		pm.signal_gridSelectionChanged.connect(self.gridSelectionChangedSlot)

		pm.signal_data_loaded.connect(
		    lambda *x: self._afterLoad)

		pm.signal_go_to_project.connect(
		    lambda *x: self.setProject(*x))
		pm.signal_command.connect(
		    lambda *x: self._command_delegator(*x))

		self.gui.previousButton.clicked.connect(lambda *x: self.pageLoader.history.go(-1))
		self.gui.nextButton.clicked.connect(lambda *x: self.pageLoader.history.go(1))

		self.pageManager.signal_beforeSwitchPage.connect(
		    lambda *x: self.dialogManager.setDialogVisibility(*x))
		self.pageManager.signal_showDialog.connect(
		    lambda *x: self.dialogManager.showPanel(*x))

	# ==========================================================================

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
		self._shown = True
		self._afterShow()

	def _beforeShow(self):
		self._log.debug('')
		#self.centralWidget().setStyleSheet(qtstyle.STYLESHEET.toolTip)

		if hasattr(self.config_global, 'OVERRIDE_offset_window'):
			from random import randint
			self.move(self.pos().x() + randint(1, 200),
			          self.pos().y() + randint(1, 100))
			self._log.debug('OVERRIDE_offset_window hack')

	def _afterShow(self):
		self.app.gui._timing['startup'] = time.time()-TOTAL_TIME
		if qshot.DEBUGMODE:
			windowTitle = ('{title} (startup: {startup:.1f})'
			               .format(title = self._windowTitle,
			                       startup = self.app.gui._timing['startup']))
			self.setWindowTitle(windowTitle)
			QtCore.QTimer.singleShot(5000, lambda: self.setWindowTitle())

		msg = ('STARTED QSHOT in {0:.2f} sec'.format(self.app.gui._timing['startup']))
		self._log.notice(msg); print(msg)

		if hasattr(self, 'BUILDING_WINDOW'):
			del(self.BUILDING_WINDOW)
		if not qshot.qt.isdeleted(_SPLASHSCREEN):
			_SPLASHSCREEN.hide()

		# Repaint the window in order to show it before load starts -
		# using QtGui.QApplication may cause crashes
		self.repaint()
		self.gui._afterShow()

		page = self.pageManager.currentPage()
		if hasattr(page, '_initialLoad'):
			# Page._initialLoad() is always called after a page has been build.
			# However, if the MainWindow is still being built, we delay loading
			# data, so we have to call initial_load() again from here
			page._initialLoad()
			self.setCursor(Qt.ArrowCursor)
			page._internal['initialLoadDone'] = True

		if hasattr(page, '_onShow'):
			page._onShow()

		import qshot.gui.header as header # avoid circular
		header._setupRestartWarning(self)

		if qshot.database_config().sqlite:
			msg = (
			    'QShot is running in demo mode. Changes will not be'
			    ' visible in standard Qshot, so go crazy and test things!'
			)
			if qshot.database_config().sqlite_path:
				msg += (
				    '\nData is saved to %s. Remove this file to reset the demo to default'
				    % qshot.database_config().sqlite_path
				)
			else:
				msg += (
				    '\nData is only held in memory while Qshot is running and'
				    ' will not be saved when Qshot quits.'
				)
			QtGui.QMessageBox.warning(self, 'Demo Warning', msg)

		if ARGS.database:
			msg = (
			    'QShot is running with a test database. Changes will not be'
			    ' visible in standard Qshot, so go crazy and break things!'
			    '\nKeep in mind that data may be restored to default at any moment,'
			    ' and can not be exported to normal QShot, so this is for testing only.'
			)
			QtGui.QMessageBox.warning(self, 'Testy Database Warning', msg)

	@qshot.catch_errors
	def setWindowTitle(self, title=''):
		if not title and self.pageManager.currentPage():
			pageType = self.pageManager.currentPage().page_type
			version = qshot.__version__.replace('_', ' ')
			formatArgs = {
				'version': version,
				'pageType': pageType,
				'project': self.project['name']
			}
			if pageType in qshot.gui.main_pages.PageManager.pages['standalone_pages']:
				title = u'Qshot {version} - {pageType}s'.format(**formatArgs)
			else:
				title = u'Qshot {version} -{project}- {pageType}s'.format(**formatArgs)

		if os.getenv('WINGDB_ACTIVE'):
			title += ' (wing)'
		QtGui.QMainWindow.setWindowTitle(self, title)

	def restart(self):
		self._log.debug('')
		self.app.restart(self)

	# ==========================================================================

	def __misc(self): pass

	def _hideThings(self, what):
		# Bug: self.parts_of_gui_hidden is an app wide setting; should be page specific
		# TODO: Move to PageLayout or something
		self._log.debug('')
		page_layout = self.pageManager.currentPage().GUI.page_layout
		if what == 'all':
			self.gui.widget.setVisible(not self.gui.widget.isVisible())
			self.page().gui.toggleAllPanes()
			return

		if what=='header':
			self.gui.widget.setVisible(not self.gui.widget.isVisible())
		elif what=='sidebar':
			self.page().GUI.togglePane(sideBar=True)
		elif what=='panels':
			hidden = getattr(self, 'parts_of_gui_hidden', False)

			for name in ('centerSplitter_bottomContentWidget', 'mainSplitter_contentRight'):
				widget = page_layout[name]
				if widget:
					if hidden:
						widget.show()
					else:
						widget.hide()
			self.parts_of_gui_hidden = not hidden
			if self.parts_of_gui_hidden:
				self.showPopup('Panels hidden. Press § to show them again')
			else:
				self.hidePopup()

	#@qshot.catch_errors
	def setFontSize(self, x='', processEvents=True):
		self._log.debug('')
		DEFAULT_SIZE = 11
		if not getattr(QtGui, 'qApp', None):
			return # pyside
		font = QtGui.QApplication.font();
		size = font.pixelSize()
		if not x:
			return
			#if getattr(cnf, 'fontSize', None):
			#    size = int(cnf.fontSize)
			#    if size==-1:
			#        cnf.fontSize=None
			#        return
			#else:
			#    return
		else:
			if size == -1:
				size = DEFAULT_SIZE
			if x=='+':
				size += 1
			elif x=='-':
				size -= 1
			else:
				size = int(x)
		font.setPixelSize(size)
		QtGui.qApp.setFont(font)
		print('setFontSize(%i)' % size)
		#self.pages.styleSheet().replace('font-size:%ipx' % cnf.fontSize, '')

	# Refactor - this class will be moved out soon, but keeping it here now for diffing
	class HotKeys(object):
		# FixMe: this class accesses too much on window
		def __init__(self, window):
			self.window = window
			self._log = window._log

		# we just use functions instead of lambdas a few places so we can set breakpoint
		def focusFind(self, *x):
			self._log.debug('')
			page = self.window.pageManager.currentPage()
			if hasattr(page, 'set_focus_searchfield'):
				page.set_focus_searchfield()

		def openDir(self, *x):
			self._log.debug('')
			page = self.window.pageManager.currentPage()
			if hasattr(page, 'cmd_open_dir'):
				page.cmd_open_dir()

		def dragnDropOptions(self, *x):
			self._log.debug('')
			import qshot.gui.pages.qgrid_dragdrop as dnd
			dlg = dnd.DragDropOptionsDialog(self.window, self.app, '', '')
			dlg.show()

		def hotkeyPressed(self, key):
			self._log.debug(key)
			# pass on to current page
			page = self.window.pageManager.currentPage()
			if hasattr(page, '_on_hotkey_pressed'):
				page._on_hotkey_pressed(key)

		def escPressed(self, *x):
			self._log.debug('')
			window = self.window
			if hasattr(QtGui.QApplication.instance(), 'RUNNING_CLICKTEST'):
				window.gui.runClickTest(False)

			elif hasattr(self, 'qlaunch') and window.qlaunch.gui.isVisible():
				window.qlaunch.gui.hide()
			else:
				# First see if focused widget has an Escape key handler
				focused = QtGui.QApplication.focusWidget()
				if hasattr(focused, 'escapePressed'):
					handled = focused.escapePressed()
					if handled:
						return

				for k in ('gallery','note','explorer'):
					imgViewer = window._dialogs['imageViewers'][k]
					if imgViewer and imgViewer.isVisible():
						imgViewer._restoreMainWindow()
				else:
					self.hotkeyPressed('esc')

		def setup(self):
			window = self.window
			self._hotkeyActions = [
			    ('Ctrl+Space',     lambda: window.cmd_play(),     'Play all in Rv'),
			    ('Space',          lambda: window.cmd_play(True), 'Play selected in Rv'),
			    ('Q',              lambda: window.cmd_play(quickPreview=True), 'Play single shot/version in DJV'),

			    ('Alt+`',         lambda: window._hideThings('header'),     'Toggle showing bottom and right panels'),
			    ('Alt+|',         lambda: window._hideThings('header'),     'Toggle showing bottom and right panels'), # same as ` on Norwegian keyboards

			    ('`',             lambda: window._hideThings('panels'),     'Toggle showing bottom and right panels'),
			    ('|',             lambda: window._hideThings('panels'),     'Toggle showing bottom and right panels'), # same as ` on Norwegian keyboards

			    ('Ctrl+`',         lambda: window._hideThings('sidebar'),   'Toggle showing left sidebar'),
			    ('Ctrl+|',         lambda: window._hideThings('sidebar'),   'Toggle showing left sidebar'), # same as ` on Norwegian keyboards
			    ('Shift+`',        lambda: window._hideThings('sidebar'),   'Toggle showing left sidebar'),
			    ('Shift+|',        lambda: window._hideThings('sidebar'),   'Toggle showing left sidebar'), # same as ` on Norwegian keyboards
			    ('Ctrl+Shift+`',   lambda: window._hideThings('all'),       'Toggle showing left sidebar'),
			    ('Ctrl+Shift+|',   lambda: window._hideThings('all'),       'Toggle showing left sidebar'), # same as ` on Norwegian keyboards

			    ('Ctrl+Left',      lambda: self.hotkeyPressed('Ctrl+Left'),  'Previous Something'),
			    ('Ctrl+Right',     lambda: self.hotkeyPressed('Ctrl+Right'), 'Next Something'),

			    ('Alt+Left',       lambda: window.pageLoader.history.go(-1), 'Go to previous page'),
			    ('Alt+Right',      lambda: window.pageLoader.history.go(1), 'Go to previous page'),

			    ('-','-','-'),
			    ('Ctrl+F',         self.focusFind, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
			    ('Ctrl+O',         self.openDir, 'Open folder'),

			    ('Ctrl+D',         self.dragnDropOptions, "Drag'n Drop Options"),
			    ('-','-','-'),
			    ('Alt+D',          lambda: window.setPage('Admin'    , window.project), 'Go to Admin pages'),
			    ('Alt+A',          lambda: window.setPage('Asset'    , window.project), 'Go to Asset page'),
			    ('Alt+Q',          lambda: window.setPage('Sequence' , window.project), 'Go to Sequence page'),
			    ('Alt+S',          lambda: window.setPage('Shot'     , window.project), 'Go to Shot page'),
			    ('Alt+T',          lambda: window.setPage('Task'     , window.project), 'Go to Task page'),
			    ('Alt+N',          lambda: window.setPage('Note'     , window.project), 'Go to Note page'),
			    ('Alt+V',          lambda: window.setPage('Version'  , window.project), 'Go to Version page'),
			    ('Alt+K',          lambda: window.setPage('Take'     , window.project), 'Go to Take page'),
			    ('Alt+L',          lambda: window.setPage('Slate'    , window.project), 'Go to Slate page'),
			    ('Alt+G',          lambda: window.setPage(qshot.constants.GALLERY, window.project), 'Go to Gallery page'),
			    ('-','-','-'),
			    ('F1',             lambda: window.setPage('Help'), 'Show Help'),
			    ('Ctrl+R',         window.reloadPage, 'Reload'),
			    ('-','-','-'),
			    ('Esc',            self.escPressed, 'Hide Qtray, disable custom filter or deselect all rows'),
			    ('Alt+Backspace',  lambda: self.hotkeyPressed('Backspace'), 'xxx'),
			    ('Ctrl+Backspace', lambda: self.hotkeyPressed('Ctrl+Backspace'), 'xxxx'),
			    ('Ctrl+S',         lambda: self.hotkeyPressed('Ctrl+S'), 'Save Note'),
			    ('Ctrl+N',         lambda: self.hotkeyPressed('Ctrl+N'), 'Create Note'),
			    ('Ctrl+K',         lambda: self.hotkeyPressed('Ctrl+K'), 'Close Note'),
			    ('Ctrl+R',         lambda: self.hotkeyPressed('Ctrl+R'), 'Reply to Note'),
			    ('Ctrl+G',         lambda: self.hotkeyPressed('Ctrl+G'), 'Context dependent'),
			    #('Ctrl+E',        lambda: self.hotkeyPressed('Ctrl+E'), 'Context dependent'),
			    #('Ctrl+D',        lambda: self.hotkeyPressed('Ctrl+D'), ''),

			    ('Ctrl+E',         lambda: self.hotkeyPressed('Ctrl+E'), 'Export Excel'),
			    ('Ctrl+M',         lambda: self.hotkeyPressed('Ctrl+M'), 'Export Quicktime'),

			    ('Ctrl++',         lambda: window.setFontSize('+'), 'Increase Font Size'),
			    ('Ctrl+-',         lambda: window.setFontSize('-'), 'Decrease Font Size'),
			    ('Ctrl+Alt+Backspace',  lambda: window._log.debug('CLEAR_LOGVIEW!'), 'Debug stuff'),
			]

			# hotkey actions
			for hotkey, callback, x in self._hotkeyActions:
				if hotkey != '-' and callback is not None:
					action = QtGui.QAction(window)
					action.setShortcut(hotkey)
					action.triggered.connect(callback)
					window.addAction(action)

		def showHelp(self, *x):
			self._log.debug('')
			text = '<b>HotKeys:</b><br><table>'
			for hotkey, x, tip in self._hotkeyActions:
				if hotkey=='-':
					text += '</table><hr color=grey><table>'
				else:
					text += '<tr><td width=100>%s</td><td>%s</td></tr>' % (hotkey, tip)
			text += '</table>'
			from qshot.qt.widgets.dialogs import TextDialog
			self.textWindow = TextDialog(self, text, 'Help',
			                             html=True, width=680, height=860)
			self.textWindow.show()

	def _afterLoad(self, data):
		self._log.debug('')
		self.signal_data_loaded.emit(data)
		self.statusbar_contents.set_info('', self.pageManager.currentPage())

	# ==========================================================================

	def __pages(self): pass

	def setProject(self, project=None, setPage=True, figureItOut=False):
		self.pageLoader._setProject(project, setPage, figureItOut)

	def setPage(self, pageType, project=None, setProject=True,
	            after_switch_args=None, clear=False,
	            caller='MainWindow', newStyleCustomPage2017=False):
		kwargs = locals().copy(); del(kwargs['self'])
		project = project or self.project
		# Hacks for library projects that should only have a single page
		if project:
			if project['code'] == 'all_versions':
				if self.project['code'] != 'all_versions':
					self._previousProject = self.project
				elif pageType != 'Version':
					kwargs['project'] = self._previousProject
			elif pageType=='Render':
				if dbconfig.show_qube_page.getbool(project['id']):
					kwargs['pageType'] = 'Qube'
				else:
					kwargs['pageType'] = c.DEADLINE_PAGETYPE

		return self.pageLoader._setPage(**kwargs)

	def page(self):
		page = self.pageManager.currentPage()
		import qshot.gui.pages.entity_page as mod
		isinstance(page, mod.EntityPage)
		return page

	def currentPage(self): # duplicate, hoho
		page = self.pageManager.currentPage()
		import qshot.gui.pages.entity_page as mod
		isinstance(page, mod.EntityPage)
		return page

	def reloadPage(self, reloadScripts=False):
		self.pageLoader._reloadPage()

	def showAdmin(self, onOff=None):
		if onOff is None:
			self._admin = not self._admin
		self.pageLoader._showAdmin(self._admin)

	# ==========================================================================

	def __save_restore_setting(self): pass

	def showEvent(self, event):
		self._log.debug('')
		super(QshotWindow, self).showEvent(event)
		if not self._shown:
			# Silly hack shit - old fix to force Qt to display gui elements
			# correctly. Probably not needed any more
			width, height = self.width(), self.height()
			self.resize(width, height-1)
			qshot.startup.check_drive_mapping(self)

	def closeEvent(self, event):
		self._log.debug('')
		for k in ('gallery','note'):
			imgViewer = self._dialogs['imageViewers'][k]
			if imgViewer and imgViewer.isVisible():
				imgViewer._restoreMainWindow()
				event.ignore()
				return

		if self.isMaximized():
			self.showNormal()
			QtGui.QApplication.processEvents()
			self.hide()

		self.saveWindowSettings()

		if 'python' not in qshot.EXECUTABLE:
			event.ignore()
			self.hide()
		else:
			self.app.shutdown()
			event.accept()

	@qshot.catch_errors
	def saveWindowSettings(self, echo=False):
		_PREFSLOG.debug('')
		self.app.preferences2018.save_preferences()

	@qshot.catch_errors
	def restoreWindowSettings(self):
		_PREFSLOG.debug('')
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

	def gridSelectionChangedSlot(self, gridSelectionData):
		self.statusbar_contents.setStatusbarInfo(gridSelectionData[qgconst.SL_PAGE],
		                                         gridSelectionData[qgconst.SL_ROWDATA])

	# ==========================================================================
	def __commands(self): pass

	def cmd_play(self, slected_only=False, **kwargs):
		self._log.debug('')
		page = self.pageManager.currentPage()
		if CONFIG.use_view_under_mouse: # False
			viewUnderMouse = page.pageGrid.viewUnderMouse()
			viewUnderMouse.signal_command.emit('play', {'slectedOnly':slected_only})
		else:
			if hasattr(page, 'cmd_play'):
				page.cmd_play(slected_only, **kwargs)
			else:
				print('%s pages do not support playback' % page.page_type)

	def _command_delegator(self, what, args):
		self._log.debug2(what)
		try:
			page = self.pageManager.currentPage()
		except:
			# Never mind. This will fail soon enough in any case
			pass

		if what == c.CMD_SHOW_QTAKE2:
			import qshot.entities.take.page.take_actions as take_actions
			try:
				gui = take_actions.show_qtake2(self, entity=args['entity'])
				self._dialogs[c.DLG_QTAKE].append(weakref.proxy(gui))
			except qshot.exc.NothingFoundError as err:
				self.app.show_error(str(err))
		elif what=='goToPage':
			if not args:
				qshot.RAISE_HELL('goToPage called twice?')
				return
			toPage = args.pop('page')
			if 'textSearch' in args:
				page = self.setPage(toPage, args.pop('project'),
				                    setProject = True, clear = True,
				                    after_switch_args = {'cancel_initial_load': True})
				page.setTextSearch(text=args.pop('textSearch'), **args)

		elif what in ('jump_to2', 'setSelectedSequences'):
			if 'project' not in args:
				args['project'] = self.project
			self.pageLoader.jumpTo(what, args)

		elif what == 'afterStatusGridSelectionChanged': # @2qr21
			entity_type, projectname, steps_statuses = args
			if page.page_type == entity_type and page.projectname==projectname\
			   and entity_type in ('Shot', 'Asset'):
				page.sidebar._setTaskStatusesSameAsTaskGui(steps_statuses)

			elif page.page_type=='Task':
				sb = page.sidebar
				sb.clear_filters(blockSignals=True)

				statuses = []
				for statuslist in steps_statuses.values():
					statuses.extend(statuslist)
				statuses = list(set(statuses))

				conditions = [
				    ['projectname', 'is', [projectname]],
				    ['step', 'is', list(steps_statuses.keys())],
				    ['status', 'is', statuses],
				    ['link_type', 'is', entity_type],
				]
				page.load({
				        'conditions': {'conditions': conditions, 'operator': 'and'},
				        'operator': 'and',
				    })

		elif what=='page_selected':
			if self.__dict__.get('BUILDING_WINDOW'):
				# Don't run this when gui is still being built
				return # breakpoint 2018-10-15
			# todo: How does this work w page being built
			projectname = ''
			if page not in ('Project','Task','Note','People'):
				projectname = self.project['name']

			self.setWindowTitle()
			# Save prefs each time we switch page
			# FixMe: but only AFTER window has actually been built
			self.saveWindowSettings()

		elif what == 'setDirtyPage':
			pass
			#self.pageLoader._setDirtyPage(**args)

		elif what == 'setFontSize':
			self.setFontSize(args)

		elif what in (c.EXPORT_GALLERY_HTML, c.EXPORT_ENTITYLIST_HTML,
		              c.EXPORT_FREDSFUNKYFLYER):
			entities = (page._pageSelectedEntities()
			            if what==c.EXPORT_FREDSFUNKYFLYER else page.ENTITY_LIST2)
			import qshot.commands
			qshot.commands.export_webpage(what, entities, **args)

		elif what=='set_dirty':
			page = self.pageManager.currentPage()
			if page.pageType==args['page_type'] and page.projectname==args['projectname']:
				page.reloadGridFromPage()
			else:
				warnings.warn('set_dirty not implemented on hidden pages')

		elif what in ('after_take_edited',
		              'after_shoot_finished','after_shoot_approved'):
			page = self.pageManager.currentPage()
			page.reloadGridFromPage(emit_selection_changed=True)

		elif what in ('runAllPageTests',
		              'runPageTests',
		              'runClickTest',
		              'runGalleryTest',
		              'runEditTest'):
			self.runTest(what, True)

		elif what=='stopRunningTests':
			self.runTest('', False)

		elif what=='_showPlayerPopup':
			self._showPlayerPopup(**args)

		elif what=='showCreateProject':
			from qshot.entities.project.form import create_project_form
			create_project_form.dialog_factory(self)

		elif what=='setProjectFromSelection':
			if args['selected']:
				ent = args['selected'][0]
				self.pageLoader._setProject(ent, setPage=False, figureItOut=True)
		else:

			self.app.execute_command(what, args)

	def _debug_info(self):
		return self.pageManager.currentPage()._debug_info()

	def _showPlayerPopup(self, entities, selected=None):
		selected = selected or entities
		if QtGui.QApplication.mouseButtons():
			return
		player = getattr(self, 'quickPlayDialog', None)
		if player and player.isVisible() and player.settings['auto_load']:
			player.close()
			return
		if not selected:
			return
		entity = selected[0]
		import qshot.projectpaths.version_path as vp
		try:
			moviepath = vp._mov_path_for_entity(entity, check_exists=False)
		except:
			moviepath = vp._mov_path_for_entity(entity, check_exists=False,
			                                    forceHack=True)

		if not moviepath:
			self.showPopup('Could not find movie', 2000)
			return

		if 'python' not in qshot.EXECUTABLE:
			self.showPopup('QuickPlay not available in %s'
			               % qshot.EXECUTABLE.capitalize(), 2000)
			return

		if not player:
			from qshot.qt.mediaviewer.vlc import quickplay
			player = self.quickPlayDialog \
			    = quickplay.PopupPlayer(self.window(), self.app)
			self.pageManager.signal_gridSelectionChanged.connect(
			    lambda *x: player._parentSelectionChanged(*x))

			def playerClosed():
				#self.quickPlayDialog.deleteLater()
				self.quickPlayDialog = None
			player.closed.connect(playerClosed)

		player.setEntities(entities, selected, force=True)
		player.show()

	def runTest(self, what, state=None):
		from qshot.gui import _qt_tests
		#reload(_qt_tests)
		what = what.lower()
		self.gui.testRunningWIdget.setVisible(state)
		self.gui.testInfoLabel.setText('')
		self.gui.clickalotLabel.setText("Running Tests")
		if state:
			if 'allpage' in what:
				def cb(text):
					self.gui.testInfoLabel.setText(text)
				QtGui.qApp.RUNNING_QTEST = 'page'
				_qt_tests.runAllPageTests(self, callback=cb)
				self.showInfo('Finished page tests')

			elif 'page' in what:
				QtGui.qApp.RUNNING_QTEST = 'singlePage'
				_qt_tests.doPageTest(self.page())

			elif 'edit' in what: # old and broken
				QtGui.qApp.RUNNING_QTEST = 'edit'
				self.gui.clickalotLabel.setText('Running Edit Tests')
				_qt_tests.editColumnTest(self)

			elif 'click' in what: # hidden from user
				QtGui.qApp.RUNNING_QTEST = 'click'
				self.gui.clickalotLabel.setText("Sir Click'a Lot")
				_qt_tests.clickGridTest(self, 9999999)

			elif 'gallery' in what: # hidden from user
				QtGui.qApp.RUNNING_QTEST = 'click'
				self.gui.clickalotLabel.setText("Gallery Test")
				_qt_tests.runGalleryTest(self)


			# Call this method again to remove test gui
			self.runTest('', False)
		else:
			QtGui.qApp.RUNNING_QTEST = False


class PageLoader(object):
	_log  = loggers.getLogger(__name__+'.PageLoader')
	def __init__(self, window):
		self._log.debug('')
		self.w = window
		self.pm = window.pageManager
		isinstance(window, QshotWindow)

		# Ths History functionality is supposed to let us go back and forth
		# between pages, but it's a bit worthless as long as we don't also allow
		# history on page filters. We'll keep it as a reminder though - the arrow
		# buttons are hidden in the gui, so the user won't have access to the
		# functionality except with alt-left, alt-right
		try:
			from qshot.gui.misc import PageHistory
			self.history = PageHistory(self)
		except ImportError:
			pass # Doesn't matter at all if it fails

	def toggleAdmin(self, onOff):
		if onOff:
			self._setPage('Project')
		else:
			self._setPage('Overview')

	def _showAdmin(self, onOff):
		if onOff:
			self._setPage('Project')
		else:
			self._setPage('Overview')


	def _setProject(self, project=None, setPage=True, figureItOut=False):
		w = self.w
		if not project:
			# Should use sys.argv, but not supported yet by QLaunch
			project = os.getenv('PROJECTNAME', w.config_global['initial_project'])

		if isinstance(project, basestring):
			try:
				project = qshot.api.ProjectCache.get(project)
			except:
				# Requested project doesn't actually exist. Maybe user spelled it wrong.
				project = qshot.config.projects.default_projects['default']

		elif figureItOut:
			selected = project
			project = None
			# if selected['entity_type'] in self.pm.pages['autoSwitchProject']:
			# Switch  project based on which entity is selected
			if 'project' in selected:
				project = qshot.api.ProjectCache.get(selected['project'])
			elif selected['entity_type'] == 'Project':
				project = selected
			elif selected['entity_type'] in self.pm.pages['autoSwitchProject']:
				project = (
					selected.get('project_id')
					or selected.get('projectname')
					or selected.get('project_id')
				)
				if project:
					project = qshot.api.ProjectCache.get(project)
			if not project:
				return

		self._log.debug('Set project: %s' % project['code'])

		if 'config' not in project:
			# Happens to qshot_testproject, for example. 2019-05-27
			self._log.warn("BUG SHITBANG 2015-04-12 - project['config'] MISSING!!")
			project['config'] = {}  #
		w.projectname = project['code']
		w.project = project

		w.gui._updateProjectButton(project, setIcon=not figureItOut)
		w.gui.projectBar.projectChanged(project)
		if hasattr(w, 'qlaunch'):
			w.qlaunch.gui.projectMenuButton.setProject(project)

		if setPage:
			# self._log.debug('call self._page().setPage(%s, %s)' % (project['code'], currentPage.page_type))
			currentPage = self.pm.currentPage()

			if currentPage is None:
				qshot.RAISE_HELL("currentPage not set; can't set project")
				return
			elif currentPage.page_type in ('Project', 'Task', 'MyTasks',
			                               'Note', 'User', 'Help'):
				self._log.nag("Set page to 'Overview'")
				self._setPage('Overview', project)
			elif currentPage.page_type in ('User', 'Render', 'Machines'):
				self._log.nag(
					"Don't set project specific page"
				)  # single page (use setting)
			else:
				self._log.nag("Set project specific page")
				self._setPage(currentPage.page_type, project)


	def _setPage(self,
				 pageType, # type: str
				 project = None, # type: str | int | dict | CahcedProject | projectEntity
				 setProject = True,
				 caller = 'PageLoader',
				 addToHistory = True,
				 newStyleCustomPage2017 = False,
				 **kwargs
				 ):
		self._log.debug(
			'Set page: %s/%s' % (pageType, project['code'] if project else None)
		)
		if qshot._QPROJECT:
			if pageType in ('ProjectsMain', 'Admin'):
				pageType = 'Project'
			self.w._admin = pageType in qproject.ENTITY_TYPES
			self.w.gui.projectBar.toggleAdminBar(self.w._admin)

		if pageType == 'PlayItem':
			pageType = 'Playlist'  # PlayList/PlayItem hack #93810

		if caller == 'PagesMenu':
			self.w.gui.projectBar.setCheckedLink('Pages', True)
		else:
			self.w.gui.projectBar.setCheckedLink(pageType, True)

		if project is None:
			# TODO: When adding standalone pages, project should be set to False
			project = self.w.project

		if isinstance(project, basestring) and project != 'Help':
			project = CONFIG.default_projects['NO_PROJECT']

		if setProject:
			self._setProject(project, setPage=False)

		if pageType in qicons.qproject:
			self.w.gui._updateProjectButton(
				project=None, icon=qicons.qproject[pageType]
			)

		page = self.pm._mainPagesSetPage(
			project, pageType, newStyleCustomPage2017 = newStyleCustomPage2017, **kwargs
		)

		if page not in (None, False) and addToHistory and hasattr(self, 'history'):
			self.history.add(pageType, project)
		try:
			window = page.sub_tabs._window
			if window.showHideHack:
				page.sub_tabs._window.show()
		except:
			pass
		return page

	def _reloadPage(self, reloadScripts=False):
		self._log.debug('')
		if reloadScripts:
			qshot.refresh()
		self.w.currentPage().reloadGridFromPage(emit_selection_changed=True)

	def setDirtyPage(self, page_type, projectname):
		"""
		This is only used right now to update the sequence page when the user
		sets a sequence thumbnail in the shot page - and when adding stuff to
		the project gallery. Quick hack that ought to be implemented in a much
		better way"""
		page = self.pm[page_type].get(projectname)
		if page:
			page.reloadGridFromPage('setDirtyPage', busyCursor=False)

	def _setInitialPage(self):
		def do_it():
			page = self.w.config_global.get('initial_page')
			self._log.debug(page)
			# go straight to note page if any new ones
			##if w.gui._note_count[1]:
			##    if page!='Help':
			##        page = 'Note'
			##    #self.w.show_infXXo_popup('You have %i unread notes'%w.gui._note_count[1], 10)

			if 'rv' in sys.executable:
				page = 'Shot'
			else:# or  # default initial page> move
				if 'maya' in sys.executable and not page:
					# maya silliness: default value isnt used
					page = 'Project'
				if page=='Task':
					page = 'MyTasks' # hahaha
				if page=='Render':
					page = c.DEADLINE_PAGETYPE

			if page in ('emptyWidget', None, ''):
				page = 'Help'
			self._log.debug('set initial page: %s' % page)
			_SPLASHSCREEN._showSplashMessage('Build %s page' % page)
			self._setPage(page)

		if qshot.USERNAME=='jo.jurgens':
			do_it()
		else:
			try:
				do_it()
			except Exception as err:
				# Something went wrong, so just show the default page This method
				# cannot be allowed to fail, as the entire gui will fail to load then
				self._log.exception(err)
				self._setPage('Help')

				if qshot.DEBUGMODE:
					six.reraise(*sys.exc_info())

	def toggleProject(self, *x):
		self._log.debug('')
		default = qshot.api.ProjectCache.get(
		    CONFIG.default_projects['default']) # type: qshot.api.CachedEntity # dbconfig

		alternate = qshot.api.ProjectCache.get(
		    CONFIG.default_projects['alternate']) # type: qshot.api.CachedEntity

		if self.w.projectname not in (default['code'], alternate['code']):
			self._setProject(default)
		elif self.w.projectname==alternate['code']:
			self._setProject(default)
		else:
			self._setProject(alternate)

	def jumpTo(self, what, args):
		# When jumping from sequence to shot page,
		# or selecting 'Show all shots in Sequence' in shot contextmenu,
		# Then we'll just select the corresponding sequences in the seqlist.

		# When jumping from Version, Note, Take pages to Shot page,
		# on the other hand, we need to load specific shots
		toPage = args.pop('jumpToPage', args.pop('page', self.w.page().page_type))
		project = args.pop('project')
		page = self._setPage(toPage, project,
		                     setProject = True,
		                     clear = True,
		                     after_switch_args = {
		                         'cancel_initial_load': True
		                     })

		if what in ('setSelectedSequences',):
			page.setSelectedSequences(**args)
		else:
			if 'textSearch' in args:
				page.setTextSearch(args['textSearch'])
			else:
				ids = 'id:%s' % ','.join(map2(str, args['shot_ids']))
				page.setCustomSearch(ids)

		QtGui.QApplication.processEvents() # ok


def launch(**kwargs):
	import qshot.gui.manage as manage
	qapp, splashscreen = qshot.gui.manage._showSplashScreen()
	app, gui = manage.launch(None, splashscreen, **kwargs)
	qapp.exec_()
main = launch

if __name__=='__main__':
	# The gui can be started with sqlite as data source, and optionally with a
	# default project already created. The Sqlite database will be an in-memory
	# database unless path to ``sqlite_file`` is given (use . for the Qshot root folder).

	# -sqlite -sqlite_file . -create_demo_project
	# -sqlite -sqlite_file C:\qvisten_pipeline\QSHOT.db -create_demo_project

	# Override which database to connect to by providing a different MySQL url
	# -database mysql://qshot_user:password@10.1.0.42:3306/qshot5_dev
	# -database mysql://root:a@localhost:3306/qshot4 -log_print -loglevel DEBUG

	# Use the test database (currently qshot4_dev)
	# -testdb

	# run with logging enabled, broadcast log and show LogWindow
	# -log_broadcast -loglevel DEBUG -logwindow

	# -log_print -loglevel DEBUG


	launch()
