# -*- coding: utf-

"""
import qCache.cache_viewer.lighters_tool_boc as l
test = l.Cache_master()
MERGE CHECK
C:\qvisten_pipeline\qshot-dev\qshot\entities\version\summary.py


QT ISSUES

rv official
NotesDemo
    self.setSizePolicy(QtGui.QSizePolicy.MinimumExpanding)
    TypeError: arguments did not match any overloaded call:
    QWidget.setSizePolicy(QSizePolicy): argument 1 has unexpected type 'Policy'
    QWidget.setSizePolicy(QSizePolicy.Policy, QSizePolicy.Policy): not enough arguments

"""
import os, sys, time
TOTAL_TIME = time.time()
print __file__ + '\n'

NOTE_COUNT_THREAD = True#'qshot-dev' not in __file__
# remember EntityList selection hack 38k39x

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

tm = time.time()
import qshot.loggers as _loggers
_logger = _loggers.register_logger(_loggers.get_logname(__file__))
_LOG = _logger.debug
#print 'TIME LOGGERS', round(time.time()-tm, 3)
# ------------------------------------------------------------------------------

_tm = time.time()
import qshot.sql.session as sess
print 'Connect to database:', round(time.time()-_tm, 3)
del(sess)

_tm = time.time()
import qshot
from qshot.gui.splashscreen import SPLASH

SPLASH.showMessage('Loading Scripts', True)
import qshot.config as CONFIG
SPLASH.showMessage('Loaded config', True)
import qshot.configg.gui as config_gui
SPLASH.showMessage('Loaded config_gui', True)
import qshot.ui.qshot_header_ui as qshot_ui
SPLASH.showMessage('Loaded ui', True)
from qshot.lib.qpath import Path
SPLASH.showMessage('Loaded qpath', True)
import qshot.qt.window as qtwindow
SPLASH.showMessage('Loaded qtwindow', True)
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
SPLASH.showMessage('Loaded qicons', True)
import qshot.gui.main_pages
SPLASH.showMessage('Loaded main_pages', True)
import qshot.gui.misc as misc
SPLASH.showMessage('Loaded misc', True)

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

print 'Main imports: %s sec' % round(time.time()-_tm, 3)

# ==============================================================================

# qvisten hack
_DEFAULT_PROJECTS = {
    'knutsen': {
        'code': 'knutsen',
        'id': 408,
        'name': 'Knutsen & Ludvigsen',
        'project_type': 'Feature Film',
        'technique': '3d',
        'hello238': '*^&^%(&%(&%*^%',
        'status': 'Active'},
    'solan2': {
        'code': 'solan2',
        'id': 409,
        'name': 'Solan og Ludvig 2',
        'technique': 'Stop Motion',
        'project_type': 'Feature Film',
        'hello238': '*^&^%(&%(&%*^%',
        'status': 'Active'},
    'big_buck_bunny': {
        'code': 'big_buck_bunny',
        'id': 98,
        'name': 'Big Buck Bunny',
        'technique': '3d',
        'project_type': 'Commercial',
        'hello238': '*^&^%(&%(&%*^%',
        'status': 'Test'}
}


extra_header_shit = False#os.getenv('USERNAME') in ('jo','joju')
NOTE_COUNT_THREAD = True
SOLAN_KNUTSEN_HEADERCOLOR = False# 'qshot-dev' in __file__
SHOW_RELOADBUTT = extra_header_shit
SHOW_RESTARTBUTT = True
SHOW_SAVEBUTT = extra_header_shit
SOLAN_KNUTSEN_HEADERCOLOR = False# 'qshot-dev' in __file__
SHOW_DB_WARNING = extra_header_shit

NO_CHROME = CONFIG.NO_CHROME
if any([x.lower() in sys.executable.lower() for x in ('maya','nuke','hiero', 'rv')]):
	NO_CHROME = False

# ==============================================================================

class QshotWindow(qtwindow.MainWindow):
	_app_id = ('qScripts','qShot_%s%s' \
	           % (qshot.__version__, ('', '_maya')['maya' in sys.executable]))

	windowIcon = qicons.film.clapper_blue

	__debug = register_logger(_LOGNAME+'.QshotWindow').debug
	__signal = register_logger(_LOGNAME+'.QshotWindow.signals').warn
	__error = register_logger(_LOGNAME+'.QshotWindow').error

	# Signals that are connected to and fired from children - ONLY used by the
	# Project page. Will be deprecated
	_sig_rcv_show_info_popup = QtCore.pyqtSignal(list, int)
	_sig_rcv_hide_info_popup = QtCore.pyqtSignal()

	signal_view_selection_changed       = QtCore.pyqtSignal(object, object, list)
	signal_after_view_selection_changed = QtCore.pyqtSignal(object, object, list)
	signal_view_doubleclicked = QtCore.pyqtSignal(object, object)
	signal_project_changed    = QtCore.pyqtSignal(dict) # emitted by self.set_project; not used anywhere
	signal_data_loaded        = QtCore.pyqtSignal(list)
	signal_window_shown       = QtCore.pyqtSignal()

	def __init__(self,
	             parent=None,
	             classes = None,
	             projectname='',
	             seqname='',
	             step='',
	             columns=None,
	             FUCK_YEAH = False,
	             no_chrome = NO_CHROME,
	             error_log = '',
	             clear_settings = False,
	             load_entity = None,
	             **kwargs):
		self.__debug('START')
		qshot.qt.set_windows_app_id('Qshot')

		# parts_of_gui_hidden - used by self._hideThings(); keeps track of whether gui elements have been temporarily hidden
		self.parts_of_gui_hidden = False

		self.DICT = self.__dict__
		tm = time.time()

		if not hasattr(QtGui.QApplication.instance(), 'dark'):
			QtGui.QApplication.instance().dark = True

		if kwargs:
			print 'QshotWindow kwargs:', kwargs

		QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, True) # don't animate combo dropdown
##		self.viewport().setAttribute(Qt.WA_AlwaysShowToolTips)

		self._hotkeyActions = None
		self.no_chrome = no_chrome
		self._unMaximisedSize = None
		self._shown = False

