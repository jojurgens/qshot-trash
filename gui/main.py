# -*- coding: utf-8
# QObject::installEventFilter(): Cannot filter events for objects in a different thread.
# todo: rulletrappen manus quotes formatting paste error q6

import os, sys, time
TOTAL_TIME = time.time()
import pprint
print __file__ + '\n'

#prinxt '\n'.join(sys.path)

# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

SHOW_DEBUG_TEXT = False
NO_CHROME = True # dont show window titlebar

if any([x.lower() in sys.executable.lower() for x in ('maya','nuke','hiero')]):
	NO_CHROME = False

# ------------------------------------------------------------------------------
import qshot.qt
from qshot.qt import QtCore, QtGui, Qt, __version__

import qshot
from qshot.gui.splashscreen import SPLASH
SPLASH.showMessage('Loading Scripts', True)
import qshot.config as CONFIG
import qshot.gui._imports
if CONFIG.SCHEME=='white':
	import qshot.gui.ui.qshot_white_ui as qshot_ui
else:
	import qshot.gui.ui.qshot7_ui as qshot_ui
from qshot.lib.qpath import Path
import qshot.qt.window as qtwindow
import qshot.qt.icons as qicons
import qshot.gui.main_pages
import qshot.gui.misc as misc
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

# ==============================================================================

class GlobalSignals(QtCore.QObject):
	hk_space = QtCore.pyqtSignal()
	hk_control_space = QtCore.pyqtSignal()
	hk_control_s = QtCore.pyqtSignal()
	hk_control_n = QtCore.pyqtSignal()
	hk_control_s = QtCore.pyqtSignal()

	signal_entities_created = QtCore.pyqtSignal(str, list)

	#global_hotkey_signal = QtCore.pyqtSignal(str)


