# -*- coding: utf-
# 2.7
__all__ = ['main','QshotWindow']

"""
dbconfig todo
sequence_has_tasks
"""

import os, sys, time
TOTAL_TIME = time.time()
print(sys.executable)
print(__file__ + '\n')

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot.qt
from qshot.qt import QtCore, QtGui, Qt, __version__
QtGui.SHOW_SPLASHSCREEN = True
from qshot.gui.splashscreen import SPLASH
import qshot.startup

import qshot.loggers as _loggers
_logger = _loggers.register_logger(_loggers.get_logname(__file__))
_LOG = _logger.debug

_tm = time.time()
import qshot.sql.session as sess
print 'Connect to database:', round(time.time()-_tm, 3)
del(sess)

_tm = time.time()
import qshot
from qshot.gui.splashscreen import SPLASH

import qshot.application
SPLASH.showMessage('Loading Scripts', True)
import qshot.config as CONFIG
SPLASH.showMessage('Loaded config', False)
import qshot.configg.gui as config_gui
SPLASH.showMessage('Loaded config_gui', False)
from qshot.lib.qpath import Path
SPLASH.showMessage('Loaded qpath', False)
import qshot.qt.window as qtwindow
SPLASH.showMessage('Loaded qtwindow', False)
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
SPLASH.showMessage('Loaded qicons', False)
import qshot.gui.main_pages
SPLASH.showMessage('Loaded main_pages', False)
import qshot.gui.misc as misc
SPLASH.showMessage('Loaded misc', False)

from qshot.lib.dicts import DictMixin
import qshot.gui.scratch as scrath
import qshot._shameful_hacks as shame
import qshot.hooks
from qshot.gui.main_config import Config

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

##print 'Main imports: %s sec' % round(time.time()-_tm, 3)

# ==============================================================================