##		# DEPRECATED
##		self.classes = classes or {}

		# stores child windows that have been opened. Windows are saved is done
		# in multiple places; should only use this (I guess).
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH = []
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT = {'task_history':[],
		                                                      'sm_schedule_board':[]}

		if load_entity:
			# not in use (I think)
			from qshot.sql.helpers import execute
			query = 'SELECT id, project_id, sequence_id, code from Shot WHERE id=%i' % load_entity[1]
			entity = execute(query, scoped_session=True)
			if entity:
				load_entity = entity[0]
				load_entity['entity_type'] = load_entity[0]

		# Popup info widget. This is stored all over the place;
		# app wide should just be stored with other open windows
		self.popup = None

		# CONFIG
		self.config_global = Config(self, clear_settings)
		self.config_global.error_log = error_log
		self.config_global.mainwindow_instance = self
		self.config_global['app_id_REFACTOR_2015'] = qshot.__id__

		# INIT SUPER
		qtwindow.MainWindow.__init__(self, parent, **kwargs)
		if hasattr(self, 'DATABASE_ERROR'):
			return

		# window things
		self.setWindowTitle('Qshot %s' % qshot.__detailed_version__.replace('_', ' '))

		if CONFIG.look['colors']['MainWindow']:
			self.setStyleSheet(CONFIG.look['colors']['MainWindow'])

		if config_gui.SCHEME=='motif':
			self.setStyleSheet('font-weight:bold')

		# select what to show initially
		self.project = None
		self.projectname = ''
		if load_entity: # 2014-08-21 not finished
			self.set_project(_DEFAULT_PROJECTS['solan2'], set_page=False)
			self.pages.set_page(self.project, 'Shot',
			                    select_initial_entity=self._load_entity)
		else:
			self.set_project(set_page=False)
			self._set_initial_page()

		self._setup_database_error_callbacks()
		SPLASH.showMessage('QshotWindow: %s seconds' % round(time.time()-tm, 4))


	def set_url(self, **kwargs):
		# Test of page specific urls. Not in Use
		if not CONFIG.DEMO:
			return
		import qshot.gui.scratch as scrath
		scrath.set_url(self, **kwargs)

	def keyPressEvent(self, event):
		if event.key() == QtCore.Qt.Key_Meta:
			print 'META'
		if event.key() == QtCore.Qt.Key_Left:
			print 'LEFT'
		return super(QshotWindow, self).keyPressEvent(event)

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
		self.gui = Header(self, self.no_chrome)
		self.gui.setupUi(self)

		self.statusbar_contents = StatusBarContents(self, self.statusBar())

		self.setup_pages()
		self.gui.verticalLayout.addWidget(self.pages)

		#-----------------------------------------------------------------------
		self.restoreWindowSettings()
		# ----------------------------------------------------------------------+

		if self.no_chrome:
			self.setFrameless()


	def paintEvent(self, event):
		'''Draw border around window if no chrome'''
		# hasnt this been moved to qt.window.MainWindow?

		super(QshotWindow, self).paintEvent(event)
		if self.no_chrome:
			rect = self.rect()
			x,y,w,h,l,r = rect.x(), rect.y(), rect.width(), rect.height(), \
				rect.left(), rect.right()
			painter = QtGui.QPainter()

			painter.begin(self)

			border_color = [(30,30,30),(130,130,130)][config_gui.SCHEME=='light']
			pen = QtGui.QPen(QtGui.QColor(*border_color))
			pen.setWidth(1)
			painter.setPen(pen)

			painter.drawLine(x, y, x, h) # left
			painter.drawLine(w-1, y, w-1, h) # right
			painter.drawLine(x, h-1, w, h-1) # bottom

			painter.save()
			painter.restore()


	def setup_pages(self):
		self.pages = qshot.gui.main_pages.PageManager(self.gui.centralwidget,
	                                            config_global = self.config_global,
		                                        app_id = self._app_id)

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

		self.pages.signal_data_loaded.connect(self._on_data_loaded)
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
		self.__debug('')
		if hasattr(self, 'DATABASE_ERROR'):
			return
		if self._shown:
			# avoid multiple calls during startup
			return
		# stylesheet errora
		self.centralWidget().setStyleSheet(CONFIG.look['stylesheets']['tooltip'])
		self.__debug('call super show')

		if hasattr(self.config_global, 'OVERRIDE_offset_window'):
			from random import randint
			self.move(self.pos().x() + randint(1, 200),
			          self.pos().y() + randint(1, 100))
			#delattr(self.config_global, 'OVERRIDE_offset_window')

		self.showNormal()
		self._shown = True # deprecate?

		print 'Started qShot in %s seconds' % round(time.time()-TOTAL_TIME,1)
		print '-'*80

		if self.gui._note_count[1]:
			self.show_info_popup('You have %i unread notes'%self.gui._note_count[1], 9000)

		SPLASH.hide()

		# Repaint the window in order to show it before load starts.
		# QtGui.QApplication may cause crashing
		self.repaint()
		def on_window_shown():
			page = self.current_page()
			if hasattr(page, '_initial_load'):
				# probably redundant; also called by EntityPage._after_page_selected()
				page._initial_load()
				self.setCursor(Qt.ArrowCursor)
				page._initial_load_done = True
		self.signal_window_shown.connect(on_window_shown)
		self.setCursor(Qt.BusyCursor)
		QtCore.QTimer.singleShot(3000, lambda: self.setCursor(Qt.ArrowCursor))
		self.signal_window_shown.emit()


	def __slots(self): pass

	def initSlots(self):
		if hasattr(self, 'DATABASE_ERROR'):
			return
		self.__debug('QshotWindow > super')
		super(QshotWindow, self).initSlots()
		self.__debug('super > QshotWindow')

		for typ in ('Home', 'Project', 'MyTasks', 'User', 'Note', 'Assetfile',
		            'Overview', 'Asset', 'Sequence', 'Scene', 'Shot', 'Task', 'Version',
		            'Cut', 'Take', 'Movie'):
			button = getattr(self.gui, 'pageLink_'+typ, None)
##			def set_page_w_project_fix(t):
##				project = self.project or self.config_global['initial_project']
##				self.pages.set_page(project, t)
##			if button:
##				button.clicked[bool].connect(lambda x, t=typ: set_page_w_project_fix(t))
			if button:
				callback = lambda x, t=typ: self.pages.set_page(self.project, t)
				button.clicked[bool].connect(callback)

		self.gui.projectMenu.project_menu_changed.connect(self.set_project)


		def _toggle_project(*x):
			knutsen = _DEFAULT_PROJECTS['knutsen']
			solan2 = _DEFAULT_PROJECTS['solan2']
			if self.project['code'] not in ('solan2','knutsen'):
				self.set_project(knutsen)
			elif self.projectname=='solan2':
				self.set_project(knutsen)
			else:
				self.set_project(solan2)
		self.gui.logoButton.clicked[bool].connect(_toggle_project)
		self.gui.logoButton.setStyleSheet('background-color: transparent')

		self._setupHotkeys()

		# signals connected and received from children. Decrepating
		self._sig_rcv_show_info_popup.connect(self.show_info_popup)
		self._sig_rcv_hide_info_popup.connect(self.hide_info_popup)


	def _hideThings(self):
		# Bug: self.parts_of_gui_hidden is an app wide setting; should be page specific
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
			self.current_page()._on_hotkey_pressed(key)

		def escPressed(*x):
			if self.gui.launcher and self.gui.launcher.isVisible():
				self.gui.launcher.hide()
			else:
				hotkey_pressed('esc')

		def clear_grid_selection():
			self.current_page().GRID.CONTROLLER.clearSelection(True)


		self._hotkeyActions = [
		    ('Ctrl+Space', lambda: self.cmd_play(),     'Play all in Rv'),
		    ('Space',      lambda: self.cmd_play(True), 'Play selected in Rv'),

		    ('`',      lambda: self._hideThings(),   'Only show shit'),
		    ('|',      lambda: self._hideThings(),   'Only show shit'), # same as ` on Norwegian keyboards

		    #('Ctrl+Left',  lambda: self.pages.history_go(-1)(), 'Go to previous sequence (left arrow button)'),
		    #('Ctrl+Right', lambda: self.current_page().set_sequence_next(), 'Go to next sequence (right arrow button)'),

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
		    ('Alt+V',      lambda: self.pages.set_page(self.project, 'Version'),  'Go to Version page'),
		    ('Alt+K',      lambda: self.pages.set_page(self.project, 'Take'),     'Go to Take page'),
		    ('Alt+G',      lambda: self.pages.set_page(self.project, 'Assetfile'),'Go to Gallery page'),
		    ('-','-','-'),

		    #('F1',         self.show_help, 'Show Help'),
		    ('F5',         self.reload_page, 'Reload'),
		    ('Ctrl-R',     self.reload_page, 'Reload'),
		    ('-','-','-'),

		    ('Esc', escPressed, 'Hide Qtray, disable custom filter or deselect all rows'),
		    #('Ctrl+Backspace',  lambda: self.__debug('CLEAR_LOGVIEW!'), 'Debug stuff'),

		    ('Backspace', lambda: hotkey_pressed('Backspace'), 'xxx'),
		    ('Ctrl+Backspace', lambda: hotkey_pressed('Ctrl+Backspace'), 'xxxx'),

		    ('Ctrl+S',     lambda: hotkey_pressed('Ctrl+S'), 'Save Note'),
		    ('Ctrl+N',     lambda: hotkey_pressed('Ctrl+N'), 'Create Note'),
		    ('Ctrl+R',     lambda: hotkey_pressed('Ctrl+R'), 'Reply to Note'),
		    #('Ctrl+D',     lambda: hotkey_pressed('Ctrl+D'), ''),
		    ('Ctrl+E',     lambda: hotkey_pressed('Ctrl+E'), 'Export Quicktime'),
		    ('Ctrl+Alt+E', lambda: hotkey_pressed('Ctrl+Alt+E'), ''),
		]
		if CONFIG.TAB_NAVIGATION:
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

	def _on_data_loaded(self, data):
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

		self.projectname = project['code']
		self.project = project

		self.gui._update_projectbutton(project)
		self.gui.show_takes(project['code'] in config_gui.projects['has_takes'])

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

		if self.projectname=='solan':
			self.gui.pageLink_Take.show()
			self.gui.pageLinkSep_Take.show()

		self.signal_project_changed.emit(project)

	def set_page(self, project, page_type, set_project=False,
	             clear=False, processEvents=None,
	             after_switch_args=None):
		#self.gui.set_link_visibility(projectname)
		page = self.pages.set_page(project, page_type,
		                           clear=clear, processEvents=processEvents,
		                           after_switch_args = after_switch_args)
		if set_project:
			self.set_project()
		return page

	def set_page2(self, project, page_type, set_project=True):
		if isinstance(project, basestring):
			raise TypeError('project')
		if set_project:
			self.set_project(project, set_page=False)
		#self.gui.set_link_visibility(projectname)
		self.pages.set_page(project, page_type)

	def current_page(self):
		return self.pages.current_page()
	def page(self):
		return self.pages.current_page()

	def reload_page(self):
		self.current_page().GRID.reload()

	def set_dirty(self, args):
		"""This is only used right now to update the sequence page when the user
		selects a sequence thumbnail in the shot page. Quick hack that ought to be
		implemented in a much better way"""
		page = self.pages.pages[args['page_type']].get(args['projectname'])
		if page:
			page.GRID.reload('set_dirty', busyCursor=False)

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
		# silly hack shit
		width, height = self.width(), self.height()
		self.resize(width, height-1)
		qshot._update_session_info('result', 'started')


	def closeEvent(self, event):
		self.__debug('')
		self.settingsWrite()
		if 'maya' in sys.executable.lower():
			event.ignore()
			self.hide()
		else:
			event.accept()
			qshot._update_session_info('result', 'closed')
			sys.exit(0)


	def toggleMaximize(self, restorePosition=True):
		"""Maximize window; taking Windows taskbar into account."""
		# TODO: move to qt.window
		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(self.gui.widget)
		availableGeometry = desktop.availableGeometry(self.gui.widget)

		if self._unMaximisedSize:
			siz = self._unMaximisedSize
			self.resize(siz[0], siz[1])
			if restorePosition:
				self.move(siz[2], siz[3])
			self._unMaximisedSize = None
		else:
			self._unMaximisedSize = self.width(), self.height(), self.x(), self.y()
			self.resize(availableGeometry.width(), availableGeometry.height())
			self.move(geometry.x(), geometry.y())


	def setHalfBitch(self, corner):
		import qshot.scratch
		reload(qshot.scratch)
		qshot.scratch.setHalfBitch(self, corner)


	def settingsWrite(self):
		'''Overrides ``qshot.qt.window.MainWindow.settingsWrite()``. QSettings are handled
		by ``Config``'''
		self.config_global.save()


	def restore_settings(self):
		self.__debug('')
		self.config_global.restore()
		QtGui.QMessageBox.information(self.gui.centralwidget,
		                              'Restored defaults',
		                              'Restart Qshot to see changes',
		                              QtGui.QMessageBox.Ok)


	def restoreWindowSettings(self):
		cnf = self.config_global['main_window']
		if cnf.get('geometry'):
			self.restoreGeometry(cnf['geometry'])
		if cnf.get('state'):
			self.restoreState(cnf['state'], 1)
		else:
			self.resize(1300, 1000)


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

		if underMouse or point:
			popup = pop.PopupMessageWidget(self)
			popup.showMessage(message, timeout=timeout)
			if point:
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
		self.statusbar_contents.set_info('', page) #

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


	def cmd_play(self, slected_only=False):
		self.__debug('')
		page = self.current_page()
		if CONFIG.use_view_under_mouse:
			viewUnderMouse = page.CONTROLLER.viewUnderMouse()
			viewUnderMouse.signal_command.emit('play', {'slectedOnly':slected_only})
		else:
			if hasattr(page, 'cmd_play'):
				page.cmd_play(slected_only)
			else:
				print '%s pages do not support playback'%page.page_type


	def _command_delegator(self, what, args):
		self.__debug(what)
		if what == 'show_qtake':
			import qshot.entities.take.page.take_actions as take_actions
			reload(take_actions)
			gui = take_actions.show_qtake_ONE_AND_ONLY(self, **args)
			import weakref
			self.CHILD_WINDOWS_this_is_it_FUCK_YEAH.append(weakref.proxy(gui))

		elif what in ('after_take_edited',
		              'after_shoot_finished','after_shoot_approved'):
			import qshot.scratch
