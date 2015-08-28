# -*- coding: utf-
# 2.4
"""
import qCache.cache_viewer.lighters_tool_boc as l
test = l.Cache_master()


When you set Exception handling to 'Immediately', Wing will also die on
errors in the standard library (os.path.isdir(), for example). Being able to
die on handled exceptions is very useful - since it lets you detect errors
cause that are hidden by try/except statements - but this gets a lot less
useful when a lot of standard Python packages that one is *not* currently
trying to debug also cause Wing to fail. So maybe if you could limit this
feature to, for example, only occur with exceptions in files that belong to
the current project, or omit everything in Python's standad library, or
something like that.


Sometimes I have a whole lot of breakpoints, but I need to execute
something else before I actually want to use them. For example, I have a Qt gui with breakpoints in a lot of pages


"""

import os, sys, time
TOTAL_TIME = time.time()
print __file__ + '\n'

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

# ------------------------------------------------------------------------------

_tm = time.time()
import qshot
import qshot.startup

from qshot.gui.splashscreen import SPLASH
SPLASH.showMessage('Loading Scripts', True)

import qshot._config as CONFIG
import qshot.configg.gui as config_gui
import qshot.gui.header as header
import qshot.qt.window as qtwindow
import qshot.icons2 as qicons
import qshot.gui.main_pages
import qshot.gui.misc as misc
import qshot.gui.main_config as main_config

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
_loggers.timing('Startup', 'Main Imports', _tm)

# Don't execute sys.exit when closing window if running profiler
SYS_EXIT = 'cProfile' not in sys.argv

# ==============================================================================

class QshotWindow(qtwindow.MainWindow):
	_app_id = ('qScripts','qShot_%s%s' \
	           % (qshot.__version__, ('', '_maya')['maya' in sys.executable]))

	windowIcon = qicons.film.clapper_blue

	__debug  = _loggers.register_logger(_LOGNAME+'.QshotWindow').debug
	__signal = _loggers.register_logger(_LOGNAME+'.QshotWindow.signals').warn
	__error  = _loggers.register_logger(_LOGNAME+'.QshotWindow').error

	# Signals that are connected to and fired from children - ONLY used by the
	# Project page. Will be deprecated
	_sig_rcv_show_info_popup = QtCore.pyqtSignal(list, int)
	_sig_rcv_hide_info_popup = QtCore.pyqtSignal()

	signal_view_selection_changed       = QtCore.pyqtSignal(object, object, list)
	signal_after_view_selection_changed = QtCore.pyqtSignal(object, object, list)
	signal_view_doubleclicked = QtCore.pyqtSignal(object, object)
	signal_project_changed    = QtCore.pyqtSignal(dict) # emitted by self.setProject; not used anywhere
	signal_data_loaded        = QtCore.pyqtSignal(list)

	def __init__(self,
	             parent=None,
	             classes = None,
	             projectname='',
	             seqname='',
	             step='',
	             columns=None,
	             FUCK_YEAH = False,
	             no_chrome = False,
	             error_log = '',
	             clear_settings = False,
	             loadEntity = None,
	             **kwargs):
		self.__debug('START')
		self.DICT = self.__dict__
		qshot.qt.set_windows_app_id('Qshot')

		# Used by self._hideThings(); keeps track of whether gui elements
		# have been temporarily hidden
		self.parts_of_gui_hidden = False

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
		self.BUILDING_WINDOW = True