class QshotWindow(qtwindow.MainWindow):
	_app_id = ('qScripts','qShot_%s%s' \
	           % (qshot.__version__, ('', '_maya')['maya' in sys.executable]))

	#windowIcon = qicons.film.iconfinder_1381020712_konqsidebar_mediaplayer2
	windowIcon = qicons.film.clapper_blue

	__debug = qshot.loggers.register_logger(_LOGNAME+'.QshotWindow').debug
	__signal = qshot.loggers.register_logger(_LOGNAME+'.QshotWindow.signals').warn
	__error = qshot.loggers.register_logger(_LOGNAME+'.QshotWindow').error

	_sql_error = ''

	# signals that are connected to and fired from children
	_sig_rcv_show_info_popup = QtCore.pyqtSignal(list, int)
	_sig_rcv_hide_info_popup = QtCore.pyqtSignal()

	signal_view_selection_changed       = QtCore.pyqtSignal(object, object, list)
	signal_after_view_selection_changed = QtCore.pyqtSignal(object, object, list)
	signal_view_doubleclicked  = QtCore.pyqtSignal(object, object)
	signal_project_changed    = QtCore.pyqtSignal(dict)
	signal_data_loaded        = QtCore.pyqtSignal(list)
	#_global_signals = GlobalSignals()

	def __init__(self,
	             parent=None,
	             classes = None,
	             projectname='',
	             seqname='',
	             step='',
	             columns=None,
	             FUCK_YEAH = False,
	             no_chrome = NO_CHROME,
	             **kwargs):
		self.__debug('START')
		self.SHITSTUFF_HIDDEN = False
		self.DICT = self.__dict__
		tm = time.time()

		if not hasattr(QtGui.QApplication.instance(), 'dark'):
			QtGui.QApplication.instance().dark = True
		#if not hasattr(QtGui.QApplication, 'dark'):
		#	QtGui.QApplication.instance().dark = True

		if kwargs:
			print 'QshotWindow kwargs:', kwargs

		QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, True) # don't animate combo dropdown
		# self.viewport().setAttribute(Qt.WA_AlwaysShowToolTips)#self.viewport().setAttribute(Qt.WA_AlwaysShowToolTips)

		self.classes = classes or {}
		#self.BETA = True
		self.no_chrome = no_chrome
		sql_error = None#self._test_sql_connection() # empty if everything okay
		self._unMaximisedSize = None

		self.popup = None
		self.project = None
		self.projectname = ''

		self.config_global = Config(self)

		# INIT SUPER
		qtwindow.MainWindow.__init__(self, parent, **kwargs)
		if CONFIG.look['colors']['MainWindow']:
			self.setStyleSheet(CONFIG.look['colors']['MainWindow'])

		# window things
		self.setWindowTitle(qshot.__window_title__)

		# select what to show initially
		self.set_project(set_page=False)
		self._set_initial_page()

		SPLASH.showMessage('QshotWindow: %s seconds' % round(time.time()-tm, 4))


	def toggleMaximize(self, *x):
		desktop = QtGui.QApplication.desktop()
		geometry = desktop.screenGeometry(self.gui.widget)
		availableGeometry = desktop.availableGeometry(self.gui.widget)

		if self._unMaximisedSize:
			siz = self._unMaximisedSize
			self.move(siz[2], siz[3])
			self.resize(siz[0], siz[1])
			self._unMaximisedSize = None
		else:
			self._unMaximisedSize = self.width(), self.height(), self.x(), self.y()
			#availableGeometry = QtGui.QApplication.desktop().availableGeometry()
			self.move(geometry.x(), geometry.y())
			self.resize(availableGeometry.width(), availableGeometry.height())


	def setupUi(self, parent):
		self.__debug('')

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

			border_color = [(30,30,30),(130,130,130)][CONFIG.SCHEME=='white']
			pen = QtGui.QPen(QtGui.QColor(*border_color))
			pen.setWidth(1)
			painter.setPen(pen)

			painter.drawLine(x, y, x, h) # left
			painter.drawLine(w-1, y, w-1, h) # right
			painter.drawLine(x, h-1, w, h-1) # bottom

			painter.save()
			painter.restore()


	def setup_pages(self):
		self.pages = qshot.gui.main_pages.Pages(self.gui.centralwidget,
	                                            config_global = self.config_global,
		                                        app_id = self._app_id)

		self.pages.signal_data_loaded.connect(self._on_data_loaded)
		self.pages.signal_data_loaded.connect(lambda *x:self.signal_data_loaded.emit(*x))

		self.pages.signal_view_selection_changed.connect(self.on_view_selection_changed)
		self.pages.signal_view_selection_changed.connect(lambda *x:self.signal_view_selection_changed.emit(*x))
		self.pages.signal_view_doubleclicked.connect(lambda *x:self.signal_view_doubleclicked.emit(*x))

		self.pages.signal_go_to_project.connect(self.set_project)
		self.pages.signal_set_window_title.connect(self.statusbar_contents.set_info)
		self.pages.signal_set_url.connect(self.set_url)
		self.pages.signal_database_error.connect(
		    lambda err: misc.show_database_error(self, err))
		self.pages.signal_set_dirty.connect(self.set_dirty)
		self.pages.set_pagebuttons_checkstate.connect(self.gui._set_pagebuttons_checkstate)
		self.pages.signal_show_message.connect(self.show_message2)
		self.pages.signal_show_info_popup.connect(self.show_info_popup)


	def __build(self): pass

	def set_dirty(self, args):
		# maybe move to main_pages?
		page = self.pages.pages[args['page_type']].get(args['projectname'])
		if page:
			page.GRID.reload('set_dirty', busyCursor=False)


	def show(self):
		self.__debug('')

		self.centralWidget().setStyleSheet("""QToolTip {
				                                 background-color: rgb(200,200,200);
		                                         color: black;
		                                         white-space:pre;
		                                         border: black solid 1px
		                                         }""")
		self.__debug('call super show')
		self.showNormal()

		QtGui.QApplication.processEvents()
		self.shown = True # decrepate?

		SPLASH.hide()
		print 'Loaded qShot in %s seconds' % round(time.time()-TOTAL_TIME,1)
		print '-'*80

		page = self.current_page()

		if page.config_page['auto_load']:
			page.load(None, _caller='_after_page_selected()')
			page.config_page['auto_load'] = -1

	if SHOW_DEBUG_TEXT:
		# not in use - should decrepate, but maybe we'll decide to use it again
		def set_debug_text(self, text=''):
			if text:
				self.debug_label.setText(text)
			elif text is False:
				self.debug_label.setText('')
			else:
				model = self.current_page().model()
				self.debug_label.setText('sorting: %s, grouping: %s' \
			                          % (model.modelSortConfig, model.modelGroupBy))
				##		'colname: %s - sortBy: %s/%s: %s, sortTaskBy: %s' \
				##		                % (colname, model.modelSortBy[0],
				##		                   ('asc','desc')[model.modelSortBy[1]==Qt.DescendingOrder],
				##		                   model.modelSortBy[0],
				##		                   model.modelSortConfig))
	else:
		def set_debug_text(self, text=''):
			pass


	def set_url(self, YEAH): # not implemented - keep for future use
		if hasattr(self, 'url_field'):
			self.url_field.setText(str(YEAH))
			self.url_field.setToolTip('<pre>%s</pre>'%pprint.pformat(YEAH))


	def __slots(self): pass

	def initSlots(self):
		#self.signals_slots = Connections(self)
		self.__debug('QshotWindow > super')
		super(QshotWindow, self).initSlots()
		self.__debug('super > QshotWindow')

		for typ in ('Home', 'Project', 'MyTasks', 'User', 'Note',
		            'Overview', 'Asset', 'Sequence', 'Shot', 'Task', 'Version',
		            'Cut', 'Take'):
			button = getattr(self.gui, 'pageLink_'+typ, None)

			if button:
				callback = lambda x, t=typ: self.pages.set_page(self.projectname, t)
				button.clicked[bool].connect(callback)

		self.gui.projectMenu.project_menu_changed.connect(self.set_project)
		#self.gui.

		# such ugly hackshit, haha


		def _toggle_project(*x):
			pelle = self.projectMenu.projects[324]
			solan = self.projectMenu.projects[213]
			if self.project['code'] not in ('solan','pelle2'):
				self.set_project(pelle)
			elif self.projectname=='solan':
				self.set_project(pelle)
			else:
				self.set_project(solan)
		self.gui.logoButton.clicked[bool].connect(_toggle_project)

		self.initHotkeys()

		# signals connected and received from children
		self._sig_rcv_show_info_popup.connect(self.show_info_popup)
		self._sig_rcv_hide_info_popup.connect(self.hide_info_popup)


	def hide_shitstuff(self):
		if not hasattr(self, 'SHITSTUFF_HIDDEN'):
			self.SHITSTUFF_HIDDEN = False
		page_layout = self.current_page().page_layout
		showhide = not self.SHITSTUFF_HIDDEN

		for name in ('_splitter_center__bottom_frame', '_widget_right'):
			widget = page_layout[name]
			if widget:
				if self.SHITSTUFF_HIDDEN:
					widget.show()
				else:
					widget.hide()
		self.SHITSTUFF_HIDDEN = not self.SHITSTUFF_HIDDEN


	def initHotkeys(self):
		# we just use functions instead of lambdas a few places so we can set breakpoint
		def seqPromp(*x):
			from qshot import Path
			Path().COUNT()
			page = self.current_page()