##			if 'qshot-dev' in __file__:
##				reload(qshot.scratch)
			qshot.scratch.after_shoot_finished(self)

##		elif what == 'after_shoot_approved':
##			import qshot.scratch
##			reload(qshot.scratch)
##			qshot.scratch.approve_shoot(self, args)
		elif what=='loadScheduleBoardClickBitch':
			#self._loadScheduleBoardClickBitch(args)
			shot = args['shot']
			aaargs = {'sequences': [shot.seqname],
			          'shot_ids': [shot.id]}
			self._command_delegator('jump_to', aaargs)
			return


		elif what == 'jump_to':
			if self.current_page().page_type == 'Shot':
				page = self.current_page()
			else:
				page = self.set_page(self.project, 'Shot',
					                 set_project = True,
					                 processEvents = False,
					                 clear = True,
				                     after_switch_args = {'cancel_initial_load': True})

			seqs = [q for q in args['sequences']]
			page.sidebar.clear()
			page.sidebar.accordions['seqlist'].setShowClearButton(True, repaint=True)

			page.sidebar.boxes['seqlist'].content.select_items(seqs)
			page.load(_caller='jump_to')
			if args.get('shot_ids'):
				page.CONTROLLER.viewManager.selectRowsById(args['shot_ids'],
				                                           emit_selection_changed = True,
				                                           highlight = 1000,
				                                           highlightColor = (56,132,54))
				modelIndexes = page.CONTROLLER.VIEW.getSelectedIndexes()

			QtGui.QApplication.processEvents()

		elif what in ('popupMessage', 'show_info_popup'):
			self.show_info_popup(**args)

		elif what == 'TaskStatuSelectionChanged': # @2qr21
			entity_type, projectname, steps_statuses = args
			page = self.current_page()
			if page.page_type == entity_type and page.projectname==projectname\
			   and entity_type=='Shot':
				page.sidebar._change_task_status2(steps_statuses)

		elif what=='page_selected':
			page = self.current_page()
			projectname = ''
			if page not in ('Project','Task','Note','People'):
				projectname = self.project['name']
			import qshot
			self.setWindowTitle('Qshot %s - %s %ss' \
			                    % (qshot.__version_string__.replace('_', ' '),
			                       projectname, self.current_page().page_type))
			self.settingsWrite()


	def _setup_database_error_callbacks(self):
		def exception_callback_hack(what, err):
			misc.show_database_error(self, what, err)
		import qshot.sql.base as b
		b.EXCEPTION_CALLBACK = exception_callback_hack


from qshot.lib.dicts import DictMixin
import qshot.qgrid.config as qgrid_config
class Config(DictMixin):
	__shared_state = {}
	__debug = register_logger(_LOGNAME+'.Config').debug

	_defaults = {
        'initial_page':  CONFIG.default_page,
	    'initial_project': CONFIG.default_project,
	    #'fast_load': True,
	    'widgets': {},
        'main_window': {
            'geometry': None,
            'state': None
        },
        'playback': {
            'fullscreen':      False,
	        'quicktime_in_rv': True,
	        'session_beta':    True,
            'format':          'proxy',
            'play_audio':      True,
            'rvpush':          'set',
	        'audio_offset':     0,
	        'take_version':     '1k',
	        'matte':            (None,None),
	        'playback_range':   {},
	        'handle_length':    {'default': (2,2),
	                             'solan':   {'default': (6,6)},
	                             'solan2': {
	                                 'animatic': (0,0),
	                                 'default': (10,10)
	                              },
	                             'knutsen': {
	                                 'default': (2,2),
	                                 'layout': (2,2),
	                            }}

        },
	    # BUG #37371 Task display options are broken (show_all_tasks etc)
	    'task_display': {
	        'show_assigned_waiting': False,
	        'show_unassigned_waiting': False,
	        'show_assigned_omit': False,
	        'show_unassigned_omit': False,
	        'show_time_range': True}
    }

	def __init__(self, parent, clear_settings=False):
		self.__dict__ = self.__shared_state
		if self.__shared_state:
			return
		self.__debug('')

		self._parent = parent
		if clear_settings:
			self._saved_settings = {}
		else:
			self.get_saved_settings()
		self.set_defaults()

		self.playback['audio_offset'] = 0

##		'''temp hack: force update of gridDefaults, since they've just changed
##		Todo: Merge new settings into saved settings'''
##		#self.gridDefaults = self._defaults['gridDefaults']

	def get_saved_settings(self):
		self.__debug('')
		tm = time.time()
		exe = sys.executable.lower()

		settings = {}
		qsettings = QtCore.QSettings(*qshot.__id__)