##		# DEPRECATED
##		self.classes = classes or {}

		# Stores child windows that have been opened.
		# Todo 2015-05-13: How to store page and project specific things
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH = []
		self.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT = {'task_history':[],
		                                                      'sm_schedule_board':[],
		                                                      'exportMovieWindow': []}

		if loadEntity:
			# not in use (I think)
			from qshot.sql.helpers import execute
			query = 'SELECT id, project_id, sequence_id, code from Shot WHERE id=%i' % loadEntity[1]
			entity = execute(query, scoped_session=True)
			if entity:
				loadEntity = entity[0]
				loadEntity['entity_type'] = loadEntity[0]

		# Popup info widget. This is stored all over the place;
		# app wide should just be stored with other open windows
		self.popup = None

		# CONFIG
		self.config_global = main_config.Config(self, clear_settings)
		self.config_global.mainwindow_instance = self
		self.pageLoader = PageLoader(self)

		# INIT SUPER
		qtwindow.MainWindow.__init__(self, parent, **kwargs)
		if hasattr(self, 'DATABASE_ERROR'):
			return

		# window things
		self.setWindowTitle('Qshot %s' % qshot.__detailed_version__.replace('_', ' '))

		# select what to show initially
		self.project = None
		self.projectname = ''
		if loadEntity: # 2014-08-21 not finished
			self.setProject(CONFIG.default_projects['solan2'], setPage=False)
			self.pages.setPage(self.project, 'Shot',
			                    select_initial_entity=self._load_entity)
		else:
			self.setProject(setPage=False)
			self.pageLoader._setInitialPage()

		self._setup_database_error_callbacks()
		SPLASH.showMessage('QshotWindow: %s seconds' % round(time.time()-tm, 4))

		self.wrapper = Wrapper(self)
		#self.setWindowFlags(QtCore.Qt.FramelessWindowHint|QtCore.Qt.CustomizeWindowHint)#|QtCore.Qt.Tool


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
		self.gui = header.Header(self, self.no_chrome)
		self.gui.signal_command.connect(self._command_delegator)

		self.statusbar_contents = header.StatusBarContents(self, self.statusBar())

		self.setup_pages()
		self.gui.verticalLayout.addWidget(self.pages)

		#-----------------------------------------------------------------------
		self.restoreWindowSettings()
		# ----------------------------------------------------------------------+

		if self.no_chrome:
			self.setFrameless()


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

		self.pages.signal_go_to_project.connect(self.setProject)
		self.pages.signal_command.connect(self._command_delegator)

		# todo: get rid of signal_set_window_title
		self.pages.signal_set_window_title.connect(self.statusbar_contents.set_info)
##		self.pages.signal_set_url.connect(self.__set_url)
		self.pages.signal_show_message.connect(self.show_message2)
		self.pages.signal_show_info_popup.connect(self.show_info_popup)

		self.gui.previousButton.clicked.connect(lambda *x: self.pageLoader.go(-1))
		self.gui.nextButton.clicked.connect(lambda *x: self.pageLoader.go(1))

		if not CONFIG.DEMO:
			self.gui.url.hide()
####			self.gui.previousButton_2.clicked.connect(lambda *x: self.pageLoader.go(-1))
####			self.gui.nextButton_2.clicked.connect(lambda *x: self.pageLoader.go(1))
####			self.gui.previousButton.setIcon(qicons.gui.transparent.getQIcon())
####			self.gui.nextButton.setIcon(qicons.gui.transparent.getQIcon())
####			self.gui.previousButton_2.setIcon(qicons.arrow.thin_left_12.getQIcon())
####			self.gui.nextButton_2.setIcon(qicons.arrow.thin_right_12.getQIcon())

	def __build(self): pass

	@qshot.catch_errors2
	def show(self):
		self.__debug('')
		if hasattr(self, 'DATABASE_ERROR'):
			return
		self._beforeShow()
		self.showNormal()
		self._afterShow()