class QshotWindow(qtwindow.MainWindow):
	windowIcon = qicons.film.clapper_blue
	_windowTitle = 'Qshot %s' % qshot.__detailed_version__.replace('_', ' ')

	_log = register_logger(_LOGNAME+'.QshotWindow')
	__debug = _log.debug

	# Signals that are connected to and fired from children - ONLY used by the
	# Project page. Will be deprecated
	_sig_rcv_show_info_popup = QtCore.pyqtSignal(list, int)
	_sig_rcv_hide_info_popup = QtCore.pyqtSignal()

	# emitted by self.set_project; not used anywhere:
	signal_project_changed              = QtCore.pyqtSignal(dict)

	signal_view_selection_changed       = QtCore.pyqtSignal(object, object, list)
	signal_after_view_selection_changed = QtCore.pyqtSignal(object, object, list)
	signal_view_doubleclicked           = QtCore.pyqtSignal(object, object)
	signal_data_loaded                  = QtCore.pyqtSignal(list)
	signal_window_shown                 = QtCore.pyqtSignal()

	def __init__(self,
	             parent=None,
	             APP = None,
	             classes = None,
	             projectname='',
	             seqname='',
	             step='',
	             columns=None,
	             FUCK_YEAH = False,
	             error_log = '',
	             clear_settings = False,
	             load_entity = None,
	             errorlogger = '',
	             **kwargs):
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		if qshot.MEGA:
			if not APP:
				APP = qshot.application.QshotApp(errorlogger=errorlogger)
			self.APP = APP
			self.APP.window = self
		else:
			self.APP = 0
			self._app_id = App.__id__
		#-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-
		self.__debug('CLEAR_LOG')
		qshot.qt.set_windows_app_id('Qshot')

		# parts_of_gui_hidden - used by self._hideThings();
		# keeps track of whether gui elements have been temporarily hidden
		self.parts_of_gui_hidden = False

		self.DICT = self.__dict__
		tm = time.time()

		if not hasattr(QtGui.QApplication.instance(), 'dark'):
			QtGui.QApplication.instance().dark = True

		QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, True) # don't animate combo dropdown

		self._hotkeyActions = None
		self._unMaximisedSize = None
		self._shown = False
		self._imageViewers = {'gallery':None, 'note':None, 'explorer': None}
		self.pasteBuffer = {}

		# DEPRECATED
		self.classes = classes or {}

		# Stores child windows that have been opened.
		# Todo 2015-05-13: How to store page and project specific things
		# Todo 2016-06-01: Yeah I'm gonna deprecate this
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH = []
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT = {'task_history':[],
		                                                      'TaskStatus': [],
		                                                      'QTake': [],
		                                                      'sm_schedule_board':[],
		                                                      'exportMovieWindow': []}

		if load_entity:
			# not in use (I think)
			from qshot.sql.helpers import execute
			query = 'SELECT id, project_id, sequence_id, code from Shot WHERE id=%i' % load_entity[1]
			entity = execute(query, scoped_session=True)
			if entity:
				load_entity = entity[0]
				load_entity['entity_type'] = load_entity[0]

		# Popup info widget. This is stored all over the place app wide -
		# should just be stored with other open windows
		self.popup = None

		# CONFIG
		self.config_global = Config(self, clear_settings, APP=self.APP)
		self.config_global.error_log = error_log
		self.config_global.mainwindow_instance = self

		# INIT SUPER
		qtwindow.MainWindow.__init__(self, parent, **kwargs)

		# show tooltips when hovering, even if window doesnt have focus
		self.setAttribute(Qt.WA_AlwaysShowToolTips)

		if hasattr(self, 'DATABASE_ERROR'):
			return

		# window things
		self.setWindowTitle(self._windowTitle)

		if config_gui.SCHEME=='motif':
			self.setStyleSheet('font-weight:bold')

		# select what to show initially
		self.project = None
		self.projectname = ''
		if load_entity: # 2014-08-21 not finished
			self.set_project(CONFIG.default_projects['solan2'], set_page=False)
			self.pages.set_page(self.project, 'Shot',
			                    select_initial_entity=self._load_entity)
		else:
			self.set_project(set_page=False)
			self._set_initial_page()

		self._setup_database_error_callbacks()
		SPLASH.showMessage('QshotWindow: %s seconds' % round(time.time()-tm, 4))


	def setupUi(self, parent):
		self.__debug('')

		# make sure database connection works. This needs to be done here, because
		# this method is called as part of calling the QMainWindow.__init__,
		# and we can't show any error messsage before that has been done
		check_db = misc.test_database_connection(self)
		if not check_db:
			SPLASH.hide()
			self.DATABASE_ERROR = True
			return
		SPLASH.showMessage('Building GUI', True)

		# execute the auto generated Qt Designer UI file
		self.__debug('Execute ui file')

		import qshot.gui.header as header # avoid circular
		self.gui = header.Header(self, self.APP)
		self.gui.signal_command.connect(self._command_delegator)
		self.gui.setupUi(self)

		self.statusbar_contents = header.StatusBarContents(self, self.statusBar())

		self.setup_pages()
		self.gui.verticalLayout.addWidget(self.pages)
		self.gui.restartWarningWidget.hide()
		#-----------------------------------------------------------------------
		self.restoreWindowSettings()


	def setup_pages(self):
		self.pages = qshot.gui.main_pages.PageManager(self.gui.centralwidget, self.APP)

		self.pages.signal_data_loaded.connect(lambda *x:self.signal_data_loaded.emit(*x))

		if CONFIG.EMIT_INDEXES:
			self.pages.signal_view_selection_changed_INDEXES.connect(self.on_view_selection_changed_INDEXES)
			self.pages.signal_after_view_selection_changed_INDEXES.connect(self.on_after_selection_changed_INDEXES)
		if CONFIG.EMIT_DATA:
			self.pages.signal_view_selection_changed_DATA.connect(self.on_view_selection_changed_DATA)
			self.pages.signal_after_view_selection_changed_DATA.connect(self.on_after_selection_changed_DATA)
		if CONFIG.EMIT_VIEW:
			self.pages.signal_view_selection_changed_VIEW.connect(self.on_view_selection_changed_VIEW)
			self.pages.signal_after_view_selection_changed_VIEW.connect(self.on_after_selection_changed_VIEW)

		self.pages.signal_data_loaded.connect(self._afterLoad)
		self.pages.signal_view_doubleclicked.connect(lambda *x:self.signal_view_doubleclicked.emit(*x))

		self.pages.signal_go_to_project.connect(self.set_project)
		self.pages.signal_command.connect(self._command_delegator)

		# todo: get rid of signal_set_window_title
		self.pages.signal_set_window_title.connect(self.statusbar_contents.set_info)