# why dosnt this work
# restore_defaults
##		if not qsettings.allKeys():
##			try:
##				qsettings = QtCore.QSettings(*qshot.__id_previous__)
##				settings['_settings_copied_from'] = qshot.__id_previous__
##			except:
##				print 'Failed to copy old settings'
		for k in qsettings.allKeys():
			if k=='mainwindow_instance': # ugly old bug, long gone
				qsettings.remove('mainwindow_instance')
			elif k in  ('views:solan2-Sequence/solan2/columnOrder', 'views:solan2-Sequence/solan2/columnsHidden',
			            'views:solan2-Sequence/solan2/columnsVisible', 'views:solan2-Sequence/solan2/columnsWidth',
			            'views:knutsen-Sequence/knutsen/columnOrder', 'views:knutsen-Sequence/knutsen/columnsHidden',
			            'views:knutsen-Sequence/knutsen/columnsVisible', 'views:knutsen-Sequence/knutsen/columnsWidth'):
				if 'solan_seqCol_hack' not in qsettings.allKeys():
					qsettings.remove(k)
##			elif 'Task/' in k and ('columnOrder' in k or 'columnsHidden' in k or 'columnsVisible' in k):
##				print 'POP',k
##				qsettings.remove(k)
			else:
				settings[k] = qsettings.value(k)


		# GODAMN gui crashes in WingIde, and NOT standalone.
		# bunch of code existed here for fixing; look in the git history 2014-10-05
##		if not settings:
##			settings = self._copy_settings_from_previous(settings)

		try:
			if settings.get('last_version_used', '').split(' ')[0] != qshot.__doc_version__:
				settings.pop('initial_page', None)
				settings['last_version_used'] = qshot.__version__
				time.sleep(1)
		except:
			if settings.get('last_version_used') != qshot.__version__:
				settings.pop('initial_page', None)
				settings['last_version_used'] = qshot.__version__
				time.sleep(1)

		settings.pop('gridDefaults', None)
		settings.pop('restore_defaults', None)

		if settings.get('doc_version') != qshot.__doc_version__:
			# show docs if they have been updated since last time qshot ran on this machine
			settings.pop('initial_page', None)
		settings['last_version_used'] = qshot.__version__.split(' ')[0]
		settings['doc_version'] = qshot.__doc_version__

		# stupid backwards compatibility fix
		prj  = settings.get('initial_project', _DEFAULT_PROJECTS['solan2'])
		if prj and 'technique' not in prj:
			if prj['code'] in ('solan','solan2','hakkebakke'):
				prj['technique'] = 'Stop Motion'
			else:
				prj['technique'] = '3d'
			prj['hello238'] = '303ke303'

		self._saved_settings = settings

		self.__dict__.update(settings)
		self.__debug('Read settings in %s seconds'%round(time.time()-tm, 4))

##	def _copy_settings_from_previous(self, settings):
##		'''When launching a new version for the first time, copy over settings
##		from previously used one (if any). Do not copy grid settings, since
##		that just lead to a world of pain if columns have been added or removed.
##
##		TODO: Some way of counting columns, to detect if columms have changed.
##		TODO: This doesnt seem to work with everything - Splitter positions, for example'''
##		previous_qsettings = QtCore.QSettings(*qshot.__id_previous__)
##		for k in dict((k, previous_qsettings.value(k)) \
##	                             for k in previous_qsettings.allKeys()):
##			settings[k] = previous_qsettings.value(k)
##			#if not k.startswith('views:'):
##			#	settings[k] = previous_qsettings.value(k)
##		print 'Copied %i settings from %s' % (len(settings), qshot.__id_previous__)
##		return settings

	# GODAMN gui crashes in WingIde, and NOT standalone.
	# bunch of code existed here for fixing; look in the git history 2014-10-05

	def set_defaults(self):
		self.__debug('')
		def set_values(slef, values):
			for k, v in values.items():
				if k in slef and slef[k] is not None:
					continue
				if k=='initial_project':
					slef[k] = v
				elif isinstance(v, dict):
					slef[k] = set_values(slef.get(k,{}), v)
				elif k not in slef:
					slef[k] = v
			return slef
		set_values(self, self._defaults)

		if 'pages' not in self:
			self.pages = {}

		import qshot.gui.main_pages as main_pages
		for page_type in main_pages.PageManager.pages:
			self.pages.setdefault(page_type, {})

		for k,v in self._defaults['playback'].items():
			if k not in self.playback:
				self.playback[k] = v

		handle_length = self.playback.get('handle_length')
		if not handle_length or isinstance(handle_length, (int,long)):
			self.playback['handle_length'] = self._defaults['playback']['handle_length']

		if 'quicktime' not in self.playback:
			self.playback['quicktime'] = {
			    'play_with_rv': False,
			    'play_with_quicktime': True,
			    'auto_load': False,
			    'auto_play': True,
			    'loop': False,
			    'play_audio': True
		}
		self.playback.setdefault('play_audio', True)
		self.playback.pop('audio', None)
		self.playback['quicktime'].setdefault('play_audio', True)


	def save(self):
		self.__debug('')
		tm = time.time()

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults. don't save prefs if that's the
			# case, so we don't write the current settings over again.
			self.__debug('Cancel settingsWrite')
			qsettings = QtCore.QSettings(*qshot.__id__)
			qsettings.setValue('restore_defaults', True)
			return

		qsettings = QtCore.QSettings(*qshot.__id__)
		self.initial_page = self._parent.current_page().page_type
		self.initial_project = self._parent.project

		if self._parent._unMaximisedSize:
			self._parent.hide()
			self._parent.toggleMaximize()
		self.main_window['geometry'] = self._parent.saveGeometry()
		self.main_window['state'] = self._parent.saveState(1)

		for k, v in self.items():
			if k.startswith('_') or k.startswith('OVERRIDE'):
				qsettings.remove(k)
			elif isinstance(v, QtGui.QWidget):
				continue
			else:
				qsettings.setValue(k, v)

		self.save_pages(qsettings)
		self.save_widgets(qsettings)
		self.save_grids(qsettings)
		qsettings.setValue('solan_seqCol_hack', True)
		print('Saved settings in %s seconds'%round(time.time()-tm, 4))
		return qsettings


	def save_pages(self, qsettings):
		page_settings = qsettings.value('pages')
		if not page_settings:
			page_settings = self.pages

		# save default step for each Shot page
		for projectname, shotpage in self._parent.pages.pages['Shot'].items():
			page_settings['Shot'].setdefault(projectname, {})
			page_settings['Shot'][projectname]['step'] = shotpage.step

		# save task filter settings
		# sidebars are saved differently, on a per box basis, on Shot, Version pages
		task_page = self._parent.pages.pages['MyTasks']
		if task_page:
			page_settings['Task']['filters'] \
			    = task_page.sidebar._save_gui_settings_on_close_balooba_haha()
			page_settings['Task']['filters']['saved_by_main'] = True
		qsettings.setValue('pages', page_settings)


	def save_widgets(self, qsettings=None):
		self.__debug('')
		qsettings = qsettings or QtCore.QSettings(*qshot.__id__)
		import qshot.qt.widgets.stateful as stateful

		def getEntitylistWidgets_HACH_JADDA_JADDA(topWidget):
			import qshot.gui.pages.sidebar_seqlist as sb
			entitylists = []
			widgets = []
			def recurse_children(widget):
				if hasattr(widget, 'save_settings'):
					widgets.append(widget)
				if isinstance(widget, sb.SeqListWidget):
					entitylists.append(widget)
				try:
					for c in widget.children():
						recurse_children(c)
				except:
					pass
			recurse_children(topWidget)#, is_stateful)
			return entitylists, widgets

		# Remember EntityList selection hack @38k39x
		# This is used to save seqlists and similar in Sidebars.
		# Will be deprecated once we get rid of that ugly old Sidebar
		entitylists, widgets = getEntitylistWidgets_HACH_JADDA_JADDA(self._parent)
		sel_ent_lists = qsettings.value('entitylist_selections', {})
		sel_ent_lists = sel_ent_lists or {} # bug 2014-07-05
		for entlist in entitylists:
			cnf = entlist.config_page
			if not cnf:
				print 'nada', entlist, entlist.selected_entities()
				continue
			key = (cnf['project']['id'], cnf['page_type'])
			#print key, entlist.selected_entities()
			sel_ent_lists[key] = entlist.selected_entities()
		qsettings.setValue('entitylist_selections', sel_ent_lists)

		for widget in widgets:
			widget.save_settings()

		widgetdata = stateful.getStates(self._parent.centralWidget())
		savedata = qsettings.value('widgets', {})
		savedata.update(widgetdata)
		qsettings.setValue('widgets', savedata)


	def save_grids(self, qsettings):
		self.__debug('')

		def getGrids(topWidget):
			import qshot.qgrid.view as view
			grids = []
			def recurse_children(widget):
				if isinstance(widget, view.TreeView):
					grids.append(widget)
				else:
					try:
						for c in widget.children():
							recurse_children(c)
					except:
						pass
			recurse_children(self._parent)#, is_stateful)
			return grids
		grids = getGrids(self._parent)
		for grid in grids:
			grid.CONTROLLER.settingsSave()


	def restore(self):
		self.__debug('')
		settings = QtCore.QSettings(*qshot.__id__)
		settings.clear()
		self._RESTORED_DEFAULTS = True