##			if page.page_type=='Shot':
##				self.current_page()._set_seq_combo_focus()
##			elif page.page_type=='Project':
			page.set_focus_searchfield()

		def open_dir(*x):
			page = self.current_page()
			#paths = [e['path_root'] for e in page.grid.get_selected_entities2()]
			page.cmd_open_dir()

		def hotkey_pressed(key):
			# pass on to current page
			self.current_page()._on_hotkey_pressed(key)

		def clear_grid_selection():
			self.current_page().GRID.CONTROLLER.clearSelection()


		self.hotkey_actions = (
		    ('Ctrl+Space', lambda: self.cmd_play(),     'Play all in Rv'),
		    ('Space',      lambda: self.cmd_play(True), 'Play selected in Rv'),

		    ('`',      lambda: self.hide_shitstuff(),   'Only show shit'),
		    ('|',      lambda: self.hide_shitstuff(),   'Only show shit'), # same as ` on Norwegian keyboards

		    ('Ctrl+Left',  lambda: self.current_page().set_sequence_prev(), 'Go to previous sequence (left arrow button)'),
		    ('Ctrl+Right', lambda: self.current_page().set_sequence_next(), 'Go to next sequence (right arrow button)'),

		    ('-','-','-'),
		    ('F',          seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    ('Ctrl+F',     seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    ('Q',          seqPromp, 'Set focus to Search Field. (Type Q, then a sequence number and hit tab or enter)'),
		    ('O',          open_dir, 'Open folder'),
		    ('Ctrl+O',     open_dir, 'Open folder'),
		    ('-','-','-'),

		    ('Alt+1',      lambda: self.current_page().set_step(1), 'Select first pipeline step in step menu'),
		    ('Alt+2',      lambda: self.current_page().set_step(2), 'Select second pipeline step in step menu'),
		    ('Alt+3',      lambda: self.current_page().set_step(3), 'Select third pipeline step in step menu'),
		    ('-','-','-'),

		    ('Alt+A',      lambda: self.pages.set_page('', 'Asset'),   'Go to Render page'),
		    ('Alt+Q',      lambda: self.pages.set_page('', 'Sequence'), 'Go to Sequence page'),
		    ('Alt+S',      lambda: self.pages.set_page('', 'Shot'),     'Go to Shot page'),
		    ('Alt+V',      lambda: self.pages.set_page('', 'Take'),     'Go to Take page'),
		    ('-','-','-'),

		    #('F1',         self.show_help, 'Show Help'),
		    ('F5',         self.reload_page, 'Reload'),
		    #('Ctrl-R',     reload_page, 'Reload'),
		    ('-','-','-'),

		    ('Esc', clear_grid_selection, 'Deselect rows'),
		    ('Backspace',  lambda: self.__debug('CLEAR_LOGVIEW!'), 'Debug stuff'),

		    ('Ctrl+S',     lambda: hotkey_pressed('Ctrl+S'), ''),
		    ('Ctrl+N',     lambda: hotkey_pressed('Ctrl+N'), ''),
		    ('Ctrl+R',     lambda: hotkey_pressed('Ctrl+R'), ''),
		    ('Ctrl+D',     lambda: hotkey_pressed('Ctrl+D'), ''),
		    ('Ctrl+E',     lambda: hotkey_pressed('Ctrl+E'), ''),
		)

		# hotkey actions
		for hotkey, callback, x in self.hotkey_actions:
			if hotkey=='-' or callback is None:
				continue
			action = QtGui.QAction(self)
			action.setShortcut(hotkey)
			action.triggered.connect(callback)
			self.addAction(action)

		def set_thumbnail_size(sz):
			self.__debug('set_thumbnail_size %i'%sz)
			self.current_page()._set_thumbnail_size(sz)


##	def keyPressEvent(self, event):
##		super(QshotWindow, self).keyPressEvent(event)
##		prinxt 'keyEvent', (event.type(), event.key(), event.modifiers(), event.text(),
##		       event.isAutoRepeat(), event.count())

	def _on_data_loaded(self, data):
		self.statusbar_contents.set_info('')
		self.signal_data_loaded.emit(data)

	def __pages(self):
		pass

	def set_project(self, project=None, set_page=True):
		self.__debug('')
		#self.statusbar_contents.set_info('', 'set_project')
		if project:
			self.__debug('project is '+project['code'])
		else:
			project = self.project or self.config_global['initial_project']
			self.__debug('project:'+project['code'])

		self.projectname = project['code']
		self.project = project

		self.gui._update_projectbutton(project)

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
			elif current_page.page_type in ('Project', 'Task', 'User'):
				self.__debug('')
				self.pages.set_page(project['code'], 'Overview')
			else:
				self.__debug('')
				self.pages.set_page(project['code'], current_page.page_type)

		if hasattr(self, 'url_field'):
			self.url_field.setText('p=%s'%project['id'])

		self.signal_project_changed.emit(project)

	def set_page(self, projectname, page_type):
		self.pages.set_page(projectname, page_type)

	def current_page(self):
		return self.pages.current_page()

	def reload_page(self):
		self.current_page().GRID.reload()

	def _set_initial_page(self):
		# add the initial page
		if 'rv' in sys.executable:
			initial_page = 'Shot'
		else:
			initial_page = self.config_global.get('initial_page')# or  # default initial page> move
			if 'maya' in sys.executable and not initial_page:
				# maya silliness: default value isnt used
				initial_page = 'Project'
			if initial_page=='Task':
				initial_page = 'MyTasks' # hahaha
		if initial_page=='emptyWidget':
			initial_page = 'Help'
		self.__debug('set initial page: %s' % initial_page)
		self.pages.set_page(self.projectname, initial_page)

	#---------------------------------------------------------------------------

	def __save_restore_setting(self):
		pass

	def showEvent(self, event):
		super(QshotWindow, self).showEvent(event)
		# silly hack shit
		width, height = self.width(), self.height()
		self.resize(width, height-1)
		QtGui.QApplication.processEvents()


	def closeEvent(self, event):
		self.__debug('')
		self.config_global.save()
		sys.exit()


	def settingsWrite(self):
		# override MainWindow method - this is handled by Config, which is called directly from closeEvent
		pass


	def restore_settings(self):
		self.__debug('')
		self.config_global.restore()
		QtGui.QMessageBox.information(self.gui.centralwidget,
		                              'Restored grid defaults',
		                              'Restart qShot to see changes',
		                              QtGui.QMessageBox.Ok)


	def restoreWindowSettings(self):
		cnf = self.config_global['main_window']
		if cnf['geometry']:
			self.restoreGeometry(cnf['geometry'])
			self.restoreState(cnf['state'], 1)
		else:
			self.resize(1300, 1000)


	#---------------------------------------------------------------------------
	def __show_stuff(self):
		pass


	def show_info_popup(self, message, timeout=4000):
		self.__debug('')
		if timeout<100:
			print 'timeout is in microseconds, you monkey'
		from qshot.qt.gpl.message import PopupMessageWidget
		if isinstance(message, (list,tuple)):
			message = '<br>'.join(message)

		parent = self.gui.top_navBar_scrollAreaWidgetContents#.centralWidget()
		if not self.popup:
			self.popup = PopupMessageWidget(parent)

		self.popup.showMessage(message, timeout=timeout)

		left_pos = (parent.width()/2) - (self.popup.width()/2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, 10))

		QtGui.QApplication.processEvents()
		print 'show_info_popup', message, timeout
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
		for hotkey, x, text in self.hotkey_actions:
			if hotkey=='-':
				html += '</table><hr color=grey><table>'
				#html += '</table><table style="color: grey" width=100%><tr><td></td></tr><table>'
			else:
				html += '<tr><td width=100>%s</td><td>%s</td></tr>' % (hotkey, text)
		html += '</table>'
		self.textWindow('Help', html, font='')


	def on_view_selection_changed(self, page, view, selected):
		#self.__debug('on_view_selection_changed()')
		self.statusbar_contents.set_info('', page)
		self.set_debug_text()

	#---------------------------------------------------------------------------

	def __commands(self):
		pass


	def cmd_play(self, slected_only=False):
		self.__debug('')
		page = self.current_page()
		if hasattr(page, 'cmd_play'):
			page.cmd_play(slected_only)
		else:
			print '%s pages do not support playback'%page.page_type


from qshot.lib.dicts import DictMixin
import qshot.qgrid.config as qgrid_config
class Config(DictMixin):
	__shared_state = {}
	__debug = qshot.loggers.register_logger(_LOGNAME+'.Config').debug

	_defaults = {
        'initial_page':  CONFIG.default_page,
        'initial_project': CONFIG.default_project,
	    'widgets': {},
        'main_window': {
            'geometry': None,
            'state': None
        },
        'playback': {
            'fullscreen': False,
            'format':    'proxy',
            'audio':      True,
            'rvpush':     'set',
	        'audio_offset': 0
        },
	    'task_display': {
	        'show_assigned_waiting': False,
	        'show_unassigned_waiting': False,
	        'show_assigned_omit': False,
	        'show_unassigned_omit': False,
	        'show_time_range': True}
    }

	def __init__(self, parent):
		self.__dict__ = self.__shared_state
		if self.__shared_state:
			return
		self.__debug('')

		self._parent = parent
		self.get_saved_settings()
		self.set_defaults()

		self.playback['audio_offset'] = 0

		# temp hack: force update of gridDefaults, since they've just changed
		# Todo: Merge new settings into saved settings
		#self.gridDefaults = self._defaults['gridDefaults']

	def get_saved_settings(self):
		self.__debug('')
		tm = time.time()

		qsettings = QtCore.QSettings(*qshot.__id__)
		settings = dict((k, qsettings.value(k)) for k in qsettings.allKeys())
		settings.pop('gridDefaults', None)

		if settings.get('last_version_used') != qshot.__version_code__:
			settings.pop('initial_page', None)
			settings['last_version_used'] = qshot.__version_code__

		self._saved_settings = settings

		self.__dict__.update(settings)
		self.__debug('Read settings in %s seconds'%round(time.time()-tm, 4))


	def set_defaults(self):
		self.__debug('')
		def set_values(slef, values):
			for k, v in values.items():
				if k in slef:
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
		for page_type in main_pages.Pages.pages:
			self.pages.setdefault(page_type, {})



	def save(self):
		self.__debug('')
		tm = time.time()

		if hasattr(self, '_RESTORED_DEFAULTS'):
			# The user has just restored defaults. don't save prefs if that's the
			# case, so we don't write the current settings over again.
			self.__debug('Cancel settingsWrite')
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
			if k.startswith('_'):
				continue
			elif k=='widgets':
				self.__debug('widgets: %s' % ', '.join(v.keys()))
			else:
				self.__debug('%s: %s' % (k, v))
			qsettings.setValue(k, v)

		self.save_pages(qsettings)
		self.save_widgets(qsettings)
		self.save_grids(qsettings)
		self.__debug('Saved settings in %s seconds'%round(time.time()-tm, 4))

	def save_pages(self, qsettings):
		page_settings = qsettings.value('pages')
		if not page_settings:
			page_settings = self.pages
		for projectname, shotpage in self._parent.pages.pages['Shot'].items():
			page_settings['Shot'].setdefault(projectname, {})
			page_settings['Shot'][projectname]['step'] = shotpage.step
##		for projectname, shotpage in qsettings.value('pages')['Shot'].items():
##			page_settings['Shot'].setdefault(projectname, {})
##			page_settings['Shot'][projectname]['step'] = shotpage.step
		qsettings.setValue('pages', page_settings)


	def save_widgets(self, qsettings=None):
		self.__debug('')
		qsettings = qsettings or QtCore.QSettings(*qshot.__id__)
		import qshot.qt.widgets.stateful as stateful

		widgetdata = stateful.getStates(self._parent.centralWidget())#.get_stateful()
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



class Header(qshot_ui.Ui_MainWindow):
	#signal_set_page = QtCore.pyqtSignal(str)
	# gonna move ui stuff here
	def __init__(self, parent, no_chrome):
		self.parent = parent
		self = self
		self.no_chrome = no_chrome

	def setupUi(self, parent):
		super(Header, self).setupUi(parent)
		#self.centralwidget.setStyleSheet('')
		self._setup_login_button()
		self._setup_buttons_stylesheet()
		self._setup_chrome()
		self._add_projectMenu()
		self._add_toolMenuButton()
		self._setup_dragging()
		self._debug_stuff()
		self._hide_stuff()
		self._set_stylesheet()
		self._linux_adjustments()
		self._add_test_db_warning()

		MENU = QtGui.QMenu(self.centralwidget)
		import qshot.qt.qthelpers as qth
		qth.makeAction(MENU, 'Qvisten Assets',
		               lambda: self.parent.set_page('All', 'Asset'))
		qth.makeAction(MENU, 'Blender Assets',
		               lambda: self.parent.set_page('assetlib_demo', 'Asset'))
		qth.makeAction(MENU, 'Help',
		               lambda: self.parent.set_page(None, 'Help'))

		self.pageLink_Pages_2.setMenu(MENU)
		self.pageLink_Pages_2.setMinimumWidth(63)

		MENU.setStyleSheet(CONFIG.look['stylesheets']['header_menu'])

		self.top_navBar_scrollAreaWidgetContents.setPalette(QtGui.QPalette())
		self.top_navBar_scrollArea.setStyleSheet(CONFIG.look['stylesheets']['header'])
		self.subTopBar.setStyleSheet(CONFIG.look['stylesheets']['header_subBar'])


	def _setup_login_button(self):
		self.loginMenu = misc.LoginMenu(self.centralwidget)
		self.login_button.setMenu(self.loginMenu)
		self.loginMenu.signal_user_selected.connect(self._on_user_selected)
		self.login_button.setMenu(self.loginMenu)
		#if 'jj' not in __file__:
		#self.login_button.hide()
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

			# ask daddy to change page that depend on which user is selected
			# TODO: Use signal
			if not blockSignals:
				if self.parent.current_page().page_type in ('Note', 'Task'):
					self.parent.current_page().load()


##	def _setup_buttons_stylesheet(self):
##		#if not getattr(QtGui.QApplication.instance(), 'dark', True):
##		#palette = QtGui.QPalette()
##
##		for k, v in self.__dict__.items():
##			if k.startswith('pageLink_'):
##				button = getattr(self, k)
##				#button.setPalette(palette)
##				#button.setFlat(True)
##				button.setStyleSheet(CONFIG.look['stylesheets']['header_buttons'])
	def _setup_buttons_stylesheet(self):
		if not getattr(QtGui.QApplication.instance(), 'dark', True):
			palette = QtGui.QPalette()

			for k, v in self.__dict__.items():
				if k.startswith('pageLink_'):
					button = getattr(self, k)
					button.setStyleSheet('')
					button.setPalette(palette)
					button.setFlat(True)
					button.setStyleSheet('''
				    QPushButton{
				        color: rgb(240,240,240);
				    }
				    QPushButton:pressed {
				        background-color: #3c3c3c;
				    }
				    QPushButton:checked {
				        color: blue;
				        background-color: transparent;
				    }
				    /* QPushButton:default {
				        border-color: navy; make the default button prominent
				    } */
				''')

			self.top_navBar_scrollAreaWidgetContents.setPalette(QtGui.QPalette())
			self.subTopBar.setStyleSheet('background-color: rgb(185,185,185);')


	def _setup_chrome(self):
		if self.no_chrome:
			#self.parent.setFrameless()
			restartButtn = misc.setup_restart_button(__file__)
			if 'jj' not in __file__ and 'beta' not in __file__:
				restartButtn.hide()
			self.horizontalLayout_3.insertWidget(1, restartButtn)

			self.window_minimizeButton.clicked[bool].connect(self.parent.showMinimized)
			self.window_maximizeButton.clicked[bool].connect(self.parent.toggleMaximize)

			self.window_closeButton.setIcon(qicons.gui.windows7_close.getQIcon())
			self.window_minimizeButton.setIcon(qicons.gui.windows7_minimize.getQIcon())
			self.window_maximizeButton.setIcon(qicons.gui.windows7_maximize.getQIcon())

			helpButton = QtGui.QPushButton()
			helpButton.setIcon(qicons.icons.kukmerke.getQIcon())
			helpButton.setFlat(True)
			helpButton.resize(30, 16)
			self.horizontalLayout_3.insertWidget(2, helpButton)
			helpButton.clicked[bool].connect(lambda x: self.parent.pages.set_page(None, 'Help'))

		else:
			self.window_closeButton.hide()
			self.window_minimizeButton.hide()
			self.window_maximizeButton.hide()

			self.menubarLayout = QtGui.QHBoxLayout(self.centralwidget)
			if hasattr(self, 'menubarLayout'):
				self.verticalLayout.insertLayout(0, self.menubarLayout)

	def _add_test_db_warning(self):
		import qscripts_config
		warning = ''
		if qshot.__qscripts_version__ != 'release':
			warning = qshot.__qscripts_version__.upper()

		if qscripts_config.mysql_test_database:
			warning += ' - Using test database'

		if warning:
			self.test_db_warning.setText(warning)
			self.test_db_warning.setStyleSheet('color:red; font-size:18;font-weight:bold')

##			warning = QtGui.QPushButton('Using Test Database')
##			warning.setFlat(True)
##			warning.setStyleSheet('color:red')
##			insert = len(self.horizontalLayout_4.children()) - 6
##			self.horizontalLayout_4.insertWidget(insert, warning)


	def _add_projectMenu(self):
		self.projectMenu = misc.ProjectButtonMenu(self.centralwidget,
	                                              self.parent, self.projectButton)
		self.projectButton.setMenu(self.projectMenu)
		self.projectButton.setStyleSheet('''
		QPushButton {
		    color: rgb(255,227,117);}
		QPushButton:pressed {
		    background-color: transparent;
		}''')


	def _add_toolMenuButton(self):
		self.toolButton.setText('Tools')
		self.toolButton.setIcon(qicons.actions.config_dark.getQIcon())
		self.toolButton.setMaximumSize(QtCore.QSize(80, 16777215))

		self.toolMenu = misc.ConfigMenu(self.centralwidget,
		                                self.parent, self.parent._app_id)
		self.toolButton.setMenu(self.toolMenu)
		self.toolMenu.signal_restore_defaults.connect(self.parent.restore_settings)

		self.toolMenu.show_database_connections.connect(
	        lambda: misc.show_database_connections(self.parent))
		def show_database_queries():
			reload(misc)
			misc.show_database_queries(self.parent)
		self.toolMenu.signal_show_database_queries.connect(show_database_queries)

		self.toolMenu.show_about_qshot.connect(
	        lambda: misc.show_about_qshot(self.parent))


	def _setup_dragging(self):
		# ----------------------------------------------------------------------
		# Glue mouseEvent methods to the top navbar (the pretty silvery one),
		# to allow dragging it in order to move the whole window
		# TODO: doubleClick to maximize
		def _mousePressEvent(widget, event):
			if self.parent._unMaximisedSize:
				event.ignore()
				return
			if event.button() == Qt.LeftButton:
				widget.moving = True
				widget.offset = event.pos()

		def _mouseMoveEvent(widget, event, parentWindow):
			if self.parent._unMaximisedSize:
				# window is maximized; cancel move for now
				#self.parent.toggleMaximize()
				event.ignore()
				return
			if widget.moving:
				parentWindow.move(event.globalPos()-widget.offset)

		bar = self.top_navBar_scrollAreaWidgetContents
		bar.moving = False
		bar.mouseDoubleClickEvent = self.parent.toggleMaximize
		bar.mousePressEvent = lambda event: _mousePressEvent(bar, event)
		bar.mousePressEvent = lambda event: _mousePressEvent(bar, event)
		bar.mouseMoveEvent = lambda event: _mouseMoveEvent(bar, event, self.parent)


	def _debug_stuff(self):
		if SHOW_DEBUG_TEXT:
			self.debug_label = QtGui.QLabel()
			self.debug_label.setTextFormat(QtCore.Qt.RichText)
			self.verticalLayout_4.addWidget(self.debug_label)

		if CONFIG.debug['show_layout_labels']:
			from qshot.gui.widgets import RotatedLabel
			self.verticalLayout.insertWidget(0, QtGui.QLabel('gui.verticalLayout'))
			self.horizontalLayout_2.insertWidget(0, QtGui.QLabel('gui.horizontalLayout_2'))


	def _hide_stuff(self):
		self.pageLink_Home.hide()
		self.pageLink_MyTasks.setText('Tasks')
		self.pageLinkSep_Home.hide()
		#self.pageLink_MyTasks.hide()
		#self.pageLinkSep_MyTasks.hide()
		self.pageLinkSep_Version.hide()
		self.pageLink_Task.hide()
		self.pageLinkSep_Task.hide()
		self.pageLink_Cut.hide()
		self.pageLinkSep_Cut.hide()
		self.pageLink_Pages.hide()


	def _set_stylesheet(self):
		if CONFIG.SCHEME=='white':
			self.top_navBar_scrollArea.setStyleSheet((
		        "background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1, stop:0 rgba(A,A,A 255), stop:1 rgba(B,B,B, 255));\n"
		        ).replace('A', '240').replace('B', '180'))

			for butt in (self.pageLink_Project, self.pageLink_MyTasks,
		                 self.pageLink_User):
				butt.setStyleSheet(("QPushButton{\n"
			                        "               color:rgb(60,60,60);}\n"
			                        "QPushButton:hover{\n"
			                        "               color:orange;}\n"
			                        "QPushButton:checked{\n"
			                        "               color:green;\n"
			                        "               background-color: transparent}\n"
			                        "QPushButton:focus:pressed {\n"
			                        "              color:orange;\n"
			                        "              background-color: transparent}\n"
			                        ""))
		else:
			self.top_navBar_scrollArea.setStyleSheet((
		        "background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1, stop:0 rgba(A,A,A 255), stop:1 rgba(B,B,B, 255));\n"
		        ).replace('A', '200').replace('B', '120'))

##			self.top_navBar_scrollArea.setStyleSheet((
##			    "background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1,"
##			    "stop:0 rgba(A,A,A 255), "
##			    "stop:0.6 rgba(160,160,160, 255), "
##			    "stop:1 rgba(B,B,B, 255));\n"
##			    ).replace('A', '200').replace('B', '120'))

##
##		for butt in (self.pageLink_Project, self.pageLink_MyTasks,
##		             self.pageLink_User):
##			butt.setStyleSheet(("QPushButton{\n"
##			                    "               color:rgb(212,212,212);}\n"
##			                    "QPushButton:hover{\n"
##			                    "               color:orange;}\n"
##			                    "QPushButton:checked{\n"
##			                    "               color:rgb(255,255,255);\n"
##			                    "               background-color: transparent}\n"
##			                    "QPushButton:focus:pressed {\n"
##			                    "              color:orange;\n"
##			                    "              background-color: transparent}\n"
##			                    ""))


	def _linux_adjustments(self):
		if os.name=='posix' or 'nuke' in sys.executable.lower()\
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
			#if hasattr(self, 'pageLink_%s' % butt):
			#	getattr(self, 'pageLink_%s' % butt).setChecked(butt==currentpage)
			widget.setChecked(name=='pageLink_'+currentpage)
			#if name=='pageLink_'+currentpage:
			#	prinxt 'pageLink_'+name, name=='pageLink_'+currentpage


	def _update_projectbutton(self, project):
		self.projectMenu.set_project(project, blockSignals=True)
		##self.logoButton.setIcon(qicons.qvisten.rulletrappen.getQIcon())
##		self.logoButton.setMinimumSize(44,36)
##		self.logoButton.setMaximumSize(44,36)
##		self.logoButton.setIconSize(QtCore.QSize(36, 36))

		if 'pelle' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.pelle.getQIcon())
		elif 'knutsen' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.knutsen.getQIcon())
		elif 'solan' in project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.ludvig.getQIcon())
		elif 'rulletrappen' == project['code'].lower():
			self.logoButton.setIcon(qicons.qvisten.rulletrappen.getQIcon())
		elif project['code'] == 'big_buck_bunny':
			self.logoButton.setIcon(qicons.qvisten.big_buck_bunny.getQIcon())
		elif project['code'] in ('all','assetlib'):
			self.logoButton.setIcon(qicons.qvisten.stratos.getQIcon())