##		self.pages.signal_set_url.connect(self.__set_url)
		self.pages.signal_set_dirty.connect(self.set_dirty)
		self.pages.set_pagebuttons_checkstate.connect(self.gui._set_pagebuttons_checkstate)
		self.pages.signal_show_message.connect(self.show_message2)
		self.pages.signal_show_info_popup.connect(self.show_info_popup)

		self.gui.previousButton.clicked.connect(lambda *x: self.pages.history_go(-1))
		self.gui.nextButton.clicked.connect(lambda *x: self.pages.history_go(1))

		if not CONFIG.DEMO:
			self.gui.url.hide()
####			self.gui.previousButton_2.clicked.connect(lambda *x: self.pages.history_go(-1))
####			self.gui.nextButton_2.clicked.connect(lambda *x: self.pages.history_go(1))
####			self.gui.previousButton.setIcon(qicons2.gui.transparent.getQIcon())
####			self.gui.nextButton.setIcon(qicons2.gui.transparent.getQIcon())
####			self.gui.previousButton_2.setIcon(qicons2.arrow.thin_left_12.getQIcon())
####			self.gui.nextButton_2.setIcon(qicons2.arrow.thin_right_12.getQIcon())

	def __build(self): pass


	def show(self):
		if hasattr(self, 'DATABASE_ERROR'):
			return
		if self._shown:
			# avoid multiple calls during startup
			return
		self.__debug('showing MainWindow')

##		tm = time.time()
##		# stylesheet errora
##		self.__debug('MainWindow.centralWidget.setStyleSheet')
##		self.centralWidget().setStyleSheet(CONFIG.look['stylesheets']['tooltip'])
##		self.__debug('call super show')
##		print 'MainWindow.centralWidget.setStyleSheet',round(time.time()-tm, 3)

		if hasattr(self.config_global, 'OVERRIDE_offset_window'):
			from random import randint
			self.move(self.pos().x() + randint(1, 200),
			          self.pos().y() + randint(1, 100))
			self.__debug('OVERRIDE_offset_window hack')
			#delattr(self.config_global, 'OVERRIDE_offset_window')
		self.showNormal()
		self._shown = True # deprecate?

		print 'Started Qshot in %s seconds' % round(time.time()-TOTAL_TIME,1)
		self._log.info('Started Qshot in %s seconds' % round(time.time()-TOTAL_TIME,1))
		print '-'*80

		if self.gui._note_count[1]:
			self.show_info_popup('You have %i unread notes'%self.gui._note_count[1], 9000)

		SPLASH.hide()

		# Repaint the window in order to show it before load starts.
		# QtGui.QApplication may cause crashing
		self.repaint()
		def on_window_shown():
			page = self.current_page()
			if hasattr(page, '_initialLoad'):
				# probably redundant; also called by EntityPage._after_page_selected()
				page._initialLoad()
				self.setCursor(Qt.ArrowCursor)
				page._initial_load_done = True

		self.signal_window_shown.connect(on_window_shown)

		self.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(3000, lambda: self.setCursor(Qt.ArrowCursor))
		self.signal_window_shown.emit()

		import qshot.gui.header as header # avoid circular
		header._setupRestartWarning(self)


	def restart(self):
		self.APP.restart()


	def __slots(self): pass

	def initSlots(self):
		#self.signals_slots = Connections(self)
		if hasattr(self, 'DATABASE_ERROR'):
			return
		self.__debug('QshotWindow > super')
		super(QshotWindow, self).initSlots()
		self.__debug('super > QshotWindow')

		for typ in ('Home', 'Project', 'MyTasks', 'User', 'Note', 'Assetfile',
		            'Overview', 'Asset', 'Sequence', 'Scene', 'Shot', 'Task', 'Version',
		            'Cut', 'Take', 'Movie', 'Playlist'):
			button = getattr(self.gui, 'pageLink_'+typ, None)
##			def set_page_w_project_fix(t):
##				project = self.project or self.config_global['initial_project']
##				self.pages.set_page(project, t)
##			if button:
##				button.clicked[bool].connect(lambda x, t=typ: set_page_w_project_fix(t))
			if button:
				shame._obfuscate_MainWindow_initSlots_setPage(self, typ, button)