##		def recurseWidgets(topWidget):
##			try:
##				for c in topWidget.children():
##					try:
##						if isinstance(c, QtGui.QWidget):
##					recurseWidgets(c)
##			except:
##				pass
##		recurseWidgets(self.widget)

class NoteCountThread(QtCore.QThread):
	got_count = QtCore.pyqtSignal(list, list)

	def run(self):
		# Do not execute queries here, just tell the main thread to do stuff?
		while 1:
			import qshot.entities.note.page.note_page_scratch as scratch
			all_notes, new_notes = scratch.get_user_note_count()
			self.got_count.emit(all_notes, new_notes)
			time.sleep(60)


class Header(qshot_ui.Ui_MainWindow):
##	signal_set_page = QtCore.pyqtSignal(str)
	# gonna move ui stuff here
	def __init__(self, parent, no_chrome):
		self._parent = parent
		self = self
		self.no_chrome = no_chrome
		self._note_count = None,None
		self._active = True
		self.launcher = None

		if NOTE_COUNT_THREAD:
			self.note_count_thread = NoteCountThread(parent)
			self.note_count_thread.got_count.connect(self.set_note_count)

	def parent(self):
		return self._parent

	def setActive(self, state):
		self._active = state
		if not state:
			self.widget.setCursor(Qt.BusyCursor)
			self.widget.setEnabled(False)
			QtCore.QTimer.singleShot(6000, lambda: self.setActive(True))
		else:
			self.widget.setEnabled(True)
			self.widget.setCursor(Qt.ArrowCursor)


	def setupUi(self, parent):
		super(Header, self).setupUi(parent)
##		self.centralwidget.setStyleSheet('')
		self._setup_login_button()
		self._setup_buttons_stylesheet()
		self._setup_chrome()
		self._add_projectMenu()
		self._add_toolMenuButton()
		self._setup_dragging()
		self._debug_stuff()
		self._hide_stuff()
		self._set_stylesheet()
		self._adjust_button_widths()
		if SHOW_DB_WARNING:
			self._add_test_db_warning()

		MENU = QtGui.QMenu(self.centralwidget)
		import qshot.qt.qthelpers as qth

		qth.makeAction(MENU, 'Qvisten Assets',
		               lambda: self._parent.set_page({'code':'Qvisten',
		                                              'id': 0,
		                                              'project_type': None,
		                                              'name':'Qvisten'}, 'Asset'))
		qth.makeAction(MENU, 'Blender Assets',
		               lambda: self._parent.set_page({'code':'assetlib_demo',
		                                              'id': 834,
		                                              'project_type': None,
		                                              'name':'Blender Assets'}, 'Asset'))
		MENU.addSeparator()

		qth.makeAction(MENU, 'Bug Reports',
	                   lambda: self._parent.set_page(None, 'Ticket'))

		qth.makeAction(MENU, 'Help',
		               lambda: self._parent.set_page(None, 'Help'))

		self.pageLink_Pages.setMenu(MENU)
		self.pageLink_Pages.setMinimumWidth(63)

		MENU.setStyleSheet(CONFIG.look['stylesheets']['header_menu'])

		self.top_navBar_scrollAreaWidgetContents.setPalette(QtGui.QPalette())

		if NOTE_COUNT_THREAD:
			self.note_count_thread.start()

##		self.history_menu = HistoryMenu(self._parent)
##		self.previousButton.setContextMenuPolicy(Qt.CustomContextMenu )
##		self.previousButton.customContextMenuRequested.connect(self.history_menu.showMenu)
		#self.previousButton.setIcon(qicons2.arrow.thin_left_12.getQIcon())
		#self.nextButton.setIcon(qicons2.arrow.thin_right_12.getQIcon())

		self.button_open_projectdir.setIcon(qicons2.folder_open.getQIcon())
		self.button_open_projectdir.clicked[bool].connect(self._open_projectdir)
		self._setup_header_contextmenus()

	def _setup_header_contextmenus(self):
		#self.pageLink_menus = {}
		class ProjectMenuHackbang(misc.ProjectButtonMenu):
			signal_select_shit = QtCore.pyqtSignal(dict, str)
			def _on_project_selected(self, project, icon):
				name = project['name'].replace('&','&&')
				self.signal_select_shit.emit(project, self.ENTITY_TYPE)

		def switchSHIT(project, page_type):
			self._parent.set_page2(project, page_type)

		self._page_switch_menu = ProjectMenuHackbang(self.widget, self._parent, None)
		self._page_switch_menu.signal_select_shit.connect(switchSHIT)
		def contextMenuEvent(entity_type, event, button):
			self._page_switch_menu.ENTITY_TYPE = entity_type
			self._page_switch_menu.exec_(event.globalPos())

		for thing in ('Overview', 'Asset', 'Sequence', 'Shot',
		              'Version', 'Assetfile', 'Take'):
			button = getattr(self, 'pageLink_'+thing)
			button.contextMenuEvent = lambda event, et=thing,  b=button: contextMenuEvent(et, event, button)


	def _open_projectdir(self):
		if 'path_root' not in self._parent.project:
			from qshot.sql.helpers import execute
			prp = execute('SELECT path_root FROM project where id=%i'%self._parent.project['id'])
			self._parent.project['path_root'] = prp[0]['path_root']
		root = Path(self._parent.project['path_root'])
		if not root:
			self._parent.show_error('Lost in space',
			        'No root folder has been registered for this project')
		elif root.exists():
			root.startfile()
		else:
			self._parent.show_error('Lost in space',
			        'The registered project folder could not be found:\n%s' % root)

	def set_note_count(self, all_notes=None, new_notes=None):
		import qshot.entities.note.page.note_page_scratch as scratch
		if all_notes:
			ARGS = all_notes[:], new_notes[:]

		if all_notes is None:
			all_notes, new_notes = scratch.get_user_note_count()

		count_all, count_new = len(all_notes), len(new_notes)

		if self._note_count != (None, None) \
		   and count_new > self._note_count[1]:
			self._parent.show_info_popup('You have received a new note', 6000)
			current_page = self._parent.current_page()
			if current_page.page_type == 'Note':
				current_page.load()

		self._note_count = count_all, count_new

		self.noteCountLabel.hide()

		if count_new:
##			self.noteCountLabel.setPixmap(qicons.qshot.note_yellow_10.getQPixmap())
			self.noteCountLabel.setText('%i' % count_new)
			self.noteCountLabel.setStyleSheet("""border-radius: 5px;
			                                     background: red;
			                                     border: 1px solid rgb(88,88,88,222);
			                                     color: white;
			                                     font-weight: bold;
			                                     font-size: 11px;
			                                     margin-left: 4px;
			                                     margin-bottom: 9px;
			                                     padding: 2px""")
			self.noteCountLabel.show()

		elif all_notes:
			count_notes = [n for n in all_notes if n['type'] == 'todo']
			if count_notes:
				self.noteCountLabel.setText('%i'%len(count_notes))
				self.noteCountLabel.setStyleSheet("""border-radius: 5px;
			                                     background: grey;
			                                     border: 1px solid rgb(88,88,88,222);
			                                     color: white;
			                                     font-size: 10px;
			                                     margin-left: 4px;
			                                     margin-bottom: 9px;
			                                     padding: 2px""")
				self.noteCountLabel.show()