##		try:
##			self._afterShow()
##		except Exception as e:
##			# Calling _afterShow() will initiate loading of pages. This may fail, but
##			# we still want to actually show the window, so raise afterwards


	def _beforeShow(self):
		self.centralWidget().setStyleSheet(CONFIG.look['stylesheets']['tooltip'])
		self.__debug('call super show')

		if hasattr(self.config_global, 'OVERRIDE_offset_window'):
			from random import randint
			self.move(self.pos().x() + randint(1, 200),
			          self.pos().y() + randint(1, 100))
			#delattr(self.config_global, 'OVERRIDE_offset_window')

	def _afterShow(self):
		print 'Started Qshot in %s seconds' % round(time.time()-TOTAL_TIME,1)
		print '-'*80
		del(self.BUILDING_WINDOW)
		SPLASH.hide()

		if self.gui.noteCountLabel._noteCount[1]:
			self.show_info_popup('You have %i unread notes'%self.gui.noteCountLabel._noteCount[1], 9000)

		# Repaint the window in order to show it before load starts -
		# QtGui.QApplication may cause crashing
		self.repaint()

		page = self.currentPage()
		if hasattr(page, '_initialLoad'):
			# Page._initialLoad is always called after page has been build, but while
			# actual gui is still being built, we delay loading data, so we have to call
			# initial_load again from here
			page._initialLoad()
			self.setCursor(Qt.ArrowCursor)
			page._initialLoadDone = True


	def __signals(self): pass

	def _setupSignals(self):
		if hasattr(self, 'DATABASE_ERROR'):
			return
		self.__debug('QshotWindow > super')
		super(QshotWindow, self).initSlots()
		self.__debug('super > QshotWindow')

		self.gui.projectMenu.project_menu_changed.connect(self.setProject)

		self.gui.logoButton.clicked[bool].connect(self.pageLoader.toggleProject)
		self.gui.logoButton.setStyleSheet('background-color: transparent')

		self._setupHotkeys()

		# signals connected and received from children. Decrepating
		self._sig_rcv_show_info_popup.connect(self.show_info_popup)
		self._sig_rcv_hide_info_popup.connect(self.hide_info_popup)


	def _hideThings(self):
		# Bug: self.parts_of_gui_hidden is an app wide setting; should be page specific
		page_layout = self.currentPage().GUI.page_layout
		showhide = not self.parts_of_gui_hidden

		for name in ('centerSplitter_bottomWidget', 'mainSplitter_rightWidget'):
			widget = page_layout[name]
			if widget:
				if self.parts_of_gui_hidden:
					widget.show()
				else:
					widget.hide()
		self.parts_of_gui_hidden = not self.parts_of_gui_hidden

	def setFontSize(self, x=''):
		cnf = self.config_global
		DEFAULT_SIZE = 11
		if (x == '-' and  cnf.fontSize==DEFAULT_SIZE+1)\
		   or (x == '+' and cnf.fontSize==DEFAULT_SIZE-1):
			x = 'restore'

		if x in (-1, '', 'restore'):
			styleSheet = self.pages.styleSheet()
			if styleSheet:
				styleSheet = styleSheet.replace('font-size:%ipx' % cnf.fontSize, '')
				self.pages.setStyleSheet(styleSheet)
			cnf.fontSize = None
		else:
			if x and not cnf.fontSize:
				cnf.fontSize = DEFAULT_SIZE
			if x=='+':
				cnf.fontSize += 1
			elif x=='-':
				cnf.fontSize -= 1

			if cnf.fontSize:
				self.pages.setStyleSheet('font-size:%ipx' % cnf.fontSize)


	def _setupHotkeys(self):
		# we just use functions instead of lambdas a few places so we can set breakpoint
		def seqPromp(*x):
			page = self.currentPage()
			if hasattr(page, 'set_focus_searchfield'):
				page.set_focus_searchfield()

		def open_dir(*x):
			page = self.currentPage()
			if hasattr(page, 'cmd_open_dir'):
				page.cmd_open_dir()

		def hotkey_pressed(key):
			# pass on to current page
			page = self.currentPage()
			if hasattr(page, '_on_hotkey_pressed'):
				page._on_hotkey_pressed(key)

		def escPressed(*x):
			if self.gui.launcher and self.gui.launcher.isVisible():
				self.gui.launcher.hide()
			else:
				hotkey_pressed('esc')

		def clear_grid_selection():
			page = self.current_page()
			if hasattr(page, 'GRID'):
				page.GRID.CONTROLLER.clearSelection(True)


		self._hotkeyActions = [
		    ('Ctrl+Space', lambda: self.cmd_play(),     'Play all in Rv'),
		    ('Space',      lambda: self.cmd_play(True), 'Play selected in Rv'),

		    ('`',      lambda: self._hideThings(),   'Only show shit'),
		    ('|',      lambda: self._hideThings(),   'Only show shit'), # same as ` on Norwegian keyboards

		    #('Ctrl+Left',  lambda: self.pageLoader.go(-1)(), 'Go to previous sequence (left arrow button)'),
		    #('Ctrl+Right', lambda: self.currentPage().set_sequence_next(), 'Go to next sequence (right arrow button)'),

		    ('Alt+Left',  lambda: self.pageLoader.go(-1), 'Go to previous page'),
		    ('Alt+Right', lambda: self.pageLoader.go(1), 'Go to previous page'),

		    ('-','-','-'),
		    #('F',          seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    ('Ctrl+F',     seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    #('Q',          seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    #('O',          open_dir, 'Open folder'),
		    ('Ctrl+O',     open_dir, 'Open folder'),
		    ('-','-','-'),

##		    ('Alt+1',      lambda: self.currentPage().set_step(1), 'Select first pipeline step in step menu'),
##		    ('Alt+2',      lambda: self.currentPage().set_step(2), 'Select second pipeline step in step menu'),
##		    ('Alt+3',      lambda: self.currentPage().set_step(3), 'Select third pipeline step in step menu'),
##		    ('-','-','-'),

		    ('Alt+A',      lambda: self.setPage('Asset'    , self.project), 'Go to Asset page'),
		    ('Alt+Q',      lambda: self.setPage('Sequence' , self.project), 'Go to Sequence page'),
		    ('Alt+S',      lambda: self.setPage('Shot'     , self.project), 'Go to Shot page'),
		    ('Alt+T',      lambda: self.setPage('Task'     , self.project), 'Go to Task page'),
		    ('Alt+N',      lambda: self.setPage('Note'     , self.project), 'Go to Note page'),
		    ('Alt+V',      lambda: self.setPage('Version'  , self.project), 'Go to Version page'),
		    ('Alt+K',      lambda: self.setPage('Take'     , self.project), 'Go to Take page'),
		    ('Alt+G',      lambda: self.setPage('Assetfile', self.project), 'Go to Gallery page'),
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

		    ('Ctrl++',     lambda: self.setFontSize('+'), 'Increase Font Size'),
		    ('Ctrl+-',     lambda: self.setFontSize('-'), 'Decrease Font Size'),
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
			self.currentPage()._set_thumbnail_size(sz)

	def _on_data_loaded(self, data):
		self.__debug('Main emit signal_data_loaded')
		self.signal_data_loaded.emit(data)
		self.statusbar_contents.set_info('', self.currentPage())

##	def mousePressEvent(self, event): # doesnt work with Qlaunch hiding
##		super(QshotWindow, self).mousePressEvent(event)
##		if self.gui.launcher and self.gui.launcher.isVisible():
##			self.gui.launcher.hide()

	def __pages(self):
		pass

	def setProject(self, project=None, setPage=True):
		self.pageLoader.setProject(project, setPage)

	def setPage(self, pageType, project=None, setProject=True,
	            after_switch_args=None, add_to_history=True, clear=False,
	            processEvents=None, select_initial_entity=None, caller='MainWindow'):
		kwargs = locals().copy(); del(kwargs['self'])
		return self.pageLoader.setPage(**kwargs)

	def currentPage(self):
		return self.pageLoader.page()

	def page(self):
		#print 'DEPRECATED METHOD: page()'
		return self.pageLoader.page()

	def reload_page(self):
		self.pageLoader.reloadPage()


	def setDirtyPage(self, page_type, projectname):
		"""This is only used right now to update the sequence page when the user
		selects a sequence thumbnail in the shot page - and when adding stiff to
		the project gallery. Quick hack that ought to be implemented in a much
		better way"""
		self.pageLoader.setDirtyPage(page_type, projectname)

	def pasteLink(self, url=''):
		self.pageLoader.pasteLink(url)

	#---------------------------------------------------------------------------

	def __save_restore_setting(self):
		pass

	def showEvent(self, event):
		super(QshotWindow, self).showEvent(event)
		# silly hack shit
		width, height = self.width(), self.height()
		self.resize(width, height-1)
		qshot.startup._update_session_info('result', 'started')

	def closeEvent(self, event):
		self.__debug('')
		self.settingsWrite()
		if 'python' not in qshot.EXECUTABLE:
			event.ignore()
			self.hide()
		else:
			event.accept()
			qshot._update_session_info('result', 'closed')
			if SYS_EXIT:
				sys.exit(0)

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
		self.setFontSize()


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
		page = self.currentPage()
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
		if what == 'snarke-telefon':
			print '_command_delegator: Yes, I got the signal'
			return
		if what == 'show_qtake':
			import qshot.entities.take.page.take_actions as take_actions
			reload(take_actions)
			gui = take_actions.show_qtake_ONE_AND_ONLY(self, **args)
			import weakref
			self.CHILD_WINDOWS_this_is_it_FUCK_YEAH.append(weakref.proxy(gui))

		elif what in ('after_take_edited',
		              'after_shoot_finished','after_shoot_approved'):
			import qshot.entities.shot.page.shot_actions as shot_actions
			shot_actions.after_shoot_finished(self)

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
			if self.currentPage().page_type == 'Shot':
				page = self.currentPage()
			else:
				page = self.setPage(self.project, 'Shot',
					                 setProject = True,
					                 processEvents = False,
					                 clear = True,
				                     after_switch_args = {'cancel_initial_load': True})

			seqs = [q for q in args['sequences']]
			page.sidebar.clear()
			page.sidebar.accordions['seqlist'].setShowClearButton(True, repaint=True)

			page.sidebar.boxes['seqlist'].content.selectEntListShit(seqs)
			page.load(caller='jump_to')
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
			page = self.currentPage()
			if page.page_type == entity_type and page.projectname==projectname\
			   and entity_type=='Shot':
				page.sidebar._change_task_status2(steps_statuses)

		elif what=='page_selected':
			if self.__dict__.get('BUILDING_WINDOW'):
##				# dont run this when gui is still being built
				return
			# todo: How does this work w page being built
			page = self.currentPage()
			projectname = ''
			if page not in ('Project','Task','Note','People'):
				projectname = self.project['name']
			import qshot
			self.setWindowTitle('Qshot %s - %s %ss' \
			                    % (qshot.__version_string__.replace('_', ' '),
			                       projectname, self.currentPage().page_type))
			self.settingsWrite()

		elif what == 'pasteLink':
			self.pasteLink()


		elif what == 'setDirtyPage':
			self.pageLoader.setDirtyPage(**args)

		elif what == 'setFontSize':
			self.setFontSize(args)


	def _setup_database_error_callbacks(self):
		def exception_callback_hack(what, err):
			misc.show_database_error(self, what, err)
		import qshot.sql.base as b
		b.EXCEPTION_CALLBACK = exception_callback_hack


	# NO CHROME SHIT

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




_INSTANCE = None

def main(exec_=True, show=None, args=None):
	qshot.startup._save_session_info()
	if show is None:
		show = exec_
	args = args or []
	if len(sys.argv)>1:
		args.extend(list(sys.argv[1:]))
	args.append('load:Shot/21716')
	loadEntity = []
##	for a in args:
##		if a.startswith('load:'):
##			loadEntity = a.split('load:')[1].split('/')
##			loadEntity = loadEntity[0], int(loadEntity[1])
	global _INSTANCE
	if 'maya' in sys.executable.lower():
		if _INSTANCE:
			_INSTANCE.show()
		else:
			import weakref
			gui = QshotWindow.launch(dark = config_gui.SCHEME=='dark',
			                         sysexit = SYS_EXIT,#'cProfile' not in args,
			                         clear_settings = 'clear_settings' in args)
			_INSTANCE = weakref.proxy(gui)
			print 'qshot.gui.main._INSTANCE:', _INSTANCE
	else:
		# Just testing alternative style. Not compatible at all
		# https://github.com/ColinDuquesnoy/QDarkStyleSheet
		"""
		app = QtGui.QApplication.instance()
		sys.path.append(r'S:\pipeline\resources\python\pyqt\QDarkStyleSheet')
		import qdarkstyle
		app.setStyleSheet(qdarkstyle.load_stylesheet(pyside=True))
		gui = QshotWindow()
		gui.show()
		app.exec_()
		"""
		gui = QshotWindow.launch(dark=config_gui.SCHEME=='dark',
		                         loadEntity = loadEntity,
		                         exec_ = exec_,
		                         show = show,
		                         sysexit = SYS_EXIT,
		                         clear_settings='clear_settings' in args)
	return gui



class PageLoader(object):
	__debug  = _loggers.register_logger(_LOGNAME+'.PageLoader').debug
	def __init__(self, window):
		self.w = window
		self.history = []
		self.history_current = 0

	def setProject(self, project=None, setPage=True):
		w = self.w
		self.__debug('')
##		w.statusbar_contents.set_info('', 'setProject')
		if not project:
			project = w.project or w.config_global['initial_project']
			self.__debug('project:'+project['code'])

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
			#self.__debug('call self.page().setPage(%s, %s)' % (project['code'], curentPage.page_type))
			curentPage = self.page()

			if curentPage is None:
				self.__debug('')
				print('ERROR: curentPage not set; can\'t set project')
				return
			if curentPage.page_type in ('User', 'Render', 'Machines'):
				self.__debug('')
				pass # single page (use setting)
			elif curentPage.page_type in ('Project', 'Task', 'MyTasks',
			                                'Note', 'User', 'Help', 'Ticket'):
				self.__debug('')
				self.setPage('Overview', project)
			else:
				self.__debug('')
				self.setPage(curentPage.page_type, project)

		if hasattr(w, 'url_field'):
			w.url_field.setText('p=%s'%project['id'])

		if w.projectname=='solan':
			w.gui.pageLink_Take.show()
			w.gui.pageLinkSep_Take.show()

		w.signal_project_changed.emit(project)


	def setPage(self, pageType, project=None, setProject=True,
	            caller='PageLoader', addToHistory=True, **kwargs):
		"""Now, THIS is the way to do it"""
		if pageType == 'Take': # merge june
			pageType = 'Shot'
			print 'TAKE PAGE NO WORKIE'

		if caller=='PagesMenu':
			self.w.gui.setCheckedLink('Pages', True)
		else:
			self.w.gui.setCheckedLink(pageType, True)
		project = project or self.w.project
		if isinstance(project, basestring):
			project = CONFIG.default_projects[project]
		if setProject: # todo 2015-04-09: Check if this resets already set project
			self.setProject(project, setPage=False)

		try:
			currPage = self.page()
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
##		#self.history_current = -1
##		if not self.history or self.history[-1] != (pageType, project):
##			self.history.append((pageType, project))

		if self.history_current != -1:
			self.history = self.history[:self.history_current+1]
			self.history_current = -1
		if not self.history or self.history[-1] != (pageType, project):
			self.history.append((pageType, project))

		tip = []
		for i,h in enumerate(self.history):
			tip.append('%i: %s/%s' % (i,h[0],h[1]['code']))
		self.w.gui.nextButton.setStyleSheet('color:yellow;margin')
		self.w.gui.previousButton.setStyleSheet('color:yellow')
		self.w.gui.nextButton.setToolTip('\n'.join(tip))
		self.w.gui.previousButton.setToolTip('\n'.join(tip))

	def go(self, where):
		self.__debug('history_go')
		if (self.history_current, where) == (-1, 1):
			return
		#try:
		page, project = self.history[self.history_current + where]
		#except:
		#	return
		print '%s/%s -- %s/%s' % (self.history_current + where, len(self.history), project, page)
		self.setPage(page, project, addToHistory=False)
		self.history_current = self.history_current + where


	def page(self):
		return self.w.pages.currentPage()

	def reloadPage(self):
		self.w.pages.currentPage().GRID.reload()


	def setDirtyPage(self, page_type, projectname):
		"""This is only used right now to update the sequence page when the user
		sets a sequence thumbnail in the shot page - and when adding stuff to
		the project gallery. Quick hack that ought to be implemented in a much
		better way"""
		page = self.w.pages[page_type].get(projectname)
		if page:
			page.reloadGrid('setDirtyPage', busyCursor=False)


	def _setInitialPage(self):
		# add the initial page
		initial_page = self.w.config_global.get('initial_page')
		initial_page = 'Shot'
##		if w.gui._note_count[1]:
##			if initial_page!='Help':
##				initial_page = 'Note'
##			#self.w.show_info_popup('You have %i unread notes'%w.gui._note_count[1], 10)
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
		self.setPage(initial_page)

	def pasteLink(self, url=''):
		url, valid = QtGui.QInputDialog.getText(self.w, 'Paste Url', 'Paste Url:',
		                                        QtGui.QLineEdit.Normal, '')
		if valid:
			print url


	def toggleProject(self, *x):
		self.__debug('')
		default = CONFIG.default_projects['hakkebakke']
		alternate = CONFIG.default_projects['solan2']
		if self.w.projectname not in (default['code'],alternate['code']):
			self.setProject(default)
		elif self.w.projectname==alternate['code']:
			self.setProject(default)
		else:
			self.setProject(alternate)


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


def _run_with_rollbar(exec_=True):
	qshot.ROLLBAR = True
	try:
		if Path('c:/qvisten_pipeline/qshot-dev/external/').exists():
			sys.path.append('c:/qvisten_pipeline/qshot-dev/external/')
		else:
			sys.path.append('c:/qvisten_pipeline/qshot/external/')
		environment = qshot.get_environment()
		version = qshot.__detailed_version__
		version = '2.3.9-b'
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

	gui = main(exec_=exec_)
	return gui

class Wrapper(object):
	def __init__(self, window):
		w = self.window = window
		self.globalConfig = w.config_global
		self.pageManager = w.pages
		self.header = w.gui
		self.headerWidget = w.gui.widget

	@property
	def project(self):
		return self.window.project

	@property
	def page(self):
		return self.window.currentPage().wrapper

ROLLBAR = False
if __name__=='__main__':
	if ROLLBAR:
		_run_with_rollbar()
	else:
		gui = main()

##if __name__=='__main__':
##	COVERAGE = 1
##	if COVERAGE:
##		import coverage
##		from qshot import Path
##		cov_dir = Path(__file__).parent.parent / 'coverage'
##		cov_dir.mkdir()
##		cov_dir = str(cov_dir)
##		cov = coverage.coverage()
##		cov.start()
##	app = QtGui.QApplication([])
##	gui = QshotWindow()
##	gui.show()
##	app.exec_()
##
##	if COVERAGE:
##		cov.stop()
##		cov.html_report(directory=cov_dir,
##		                omit=r'C:\qvisten_pipeline\qshot-dev\external*')
##		Path(cov_dir, 'index.html').startfile()