##				callback = lambda x, t=typ: self.pages.set_page(self.project, t)
##				button.clicked[bool].connect(callback)

		self.gui.projectMenu.project_menu_changed.connect(self.set_project)


		def _toggle_project(*x):
			self.__debug('')
			default = CONFIG.default_projects['solan3']
			alternate = CONFIG.default_projects['kutoppen']
			if self.project['code'] not in (default['code'],alternate['code']):
				self.set_project(default)
			elif self.projectname==alternate['code']:
				self.set_project(default)
			else:
				self.set_project(alternate)
		self.gui.logoButton.clicked[bool].connect(_toggle_project)
		self.gui.logoButton.setStyleSheet('background-color: transparent')

		self._setupHotkeys()

		# signals connected and received from children. Decrepating
		self._sig_rcv_show_info_popup.connect(self.show_info_popup)
		self._sig_rcv_hide_info_popup.connect(self.hide_info_popup)


	def _hideThings(self):
		# Bug: self.parts_of_gui_hidden is an app-wide setting; should be page specific
		page_layout = self.current_page().page_layout
		showhide = not self.parts_of_gui_hidden

		for name in ('_splitter_center__bottom_frame', '_widget_right'):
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

		font = QtGui.qApp.font();
		size = font.pixelSize()
		if not x:
			if cnf.fontSize:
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
			page = self.current_page()
			if hasattr(page, 'set_focus_searchfield'):
				page.set_focus_searchfield()

		def open_dir(*x):
			page = self.current_page()
			if hasattr(page, 'cmd_open_dir'):
				page.cmd_open_dir()

		def hotkey_pressed(key):
			# pass on to current page
			page = self.current_page()
			if hasattr(page, '_on_hotkey_pressed'):
				page._on_hotkey_pressed(key)

		def escPressed(*x):
			print 'escPressed'
			if self.gui.launcher and self.gui.launcher.isVisible():
				self.gui.launcher.hide()
			for k in ('gallery','note','explorer'):
				imgViewer = self._imageViewers[k]
				if imgViewer and imgViewer.isVisible():
					imgViewer._restoreMainWindow()
			else:
				hotkey_pressed('esc')

		def enterPressed(*x):
			for k in ('gallery','note','explorer'):
				imgViewer = self._imageViewers[k]
				if imgViewer and imgViewer.isVisible():
					imgViewer.toggleFullscreen()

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

		    ('Alt+Left',  lambda: self.pages.history_go(-1), 'Go to previous page'),
		    ('Alt+Right', lambda: self.pages.history_go(1), 'Go to previous page'),

		    ('-','-','-'),
		    #('F',          seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    ('Ctrl+F',     seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    #('Q',          seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    #('O',          open_dir, 'Open folder'),
		    ('Ctrl+O',     open_dir, 'Open folder'),
		    ('-','-','-'),

##		    ('Alt+1',      lambda: self.current_page().set_step(1), 'Select first pipeline step in step menu'),
##		    ('Alt+2',      lambda: self.current_page().set_step(2), 'Select second pipeline step in step menu'),
##		    ('Alt+3',      lambda: self.current_page().set_step(3), 'Select third pipeline step in step menu'),
##		    ('-','-','-'),

		    ('Alt+A',      lambda: self.pages.set_page(self.project, 'Asset'),    'Go to Asset page'),
		    ('Alt+Q',      lambda: self.pages.set_page(self.project, 'Sequence'), 'Go to Sequence page'),
		    ('Alt+S',      lambda: self.pages.set_page(self.project, 'Shot'),     'Go to Shot page'),
		    ('Alt+T',      lambda: self.pages.set_page(self.project, 'Task'),     'Go to Task page'),
		    ('Alt+N',      lambda: self.pages.set_page(self.project, 'Note'),     'Go to Note page'),
		    ('Alt+E',      lambda: self.pages.set_page(self.project, 'Version'),  'Go to Version page'),
		    ('Alt+K',      lambda: self.pages.set_page(self.project, 'Take'),     'Go to Take page'),
		    ('Alt+G',      lambda: self.pages.set_page(self.project, 'Assetfile'),'Go to Gallery page'),
		    ('-','-','-'),

		    #('F1',         self.show_help, 'Show Help'),
		    ('F5',         self.reload_page, 'Reload'),
		    ('Ctrl-R',     self.reload_page, 'Reload'),
		    ('-','-','-'),

		    ('Esc', escPressed, 'Hide Qtray, disable custom filter or deselect all rows'),
		    ('Enter', enterPressed, 'adfasdfasdf'),
		    #('Ctrl+Backspace',  lambda: self.__debug('CLEAR_LOGVIEW!'), 'Debug stuff'),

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