##		self._setup_bookmarks_menu()
##
##	def _setup_bookmarks_menu(self):
##		self._bookmarkMenu = BookmarkMenu(self.centralwidget, self._parent)
##		self.pushButton.setMenu(self._bookmarkMenu)

	def mark_notes_as_read(self):
		import qshot.entities.note.page.note_page_scratch as scratch
		all_notes, new_notes = scratch.get_user_note_count(mark_as_read=True)
		self.set_note_count(all_notes, new_notes)


	def show_takes(self, state):
		self.pageLink_Take.setVisible(state)
		self.pageLinkSep_Take.setVisible(state)


	def _setup_login_button(self):
		self.loginMenu = misc.LoginMenu(self.centralwidget)
		self.login_button.setMenu(self.loginMenu)
		self.loginMenu.signal_user_selected.connect(self._on_user_selected)
		self.login_button.setMenu(self.loginMenu)
		self._on_user_selected(self.loginMenu.user, True)


	def _on_user_selected(self, user, blockSignals=False):
		if user:
			qshot.LoggedInUser.set_user(user)
			self.login_button.setStyleSheet('''
			QPushButton{
				   color:rgb(50,50,50);
				   background-color: transparent;}
			QPushButton:hover{color:orange;}''')
			self.login_button.setText(qshot.LoggedInUser.name.capitalize())

			# ask daddy to change page that depends on which user is selected
			# TODO: Use signal
			if not blockSignals:
				if self._parent.current_page().page_type in ('Note', 'Task'):
					self._parent.current_page().load()

		self.set_note_count()


	def _setup_chrome(self):
		if CONFIG.SHOW_DUPE_BUTTON:
			newButtn = misc.setup_new_qshot_button(self.parent())
			self.horizontalLayout_3.insertWidget(1, newButtn)

		if SHOW_RESTARTBUTT:
			restartButtn = misc.setup_restart_button(__file__)
			self.horizontalLayout_3.insertWidget(1, restartButtn)

		helpButton = QtGui.QPushButton()
		helpButton.setIcon(qicons.icons.kukmerke.getQIcon())
		helpButton.setFlat(True)
		helpButton.resize(30, 16)
		helpButton.setToolTip('Show Help')
		helpButton.setStatusTip('Show Help')
		self.horizontalLayout_3.insertWidget(1, helpButton)

##		maxLeftButton = QtGui.QPushButton()
##		helpButton.setToolTip('Maximize window on left side of monitor')
##		helpButton.setStatusTip('Maximize window on left side of monitor')
##		maxLeftButton.setFlat(True)
##		maxLeftButton.setMaximumSize(QtCore.QSize(16, 16))
##		maxLeftButton.setIcon(qicons2.gui.maximize_window_left.getQIcon())
##		maxLeftButton.clicked.connect(lambda *x: self._parent.setHalfBitch('left'))

##		maxRightButton = QtGui.QPushButton()
##		helpButton.setToolTip('Maximize window on right side of monitor')
##		helpButton.setStatusTip('Maximize window on right side of monitor')
##		maxRightButton.setFlat(True)
##		maxRightButton.setMaximumSize(QtCore.QSize(18, 16))
##		maxRightButton.setIcon(qicons2.gui.maximize_window_right.getQIcon())
##		maxRightButton.clicked.connect(lambda *x: self._parent.setHalfBitch('right'))
##
##		self.horizontalLayout_3.setSpacing(0)
##		self.horizontalLayout_3.insertWidget(1, QtGui.QLabel(' '))
##		self.horizontalLayout_3.insertWidget(1, maxRightButton)
##		self.horizontalLayout_3.insertWidget(1, maxLeftButton)
		if SHOW_SAVEBUTT:
			savButt = QtGui.QPushButton()
			savButt.setFlat(True)
			savButt.setIcon(qicons2.actions.save_grey.QIcon)
			savButt.clicked.connect(lambda *x: self._parent.settingsWrite())
			self.horizontalLayout_3.insertWidget(1, savButt)
		if SHOW_RELOADBUTT:
			reloadButtn = misc.setup_reload_button(__file__)
			self.horizontalLayout_3.insertWidget(1, reloadButtn)

		helpButton.clicked[bool].connect(lambda x: self._parent.pages.set_page(None, 'Help'))

		if self.no_chrome:
			self.window_minimizeButton.clicked[bool].connect(self._parent.showMinimized)
			self.window_maximizeButton.clicked[bool].connect(self._parent.toggleMaximize)
			if qshot.qt.PYSIDE:
				self.window_closeButton.clicked[bool].connect(self._parent.close)
			self.window_closeButton.setIcon(qicons.gui.windows7_close.getQIcon())
			self.window_minimizeButton.setIcon(qicons.gui.windows7_minimize.getQIcon())
			self.window_maximizeButton.setIcon(qicons.gui.windows7_maximize.getQIcon())
			#helpButton.setText('Help')
			#helpButton.setStyleSheet('color:rgb(100,100,100)')
		else:
			self.window_closeButton.hide()
			self.window_minimizeButton.hide()
			self.window_maximizeButton.hide()

			self.horizontalLayout_3.insertWidget(7, self.login_button)
			self.horizontalLayout_3.insertWidget(8, self.toolButton)

			self.menubarLayout = QtGui.QHBoxLayout(self.centralwidget)
			if hasattr(self, 'menubarLayout'):
				self.verticalLayout.insertLayout(0, self.menubarLayout)

		def show_qtray_man(parent, button):
			import qshot.scratch
			reload(qshot.scratch)
			qshot.scratch.qtrayGAGA(parent, button)

		qtrayIcon = qicons.qvistenIcons.qvisten_bw
		qtrayIcon = qicons.qvistenIcons.qvistenGreen
##		if 'qshot-dev' in __file__.lower():
##			qtrayIcon = qicons.qvistenIcons.qvistenRed
##		elif '/qshot/' not in __file__:
##			qtrayIcon = qicons.qvistenIcons.qvistenYellow

		bugButton = QtGui.QPushButton()
		bugButton.setIcon(qicons.icons.bug.getQIcon())
		bugButton.setFlat(True)
		bugButton.resize(30, 36)
##		bugButton.setText('Report Bug')
		bugButton.setToolTip('Report Bug')
		bugButton.setStatusTip('Report Bug')
		bugButton.setStyleSheet('color:rgb(100,100,100)')
		bugButton.clicked.connect(lambda *x: misc.report_bug(self._parent, self._parent))
		self.horizontalLayout_3.insertWidget(1, bugButton)

		qtrayButton = QtGui.QPushButton()
		qtrayButton.setIcon(qtrayIcon.getQIcon())
		qtrayButton.setFlat(True)
		qtrayButton.resize(30, 36)
		qtrayButton.setToolTip('Show Qlaunch')
		qtrayButton.setStatusTip('Show Qlaunch')
		qtrayButton.setStyleSheet('color:rgb(100,100,100)')
		qtrayButton.clicked.connect(lambda *x: show_qtray_man(self, qtrayButton))
		self.horizontalLayout_3.insertWidget(6, qtrayButton)


	def _add_test_db_warning(self):
		import database_config
		warning = ' '

		path = __file__.replace('\\','/')
		dev = ''
		if 'qshot/qshot/' in path:
			pass
		elif 'qshot/qshot-dev/' in path:
			pass
		else:
			dev = Path(qshot.rootdir).up(1).name.replace('qshot-','')

		if dev:
			warning = '%s %s' % (qshot.__version__, dev)
		if database_config.mysql_test_database:
			warning += '\nUsing test database'

		if database_config.mysql_test_database:
			if database_config.mysql_test_database:
				self.test_db_warning.setStyleSheet('color:red; font-size:20; '
				                                   'font-weight:bold; text-align:right')
			self.test_db_warning.setText(warning)
		elif dev:
			self.test_db_warning.setStyleSheet('color:grey; font-size:18;font-weight:bold')
			self.test_db_warning.setText(warning)

		if dev or database_config.mysql_test_database:
			self.test_db_warning.setToolTip(path+'\n'+qshot.get_environment()['text'])



	def _add_projectMenu(self):
		self.projectMenu = misc.ProjectButtonMenu(self.centralwidget,
	                                              self._parent, self.projectButton)
		self.projectButton.setMenu(self.projectMenu)
		self.projectButton.setStyleSheet('''
		                        QPushButton {
		                           color: rgb(255,227,117);}
		                        QPushButton:pressed {
		                            background-color: transparent;
		                        }''')


	def _add_toolMenuButton(self):
		self.toolButton.setText('Tools')
		self.toolButton.setMaximumWidth(80)

		self.toolMenu = misc.ConfigMenu(self._parent,
		                                self._parent, self._parent._app_id)
		self.toolButton.setMenu(self.toolMenu)
		self.toolMenu.signal_restore_defaults.connect(self._parent.restore_settings)
		self.toolMenu.signal_save_settings.connect(self._parent.config_global.save)

		self.toolMenu.show_database_connections.connect(
	        lambda: misc.show_database_connections(self._parent))

		def show_database_queries():
			misc.show_database_queries(self._parent)
		self.toolMenu.signal_show_database_queries.connect(show_database_queries)

		def show_task_history():
			here = Path(__file__).parent / '_task_history.pyw'
			here.startfile()