##		elif project['status'] == 'Test':
##			self.logoButton.setIcon(qicons.qvisten.stratos.getQIcon())
		else:
			self.logoButton.setIcon(qicons.qvisten.cow_big.getQIcon())

##		self.logoButton.setMinimumSize(QtCore.QSize(0, 0))
##		self.logoButton.setMaximumSize(QtCore.QSize(48, 48))
##		self.logoButton.setIconSize(QtCore.QSize(48, 48))



##		#if project['code'].lower() == 'assetlib':
##		pageLink_buttons = dict((name,widget) for name, widget in self.__dict__.items() \
##	                            if name.startswith('pageLink'))
##		for name,widget in pageLink_buttons.items():
##			widget.setDisabled(project['code'].lower() == 'assetlib')

##			self.subTopBar.hide()
##		else:
##			self.subTopBar.show()


class StatusBarContents(object):
	def __init__(self, daddy, statusbar):
		self.daddy = daddy
		self.statusbar = statusbar
		self.build()

	def build(self):
		QtGui.QApplication.instance().setStyleSheet(
		    "QStatusBar::item { border: 0px solid black }; ");

		self.info_thingy = QtGui.QLabel('')
		self.info_thingy.setMinimumWidth(180)
		#self.info_thingy.setMaximumWidth(180)
		self.info_thingy.setStyleSheet('border: 0px solid black')
		self.info_thingy.setAlignment(Qt.AlignRight)

		self.memory_thingy = QtGui.QLabel('')
		self.memory_thingy.setStyleSheet('border: 0px solid black')
		self.memory_thingy.setAlignment(Qt.AlignRight)
		self.memory_thingy.setMinimumWidth(130)
		self.memory_thingy.setMaximumWidth(130)

		versionstr = 'qshot %s (%s) - X %s/%s' \
		    % (qshot.__version_string__, qshot.__qscripts_version__,
		       qshot.qt.__version__[0], qshot.qt.__version__[1])

		if QtCore.PYSIDE:
			versionstr = versionstr.replace('X', 'PySide')
		else:
			versionstr = versionstr.replace('X', 'PyQt')

		if 'jj' in __file__:
			self.qt_version = QtGui.QLabel(versionstr)
			self.qt_version.setStyleSheet('border: 0px solid black;color:grey')
			self.qt_version.setMinimumWidth(240)
			self.qt_version.setMaximumWidth(240)

			self.statusbar.addPermanentWidget(self.qt_version)
			self.statusbar.addPermanentWidget(QtGui.QLabel('    '))

		self.statusbar.addPermanentWidget(self.memory_thingy)
		self.statusbar.addPermanentWidget(QtGui.QLabel('    '))
		self.statusbar.addPermanentWidget(self.info_thingy)
		self.statusbar.setSizeGripEnabled(False)


	def set_info(self, info='', page=None, caller=None):#, selected=None):
		#self.__debug('caller:%s'%caller)
		tm = time.time()
		try:
			from wmi import WMI
			w = WMI('.')
			query =  w.query(("SELECT WorkingSet FROM Win32_PerfRawData_PerfProc_Process "
				              "WHERE IDProcess=%d" % os.getpid()))
			result = int(query[0].WorkingSet) / 1024.0 / 1024.0

			if result > 1800:
				if not hasattr(self, 'MEMORY_WARNING'):
					self.show_message('My head is gonna explode',
						              'qShot is running out of memory. Please restart')
					self.MEMORY_WARNING = True

			result = str(round(result, 2))
			self.memory_thingy.setText(
				'<font color=grey>Memory: %s mb (%s)</font>' % (result, round(time.time()-tm, 4)))
			if not 'jj' in __file__:
				self.memory_thingy.hide()
			#prinxt 'wmi:', round(time.time()-tm, 4)
		except:
			pass

		if not info:
			page = page or self.daddy.current_page() # calling owner class is for cowards
			if not page or not hasattr(page, 'get_info'):
				return
			info = page.get_info()
		self.info_thingy.setText(info+'  ')
		#self.__debug('set_info done')

##class RvQshot(QshotWindow):
##	def show(self):
##		self.RV_WIDGET = QtGui.QWidget()
##		layout = QtGui.QVBoxLayout()
##		self.RV_WIDGET.setLayout(layout)
##		page = self.current_page()
##		#page.tear_off_grid(layout)
##		layout.addWidget(page.view().parent())
##		layout.addWidget(page.sidebar)
##		layout.addWidget(page.sidebar)
##		self.RV_WIDGET.show()
##		QtGui.QApplication.processEvents()
##		super(RvQshot, self).show()

def main():
	cuts = QshotWindow.launch(dark=True)

if __name__=='__main__':
##	from qshot.qt.darkscheme import applyScheme
##	app = QtGui.QApplication([])
##	QtGui.QApplication.instance().dark = True
##	#applyScheme(app)
##	gui = RvQshot()
##	#gui.set_project('rulletrappen')
##	#gui.pages.set_page('rulletrappen', 'Shot')
##	gui.show()
##	app.exec_()

	main()