##		    ('Ctrl+C', lambda: self.APP.execute_command('copy_link'), 'Copy Link'),
##		    ('Ctrl+V', lambda: self.APP.execute_command('paste_link'), 'Paste Link')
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
			if hotkey=='-' or callback is None:
				continue
			action = QtGui.QAction(self)
			action.setShortcut(hotkey)
			action.triggered.connect(callback)
			self.addAction(action)

		def set_thumbnail_size(sz):
			self.__debug('set_thumbnail_size %i'%sz)
			self.current_page()._set_thumbnail_size(sz)

	def _afterLoad(self, data):
		self.__debug('Main emit signal_data_loaded')
		self.signal_data_loaded.emit(data)
		self.statusbar_contents.set_info('', self.current_page())

##	def mousePressEvent(self, event): # doesnt work with Qlaunch hiding
##		super(QshotWindow, self).mousePressEvent(event)
##		if self.gui.launcher and self.gui.launcher.isVisible():
##			self.gui.launcher.hide()

	def __pages(self):
		pass


	def set_project(self, project=None, set_page=True):
		self.__debug('')
##		self.statusbar_contents.set_info('', 'set_project')
		if project:
			self.__debug('project is '+project['code'])
		else:
			project = self.project or self.config_global['initial_project']
			self.__debug('project:'+project['code'])

		project = qshot.hooks.before_set_project(project)

		self.projectname = project['code']
		self.project = project

		self.gui._update_projectbutton(project)
		self.gui.show_takes(project['technique']=='Stop Motion'\
		                    or project['code']=='knerten4')

		if set_page:
			#self.__debug('call self.pages.set_page(%s, %s)' % (project['code'], current_page.page_type))
			current_page = self.current_page()

			if current_page is None:
				self.__debug('')
				print('ERROR: current_page not set; can\'t set project')
				return
			if current_page.page_type in ('User', 'Render', 'Machines'):
				self.__debug('')
				pass # single page (use setting)
			elif current_page.page_type in ('Project', 'Task', 'MyTasks',
			                                'Note', 'User', 'Help', 'Ticket'):
				self.__debug('')
				self.pages.set_page(project, 'Overview')
			else:
				self.__debug('')
				self.pages.set_page(project, current_page.page_type)

		if hasattr(self, 'url_field'):
			self.url_field.setText('p=%s'%project['id'])

		self.signal_project_changed.emit(project)
	setProject = set_project

	def set_page(self, project, page_type, set_project=False,
	             clear=False, processEvents=None,
	             after_switch_args=None):
		#self.gui.set_link_visibility(projectname)
		page = self.pages.set_page(project, page_type,
		                           clear=clear, processEvents=processEvents,
		                           after_switch_args = after_switch_args)
		if set_project:
			self.set_project(project, set_page=False)
		return page

	def set_page2(self, project, page_type, set_project=True):
		if isinstance(project, basestring):
			raise TypeError('project')
		if set_project:
			self.set_project(project, set_page=False)
		#self.gui.set_link_visibility(projectname)
		self.pages.set_page(project, page_type)

	def setPage(self, page_type, project=None, setProject=True,
	            after_switch_args=None):
		"""Now, THIS is the way to do it"""
		project = project or self.project
		if isinstance(project, basestring):
			project = CONFIG.default_projects[project]
		if setProject: # todo 2015-04-09: Check if this resets already set project
			self.set_project(project, set_page=False)
		return self.pages.setPage(project, page_type, after_switch_args)


	def current_page(self):
		return self.pages.current_page()
	currentPage = current_page
	def page(self):
		return self.pages.current_page()

	def reload_page(self):
		self.current_page().GRID.reload()
	reloadPage = reload_page

	def set_dirty(self, args):
		"""This is only used right now to update the sequence page when the user
		selects a sequence thumbnail in the shot page. Quick hack that ought to be
		implemented in a much better way"""
		page = self.pages.pages[args['page_type']].get(args['projectname'])
		if page:
			page.reloadGrid(caller='set_dirty', busyCursor=False)

	def _set_initial_page(self):
		# add the initial page
		initial_page = self.config_global.get('initial_page')