##			import qshot.gui.history as history
##			self.task_history_window = history.show_history('Task',
##			                                                standalone=False,
##			                                                projectname=self.parent().projectname)

		self.toolMenu.signal_show_task_history.connect(show_task_history)

		def show_editorial_history():
			here = Path(__file__).parent / '_editorial_history.pyw'
			here.startfile()

##			import qshot.gui.history as history
##			self.editorial_history_window = history.show_history('Editorial',
##			                                                standalone=False,
##			                                                projectname=self.parent().projectname)

		self.toolMenu.signal_show_editorial_history.connect(show_editorial_history)

		self.toolMenu.show_about_qshot.connect(
	        lambda: misc.show_about_qshot(self._parent))


	def _setup_dragging(self):
		# ----------------------------------------------------------------------
		# Glue mouseEvent methods to the top navbar,
		# to allow dragging it in order to move the whole window
		# TODO: doubleClick to maximize
		def _mousePressEvent(widget, event):
			if self._parent._unMaximisedSize:
				event.ignore()
				return
			if event.button() == Qt.LeftButton:
				widget.moving = True
				widget.offset = event.pos()

		def _mouseMoveEvent(widget, event, parentWindow):
			if self._parent._unMaximisedSize:
				# window is maximized; cancel move for now
				#self._parent.toggleMaximize()
				#event.ignore()
				self._parent.toggleMaximize(restorePosition=False)
				return
			if widget.moving:
				#print event.pos(), QtGui.QCursor.pos()
				#offset = [QtCore.QPoint(0,0),widget.offset][self.no_chrome]
				offset = widget.offset
				if not self.no_chrome:
					offset = QtCore.QPoint(offset.x()+10,offset.y()+30)
				parentWindow.move(event.globalPos()-offset)

		def _mouseReleaseEvent(widget, event, parentWindow):
			x,y = QtGui.QCursor.pos().x(), QtGui.QCursor.pos().y()
			if y==0:
				self._parent.toggleMaximize()
			elif x==0:
				self._parent.setHalfBitch('left')
			elif x in (1919,1920):
				self._parent.setHalfBitch('right')

		bar = self.top_navBar_scrollAreaWidgetContents
		bar.moving = False
		if NO_CHROME:
			bar.mouseDoubleClickEvent = \
			    lambda *x: self._parent.toggleMaximize(restorePosition=True)
			if NO_CHROME_HOTSPOTS:
				bar.mouseReleaseEvent = \
				    lambda event: _mouseReleaseEvent(bar, event, self._parent)

		bar.mousePressEvent = lambda event: _mousePressEvent(bar, event)
		bar.mouseMoveEvent = lambda event: _mouseMoveEvent(bar, event, self._parent)


	def _debug_stuff(self):
		if CONFIG.debug['show_layout_labels']:
			from qshot.gui.widgets import RotatedLabel
			self.verticalLayout.insertWidget(0, QtGui.QLabel('gui.verticalLayout'))
			self.horizontalLayout_2.insertWidget(0, QtGui.QLabel('gui.horizontalLayout_2'))


	def _hide_stuff(self):
		self.pageLink_Home.hide()
		self.pageLinkSep_Home.hide()
		self.pageLink_Take.hide()
		self.pageLinkSep_Take.hide()
		self.pageLink_Task.hide()
		self.pageLinkSep_Task.hide()
		self.pageLink_Cut.hide()
		self.pageLinkSep_Cut.hide()
		self.pushButton.hide()
		#if not CONFIG.IS_DEV2:
		self.pageLink_Scene.hide()
		self.pageLinkSep_Scene.hide()

		if CONFIG.IS_MAYA:
			self.top_navBar_scrollArea.hide()
			self.widget.setMaximumHeight(29)

		if qshot.LOCATION == 'grini':
			self.pageLink_Overview.hide()
			self.pageLinkSep_Overview.hide()
			self.pageLink_MyTasks.hide()
			self.pageLinkSep_Task_2.hide()
			self.pageLinkSep_Pages.hide()
			self.pageLink_Pages.hide()
			self.pageLink_Version.hide()
			self.pageLinkSep_Version.hide()


	def _set_stylesheet(self):
		self.top_navBar_scrollArea.setStyleSheet(CONFIG.look['stylesheets']['header'])
		self.subTopBar.setStyleSheet(CONFIG.look['stylesheets']['header_subBar'])

		self.top_navBar_scrollAreaWidgetContents.setPalette(QtGui.QPalette())


	def _setup_buttons_stylesheet(self):
		for k, v in self.__dict__.items():
			if k.startswith('pageLink_'):
				button = getattr(self, k)
				if isinstance(button.parent(), QtGui.QFrame):
					button.setStyleSheet(CONFIG.look['stylesheets']['subheader_buttons'])
				else:
					button.setStyleSheet(CONFIG.look['stylesheets']['header_buttons'])

		if not getattr(QtGui.QApplication.instance(), 'dark', True):
			for k, v in self.__dict__.items():
				if k.startswith('pageLink_'):
					button = getattr(self, k)
					#button.setPalette(palette)
					button.setStyleSheet(CONFIG.look['stylesheets']['header_buttons'])


	def _adjust_button_widths(self):
		if config_gui.SCHEME == 'motif':
			for k in dir(self):
				if 'pageLink_' in k and 'Sep' not in k:
					widget = getattr(self, k)
					widget.setMinimumWidth(widget.width()+30)
		elif os.name=='posix' \
		   or 'nuke' in sys.executable.lower()\
	       or not getattr(QtGui.QApplication.instance(), 'dark', True):
			for k in dir(self):
				if 'pageLink_' in k and 'Sep' not in k:
					widget = getattr(self, k)
					widget.setMinimumWidth(widget.width()+10)


	def _set_pagebuttons_checkstate(self, currentpage): # kind'a decrepatish
		currentpage = str(currentpage)
		#self.__debug('')
		pageLink_buttons = dict((name,widget) for name, widget in self.__dict__.items() \
		                        if name.startswith('pageLink'))
		for name, widget in pageLink_buttons.items():
			widget.setChecked(name=='pageLink_'+currentpage)


	def _update_projectbutton(self, project):
		self.projectMenu.set_project(project, blockSignals=True)

		if 'pelle' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.pelle.getQIcon())
		elif 'knutsen' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.knutsen.getQIcon())
		elif 'solan' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.ludvig.getQIcon())
		elif 'hakkebakke' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.klatremus.getQIcon())
		elif 'rulletrappen' == project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.rulletrappen.getQIcon())
		elif project['code'] == 'big_buck_bunny':
			self.logoButton.setIcon(qicons.qvisten.big_buck_bunny.getQIcon())
		elif project['code'] in ('all','assetlib','assetlib_demo'):
			self.logoButton.setIcon(qicons.qvisten.stratos.getQIcon())
		elif 'kongsberg' in project['code']:
			self.logoButton.setIcon(qicons.qvisten.kongsberg.getQIcon())
		else:
			self.logoButton.setIcon(qicons.qvisten.cow_big.getQIcon())
		if SOLAN_KNUTSEN_HEADERCOLOR:
			if project['code'] == 'solan2':
				self.subTopBar.setStyleSheet('background-color: rgb(36,75,49);')
			elif project['code'] == 'knutsen':
				self.subTopBar.setStyleSheet('background-color: rgb(43,43,143);')
			else:
				self.subTopBar.setStyleSheet(CONFIG.look['stylesheets']['header_subBar'])