##		if self.gui._note_count[1]:
##			if initial_page!='Help':
##				initial_page = 'Note'
##			#self.show_info_popup('You have %i unread notes'%self.gui._note_count[1], 10)
		if 'rv' in sys.executable:
			initial_page = 'Shot'
		else:# or  # default initial page> move
			if 'maya' in sys.executable and not initial_page:
				# maya silliness: default value isnt used
				initial_page = 'Project'
			if initial_page=='Task':
				initial_page = 'MyTasks' # hahaha

		if initial_page=='emptyWidget':
			initial_page = 'Help'
		self.__debug('set initial page: %s' % initial_page)
		self.pages.set_page(self.project, initial_page)

	#---------------------------------------------------------------------------

	def __save_restore_setting(self):
		pass


	def showEvent(self, event):
		super(QshotWindow, self).showEvent(event)
		if not self._shown:
			# silly hack shit
			width, height = self.width(), self.height()
			self.resize(width, height-1)
			qshot._update_session_info('result', 'started')
			qshot.startup.check_drive_mapping(self)


	def closeEvent(self, event):
		self.__debug('')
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
			self.APP.shutdown()
			event.accept()
			qshot._update_session_info('result', 'closed')
			if 'profile' not in sys.argv and 'coverage' not in sys.argv:
				sys.exit(0)


	@qshot.catch_errors
	def settingsWrite(self):
		'''Overrides ``qshot.qt.window.MainWindow.settingsWrite()``. QSettings are handled
		by ``Config``'''
		self.config_global.save()
		self.APP.save_preferences()


	@qshot.catch_errors
	def restore_settings(self):
		self.__debug('')
		self.config_global.restore()
		QtGui.QMessageBox.information(self.gui.centralwidget,
		                              'Restored defaults',
		                              'Restart Qshot to see changes',
		                              QtGui.QMessageBox.Ok)


	@qshot.catch_errors
	def restoreWindowSettings(self):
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


	#---------------------------------------------------------------------------
	def __show_stuff(self):
		pass


	def show_info_popup(self, message, timeout=4000, underMouse=False,
	                    point=None):
		self.__debug('')
		if timeout<100:
			print 'timeout is in microseconds, you monkey'
		import qshot.qt.gpl.message as pop

		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		if underMouse or point is not None: # Qpoint evaluates to None
			popup = pop.PopupMessageWidget(self)
			popup.showMessage(message, timeout=timeout)
			if point is not None:
				point = self.mapFromGlobal(point)
				popup.updatePosition(point=point)
			else:
				popup.updatePosition(underMouse=True)
			return popup

		else:
			parent = self.gui.top_navBar_scrollAreaWidgetContents#.centralWidget()
			if not self.popup:
				self.popup = pop.PopupMessageWidget(parent)

			self.popup.showMessage(message, timeout=timeout)
			left_pos = (parent.width()/2) - (self.popup.width()/2)
			self.popup.updatePosition(QtCore.QPoint(left_pos, 10))

		return self.popup

	def hide_info_popup(self):
		if self.popup:
			self.popup.hide()

	def show_message2(self, what, title, message):
		messageBox = QtGui.QMessageBox.information
		if what=='warning':
			messageBox = QtGui.QMessageBox.warning
		if what in ('error', 'critical'):
			messageBox = QtGui.QMessageBox.critical

		messageBox(self.gui.centralwidget, title,  message,
		           QtGui.QMessageBox.Ok)


	def show_message(self, title, message):
		self.__debug('')
		QtGui.QMessageBox.information(self.gui.centralwidget, title,  message,
		                              QtGui.QMessageBox.Ok)

	def show_error(self, title, message):
		self.__debug('')
		QtGui.QMessageBox.critical(self.gui.centralwidget, title,  message,
		                           QtGui.QMessageBox.Ok)


	def show_question(self, title, message):
		self.__debug('')
		reply = QtGui.QMessageBox.question(self.gui.centralwidget,
		                        title, message,
		                        QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		                        QtGui.QMessageBox.No)
		return reply==QtGui.QMessageBox.Yes


	def show_help(self, *x):
		self.__debug('')
		html = '<b>HotKeys:</b><br><table>'
		for hotkey, x, text in self._hotkeyActions:
			if hotkey=='-':
				html += '</table><hr color=grey><table>'
			else:
				html += '<tr><td width=100>%s</td><td>%s</td></tr>' % (hotkey, text)
		html += '</table>'
		self.textWindow('Help', html, font='')

	def on_view_selection_changed_VIEW(self, page, view, selected):
		self.__debug('on_view_selection_changed_VIEW()')
		self.statusbar_contents.set_info('', page)

	def on_after_selection_changed_VIEW(self, page, view, selected):
		self

	def on_view_selection_changed_DATA(self, page, view, selected):
		"""Called when Controller.signal_selectionChanged_DATA is emitted.
		Calls ``self.statusbar_contents()`` to set the statusbar text.

		The same signal is picked up by EntityPage._on_grid_selection_changed_DATA"""
		self.__debug('on_view_selection_changed()')
		self.statusbar_contents.set_info('', page) #

	def on_after_selection_changed_DATA(self, page, view, selected):
		self

	def on_view_selection_changed_INDEXES(self, page, view, selected):
		self.__debug('on_view_selection_changed_INDEXES()')
		self.statusbar_contents.set_info('', page) #

	def on_after_selection_changed_INDEXES(self, page, view, selected):
		self

	#---------------------------------------------------------------------------

	def __commands(self):
		pass

	def cmd_play(self, slected_only=False, **kwargs):
		self.__debug('')
		page = self.current_page()
		if self.APP._beta['use_view_under_mouse']:
			viewUnderMouse = page.CONTROLLER.viewUnderMouse()
			viewUnderMouse.signal_command.emit('play', {'slectedOnly':slected_only})
		else:
			if hasattr(page, 'cmd_play'):
				page.cmd_play(slected_only, **kwargs)
			else:
				print '%s pages do not support playback'%page.page_type


	def _command_delegator(self, what, args):
		self.__debug(what)
		if what == 'show_qtake':
			import qshot.entities.take.page.take_actions as take_actions
			reload(take_actions)
			gui = take_actions.show_qtake_ONE_AND_ONLY(self, **args)
			import weakref
			self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT['QTake'].append(weakref.proxy(gui))

		elif what in ('after_take_edited',
		              'after_shoot_finished','after_shoot_approved'):
			import qshot.scratch