##	def mousePressEvent(self, event): # doesnt work with Qlaunch hiding
##		super(QshotWindow, self).mousePressEvent(event)
##		if self.launcher and self.launcher.isVisible():
##			self.launcher.hide()


class StatusBarContents(object):
	def __init__(self, daddy, statusbar):
		self.daddy = daddy
		self.statusbar = statusbar
		self.build()

	def paintEvent(self, event):
		super(StatusBarContents, self).paintEvent(event)
		r = self.rect()
		painter = QtGui.QPainter(self)
		fontColor = QtGui.QColor(111,222,222)
		painter.setPen(fontColor.toRgb())
		painter.drawText(x + 20,
		                     y + 2,
		                     w - 6,
		                     h - 2,
		                     Qt.AlignLeft | Qt.AlignTop,
		                     'satan')

	def build(self):

		class LabelWithMenu(QtGui.QLabel):
			def contextMenuEvent(self, event):
				import qshot.qt.qthelpers as qth
				menu = QtGui.QMenu(self)
				action = qth.makeAction(menu, 'Move window', self.move_window)
				menu.exec_(event.globalPos())

			def move_window(self, *x):
				window = self.parent().parent()
				window.move(50,50)
				window.resize(666,666)


		self.info_thingy = LabelWithMenu(self.daddy)
		self.info_thingy.setMinimumWidth(70)
		self.info_thingy.setStyleSheet('border: 0px solid transparent; padding:2px; margin-right:5px')
		self.info_thingy.setAlignment(Qt.AlignRight)

		self.memory_thingy = QtGui.QLabel('faen')
		self.memory_thingy.setStyleSheet('border: 0px solid transparent; padding:2px; margin-right:5px')
		self.memory_thingy.setAlignment(Qt.AlignRight)
		#self.memory_thingy.setMinimumWidth(1)
		#self.memory_thingy.setMaximumWidth(1)

		self.qshot_version = QtGui.QLabel('')
		self.qshot_version.setStyleSheet('border: 0px solid yellow; padding:2px')

		versionstr = 'qshot %s' % (qshot.__version_string__)
		self.qshot_version.setMinimumWidth(80)
		self.qshot_version.setMaximumWidth(80)

		if CONFIG.IS_DEV:
			import datetime
			versionstr = 'qshot %s - %s' % (qshot.__version_string__,
			                    str(datetime.datetime.now()).split(' ')[1].split('.')[0])
			self.qshot_version.setMinimumWidth(111)
			self.qshot_version.setMaximumWidth(111)

		self.qshot_version.setText(versionstr)

		self.statusbar.addPermanentWidget(self.qshot_version)
		self.statusbar.addPermanentWidget(self.memory_thingy)
		self.statusbar.addPermanentWidget(self.info_thingy)
		self.statusbar.setSizeGripEnabled(False)
		self.statusbar.setStyleSheet('border: 0px')

		self.memory_thingy.hide()
		self.qshot_version.hide()


	def set_info(self, info='', page=None, caller=None):#, selected=None):
		tm = time.time()
		if self.memory_thingy.isVisible():
			self._set_memory_info(tm)
		if info == 'CLEAR':
			# bug ENTITY_LIST2 isntcleared when grid is cleared
			self.info_thingy.setText('')
			return

		if not info:
			page = page or self.daddy.current_page() # calling owner class is for cowards
			if not page or not hasattr(page, 'get_info'):
				return
			info = page.get_info()
		self.info_thingy.setText(info+'  ')

# GODDAMN BIZARRO BUTTFUCKER
"""
class StatusBarContents(object):
	def __init__(self, daddy, statusbar):
		self.daddy = daddy
		self.statusbar = statusbar
		self.infoText = ''

		def painEvent(event):
			slef = self.statusbar
			QtGui.QStatusBar.paintEvent(slef, event)
			r = slef.rect()
			painter = QtGui.QPainter(slef)
			fontColor = QtGui.QColor(222,222,222)
			painter.setPen(fontColor.toRgb())
			painter.drawText(r.x() + r.width()-250,
			                 r.y() + 5,
			                 250,
			                 20,
			                 Qt.AlignRight | Qt.AlignTop,
			                 self.infoText+'  ')
		self.statusbar.paintEvent = painEvent

		self.build()

	def build(self):
		self.memory_thingy = QtGui.QLabel('faen')
		self.memory_thingy.setStyleSheet('border: 0px solid transparent; padding:2px; margin-right:5px')
		self.memory_thingy.setAlignment(Qt.AlignRight)
		#self.memory_thingy.setMinimumWidth(1)
		#self.memory_thingy.setMaximumWidth(1)

		self.qshot_version = QtGui.QLabel('')
		self.qshot_version.setStyleSheet('border: 0px solid yellow; padding:2px')

		versionstr = 'qshot %s' % (qshot.__version_string__)
		self.qshot_version.setMinimumWidth(80)
		self.qshot_version.setMaximumWidth(80)

		if CONFIG.IS_DEV:
			import datetime
			versionstr = 'qshot %s - %s' % (qshot.__version_string__,
			                    str(datetime.datetime.now()).split(' ')[1].split('.')[0])
			self.qshot_version.setMinimumWidth(111)
			self.qshot_version.setMaximumWidth(111)

		self.qshot_version.setText(versionstr)

		self.statusbar.addPermanentWidget(self.qshot_version)
		self.statusbar.addPermanentWidget(self.memory_thingy)
		self.statusbar.setSizeGripEnabled(True)

		self.memory_thingy.hide()
		self.qshot_version.hide()


	def set_info(self, info='', page=None, caller=None):#, selected=None):
		tm = time.time()
		if self.memory_thingy.isVisible():
			self._set_memory_info(tm)

		if not info:
			page = page or self.daddy.current_page() # calling owner class is for cowards
			if not page or not hasattr(page, 'get_info'):
				return
			info = page.get_info()
		self.infoText = info
		self.statusbar.repaint()

##	def _set_memory_info(self, tm):
##		try:
##			from wmi import WMI
##			w = WMI('.')
##			query =  w.query(("SELECT WorkingSet FROM Win32_PerfRawData_PerfProc_Process "
##		                      "WHERE IDProcess=%d" % os.getpid()))
##			result = int(query[0].WorkingSet) / 1024.0 / 1024.0
##
##			if result > 1800:
##				if not hasattr(self, 'MEMORY_WARNING'):
##					self.show_message('My head is gonna explode',
##				                      'qShot is running out of memory. Please restart')
##					self.MEMORY_WARNING = True
##
##			result = str(round(result, 2))
##			self.memory_thingy.setText(
##		        '<font color=grey>Memory: %s mb (%s)</font>' % (result, round(time.time()-tm, 4)))
##			#if not 'jxj' in __file__:
##			#	self.memory_thingy.hide()
##			#prinxt 'wmi:', round(time.time()-tm, 4)
##		except Exception as err:
##			self.memory_thingy.setText(str(err))
"""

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
			gui = QshotWindow.launch(dark = config_gui.SCHEME=='dark',
			                         sysexit = 'cProfile' not in args,
			                         clear_settings = 'clear_settings' in args)
			_INSTANCE = weakref.proxy(gui)
	else:
		gui = QshotWindow.launch(dark=config_gui.SCHEME=='dark',
		                         load_entity = load_entity,
		                         sysexit = 'cProfile' not in args,
		                         clear_settings='clear_settings' in args,
		                         **kwargs)
	return gui


def _run_with_rollbar():
	try:
		sys.path.append('c:/qvisten_pipeline/qshot-dev/external/')
		environment = qshot.get_environment()
		version = qshot.__version_string__
		if 'qshot-dev' in __file__:
			version += ' dev'
		import rollbar
		rollbar.init('2e9929006bcf4229b0267932c6917963', version)
	except:
		rollbar = None

	def shitfuck(exctype, value, traceback):
		print '-'*100
		print 'FAIL'#, repr(err)
		print exctype, value, traceback
		#for x in traceback:
		#	print x
		print '-'*100
		print rollbar.report_exc_info((exctype, value, traceback),
		                              extra_data=environment)
		print '-'*100

	if rollbar:
		sys.excepthook = shitfuck

	try:
		print 'roll', rollbar
		main(*sys.argv)
	except:
		pass

ROLLBAR = False
if __name__=='__main__':
	if ROLLBAR:
		_run_with_rollbar()
	else:
		main(*sys.argv)