##			if 'qshot-dev' in __file__:
##				reload(qshot.scratch)
			qshot.scratch.after_shoot_finished(self)

		elif what  in ('jump_to', 'jump_to2'):
			if self.current_page().page_type == 'Shot':
				page = self.current_page()
			else:
				page = self.set_page(self.project, 'Shot',
					                 set_project = True,
					                 processEvents = False,
					                 clear = True,
				                     after_switch_args = {'cancel_initial_load': True})

			if what=='jump_to':
				seqs = [q for q in args['sequences']]
				page.sidebar.clear()
				page.sidebar.accordions['seqlist'].setShowClearButton(True, repaint=True)

				page.sidebar.boxes['seqlist'].content.select_items(seqs)
				page.load(caller='jump_to')
				if args.get('shot_ids'):
					page.CONTROLLER.viewManager.selectRowsById(args['shot_ids'],
						                                       emit_selection_changed = True,
						                                       highlight = 1000,
						                                       highlightColor = (56,132,54))
					modelIndexes = page.CONTROLLER.VIEW.getSelectedIndexes()
			else:
				ids = 'id:%s' % ','.join(map(str, args['shot_ids']))
				page.setCustomSearch(ids)

			QtGui.QApplication.processEvents()

		elif what in ('popupMessage', 'show_info_popup'):
			self.show_info_popup(**args)

		elif what == 'TaskStatuSelectionChanged': # @2qr2-1
			entity_type, projectname, steps_statuses = args
			page = self.current_page()
			if page.page_type == entity_type and page.projectname==projectname\
			   and entity_type=='Shot':
				page.sidebar._change_task_status2(steps_statuses)
			elif page.page_type=='Task':
				scrath.taskWindow_loadTasks(page, entity_type, projectname, steps_statuses)

		elif what=='page_selected':
			page = self.current_page()
			projectname = ''
			if page not in ('Project','Task','Note','People'):
				projectname = self.project['name']
			if 'qshot-dev' in __file__:
				try:
					self.setWindowTitle('Qshot %s - %s %ss' \
						                % (qshot.__version_string__.replace('_', ' '),
						                   projectname, self.current_page().page_type))
				except:
					pass # wtf UnboundLocalError
			self.settingsWrite()

		elif what == 'setFontSize':
			self.setFontSize(args)

		elif what in ('export_entity_gallery_webpage', 'export_entitylist_webpage'):
			page = self.page()
			entities = page.ENTITY_LIST2
			import qshot.commands
			qshot.commands.export_webpage(what, entities)

		elif what == 'export_excel':
			page = self.page()
			controller = page.CONTROLLER
			headers, data, x = controller.copyData(setClipboard=False)

			import qshot.commands
			def callback(x):
				print x
			qshot.commands.export_excel(what, headers, data, callback)

		else:
			self.APP.execute_command(what, args)


##	def copyLink(self, secretArgument, **kwargs):
##		if secretArgument!=2309309:
##			raise Exception('Not supposed to happen')
##		import qshot.scratch
##		reload(qshot.scratch)
##		page = self.page()
##		try:
##			entities = page.get_selected_entities(quiet=True)
##		except:
##			entities = []
##		if not entities:
##			self.show_message2('warning', 'Error', 'Nothing Selected')
##			return
##		return qshot.scratch.copyLink(self, entities, **kwargs)
##
##	def pasteLink(self, secretArgument):
##		if secretArgument!=2309309:
##			raise Exception('Not supposed to happen')
##		import qshot.scratch
##		reload(qshot.scratch)
##		return qshot.scratch.pasteLink(self)


	def _setup_database_error_callbacks(self):
		def exception_callback_hack(what, err):
			misc.show_database_error(self, what, err)
		import qshot.sql.base as b
		b.EXCEPTION_CALLBACK = exception_callback_hack

	def _debug_info(self):
		return self.page()._debug_info()


##	def eventFilter(self, e):
##		if (e.type() == QtCore.QEvent.KeyPress):
##			if (e.matches(QtGui.QKeySequence.Paste)):
##				print 'PASTE', QtGui.QApplication.clipboard().text()
##				return True
##		return QtGui.QMainWindow.eventFilter(obj, e)







_INSTANCE = None
def main(*args, **kwargs):
	qshot._save_session_info()

	args = list(args)
	args.append('load:Shot/21716')
	load_entity = []

##	for a in args:
##		if a.startswith('load:'):
##			load_entity = a.split('load:')[1].split('/')
##			load_entity = load_entity[0], int(load_entity[1])
	global _INSTANCE
	if 'maya' in sys.executable.lower():
		if _INSTANCE:
			_INSTANCE.show()
		else:
			import weakref
			gui = QshotWindow.launch(dark=True,
			                         sysexit = 'cProfile' not in args,
			                         clear_settings='clear_settings' in args)
			_INSTANCE = weakref.proxy(gui)
	else:
		gui = QshotWindow.launch(dark=True,
		                         load_entity = load_entity,
		                         sysexit = 'cProfile' not in args,
		                         clear_settings='clear_settings' in args,
		                         **kwargs)
	return gui


if __name__=='__main__':
##	if 'profile' in sys.argv[1] or 'snake' in sys.argv[1]:
##		import cProfile
##		cProfile.run("main('cProfile')", filename=r"C:\qvisten_pipeline\qshot-dev\profile.txt")
##		os.system(r"C:\Python27\Scripts\runsnake.exe C:\qvisten_pipeline\qshot-dev\profile.txt")
##	else:
	if 'coverage' in sys.argv:
		from qshot import Path
		import coverage
		cov_dir = Path(__file__).parent / 'coverage/test_data'
		cov_dir.mkdir()
		cov_dir = str(cov_dir)
		cov = coverage.coverage()
		cov.start()

	main(*sys.argv)

	if 'coverage' in sys.argv:
		print 'Writing coverage report'
		cov.stop()
		cov.html_report(directory=cov_dir)
		print cov_dir
		Path(cov_dir).startfile()