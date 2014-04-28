import os, time, datetime
import imp
from copy import deepcopy
_now = datetime.datetime.now

from qshot.qt import QtCore, QtGui#, QtWebKit
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal

import qshot
import qshot.config_tasks
from qshot.lib.qpath import Path

from qshot.gui.splashscreen import SPLASH

import qshot
from qshot import _get_page_module
import qshot.lib.helpers as h
import qshot.qt.qthelpers as qth
from qshot.qt.color import Color2
import qshot.config_tasks
import qshot.config as CONFIG
##f = CONFIG.fieldnames
import qshot.loggers as loggers
import qshot.qt.icons as qicons
import qshot.qgrid.controller
import qshot.gui.toolbar3 as toolbar
import qshot.qt.widgets.stateful

LABELS = False
from qshot.gui.widgets import RotatedLabel
SPLASH.showMessage('Loaded qshot.gui.widgets')



class SignalSlotManager(object):
	__debug = loggers.register_logger('qgui.entity_pages.SignalSlotManager').debug
	def __init__(self, daddy):
		self.daddy = daddy
		self.connections = {}

	def connect(self, sender, signal, receiver, slot, lambda_=None):
		self.__debug('')
		if lambda_:
			getattr(sender, signal).connect(lambda_)
		else:
			getattr(sender, signal).connect(getattr(receiver, slot))

		sender_name = sender.__class__.__name__
		receiver_name = receiver.__class__.__name__

		self.connections[(sender_name, signal, receiver_name, slot)] \
			= (sender, signal, receiver, slot)

		return 'Connect %s.%s > %s.%s' \
			   % (sender_name, signal, receiver_name, slot)


class EntityPage_mainWidget(QtGui.QWidget):
	__logname = 'qgui.entity_pages.EntityPage'
	__signal = loggers.register_logger(__logname+'.signals').warn

	# these are used for sure
	# connected to slots on main window by QshotWindow.setup_pages
	signal_go_to_project = pyqtSignal(object, bool)
	signal_view_selection_changed = QtCore.pyqtSignal(object, list)
	signal_set_window_title = QtCore.pyqtSignal(str)
	signal_set_url = QtCore.pyqtSignal(dict)
	signal_database_error = pyqtSignal(list) # dont think this is emitted anywhere
	signal_data_loaded = pyqtSignal(list)
	signal_show_message = QtCore.pyqtSignal(str, str, str)

	signal_set_dirty = QtCore.pyqtSignal(dict)

	# dont know anout these
	kuk = pyqtSignal()
	signal_got_sequence_list = pyqtSignal(list)
	data_loaded = pyqtSignal(list)
	got_imseq = pyqtSignal(unicode, unicode, unicode)
	restore_defaults = pyqtSignal()
	show_panel = pyqtSignal(str)
	#model_data_changed = pyqtSignal()
	model_sorted = pyqtSignal(int, int, str)

	set_debug_text = QtCore.pyqtSignal(str)

	switch_to = QtCore.pyqtSignal(str, list)

	# belongs to VersionPage
	load_media_from_versionpage = QtCore.pyqtSignal(list)

	_sig_recv_detailpage_save_new = QtCore.pyqtSignal(list)
	_sig_recv_detailpage_updated = QtCore.pyqtSignal(list)


	def __init__(self, parent, page):
		super(EntityPage_mainWidget, self).__init__(parent)
		self.config_page = page.config_page# or self.__class__.__name__
		self.page = page


	def emit_restore_defaults(self):
		self.__signal('emit restore defaults')
		self.restore_defaults.emit()


##	def showEvent(self, event):
##		if self.page._auto_load and self.page.page_type=='Project':
##			# oh lord, you troublesome loaf
##			self.page.gui = self.page.page_layout
##			self.page.page_layout.gui.view_parent.setLayout(
##				self.page.CONTROLLER.viewManager.mainLayout)
##
##			self.page.page_layout.pagelayout_filters_changed.connect(
##				lambda flt: self.page.load(_caller='pagelayout_filters_changed',filters=flt))
##
##			self.page.load(_caller='_after_show')



_DEFAULT_PAGE_CONFIG = {
    'auto_load': False,
    'viewLayout_box': True,
    'viewLayout_card': True,
    'thumbnailRatio': 1.77777, # 16:9
    'auto_load': False,
    'has_toolbar': True,
    'has_sidebar': False,
    'has_details': False,
    'has_subtabs': False,
    'has_notes':   False
}

_DEFAULT_CLASSES = {
    'ViewContextMenu': qshot.gui.menus.ViewContextMenu,
    'ViewContextMenu_module': qshot.gui.menus
}


class EntityPage(object):
	__logname = 'qgui.entity_pages.EntityPage'
	__debug = loggers.register_logger(__logname).debug
	__info = loggers.register_logger(__logname).info
	__critical = loggers.register_logger(__logname).critical
	__signal = loggers.register_logger(__logname+'.signals').warn
	__error = loggers.register_logger(__logname+'.signals').error

	#_classes2 = {}
	_config_overrides = {}
	_defaults = {}
	_column_config = None

	def __init__(self, parent,
	             project = None,
		         projectname = '',
		         app_id = None,
		         beta = None,
	             globalGridConfig = None,

	             initialView = '',

	             hide_toolbar = False,
	             hide_sidebar = False,
	             hide_details = False,
	             hide_subtabs = False,
	             grid_enableDrag = -1,
	             widget_name = ''):
		self.__critical('%s.__init__()' % self.__class__.__name__)
		self.DICT = self.__dict__

		if not app_id:
			raise ValueError('app_id')
		if project and not isinstance(project, dict):
			raise TypeError('project')

		# ----------------------------------------------------------------------
		# this is passed to all children
		self.config_page = _DEFAULT_PAGE_CONFIG.copy()
		self.config_page.update(self._config_overrides.get('config', {}))

		self.config_page.update({
		    'page_type':    self.page_type,
		    'app_id':       app_id,
		    'name':         widget_name or ('%s-%s' % (projectname, self.page_type) \
		                                    if projectname else self.page_type),
		    'project':      project,
		    'projectname':  projectname,
		    'config_global':globalGridConfig,
		    'globalGridConfig':globalGridConfig,
		    'hide_toolbar': hide_toolbar,
		    'hide_sidebar': hide_sidebar,
		    'hide_details': hide_details,
		    'hide_subtabs': hide_subtabs,
		    #'grid_enableDrag': grid_enableDrag,
		    'initialView': initialView
		})
		if grid_enableDrag != -1:
			self.config_page['grid_enableDrag'] = grid_enableDrag#self.config_page.get('has_notes')

		self.config_page['classes2'] = _DEFAULT_CLASSES.copy()
		self.config_page['classes2'].update(self._config_overrides.get('classes', {}))

		# ----------------------------------------------------------------------

		self._app_id = app_id

		if not globalGridConfig:
			raise ValueError('globalGridConfig')
		self.globalGridConfig = globalGridConfig

		self._current_filters = -666
		self._beta = beta
		self.note_widget = None

		self.projectname = projectname
		self.args = locals().copy()
		del(self.args['self'], self.args['projectname'])
		self.SIGNALS = SignalSlotManager(self)

		for k, v in self._defaults.items():
			if self.args.get(k) is None:
				print 'HEY, its in use after all'
				self.args[k] = v

		self.widget = EntityPage_mainWidget(parent, self)
		self.widget.setContentsMargins(0,0,0,0)
		self.widget.daddy = self

		# will be set to True when page contents are built, upon selecting the page
		self._built = False


	def _get_module(self, projectname, what):
		return qshot._get_page_module(self.page_type, projectname, what)



	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __build():pass


	def _build_pagelayout(self):
		self.__debug('')
		module = qshot._get_page_module(self.page_type, self.projectname, 'page_layout')
		if module is None:
			import qshot.gui.pages.page_layout as module
		#if self.page_type=='Shot': # get_module
		#	#from qshot.entities.shot.page.page_layout import PageLayout
		self.page_layout = module.PageLayout(self.widget, 'Project', self.config_page)

		self.toolBar, self.sub_tabs, self.sidebar, self.details, self.sidebar_right\
		    = None, None, None, None, None

		self.sidebar_right = self.add_sidebar_right() # decrepate?

		config = self.config_page
		pg = self.page_layout
		if config['has_toolbar'] and not config['hide_toolbar']:
			self.toolBar = self._set_toolbar()
			pg._splitter_center__top_layout.addWidget(self.toolBar)
		else:
			pg._splitter_center__top_frame.hide()

		if config['has_subtabs'] and not config['hide_subtabs']:
			self.sub_tabs = self._add_subtabs()
			#self.page_layout._splitter_center__bottom_layout.addWidget(self.sub_tabs)
		else:
			pg._splitter_center__bottom_frame.hide()

		if config['has_sidebar'] and not config['hide_sidebar']:
			self.sidebar = self.add_funky_sidebar()
			pg._sidebar_layout.addWidget(self.sidebar)
		else:
			pg.sidebar_widget.hide()
			pg.kakkakak.setContentsMargins(5, 0, 0, 0)

		if (config['has_details'] and not config['hide_details']) \
		   or config.get('has_notes'):
			layout, TAB = self._hacky_sidebar_right_tabs(pg)
		else:
			pg._widget_right.hide()
			return

		if config['has_details'] and not config['hide_details']:
			self.details = self.add_funky_details()
			TAB.addTab(self.details,
			           qicons.gui.form.getQIcon(),
			           self.config_page['page_type'] + ' Details')

		if config.get('has_notes'):
			notewidget = self.add_notes()
			notewidget.setContentsMargins(0,0,5,0) # ltrb
			notewidget.setContentsMargins(5,5,5,5) # ltrb

			layout.insertWidget(0, notewidget.title_label)
			notewidget.title_label.setFixedHeight(27)

			#pixmap = pixmap.transformed( QtGui.QMatrix().rotate(180))
			TAB.addTab(notewidget,
			           qicons.qshot.Note.getQIcon(),
			           'Notes')

			if 'jj' in __file__:#CONFIG.DEMO:
				TAB.addTab(QtGui.QWidget(), qicons.shotgun.Task.getQIcon(), 'Task Details')
				TAB.addTab(QtGui.QWidget(), qicons.shotgun.Shot.getQIcon(), 'Shot Details')
		if self.page_type=='Asset':
			TAB.setCurrentIndex(1)



##		pg = self.page_layout
##		if self.sidebar:
##			pg._sidebar_layout.addWidget(self.sidebar)
##		else:
##			pg._widget_right.hide()
##
##		if self.details:
##			pg._layout_right.addWidget(self.details)
##		if self.sub_tabs:
##			pg._splitter_center__bottom_layout.addWidget(self.sub_tabs)
##		if self.toolBar:


		if self.sidebar_right:
			pg._layout_left.insertWidget(2, self.sidebar_right)

	def _hacky_sidebar_right_tabs(self, pg):
		self.__debug('')
		sillyHackFrame = QtGui.QWidget(self.widget)
		pg._layout_right.addWidget(sillyHackFrame)
		layout = QtGui.QVBoxLayout(sillyHackFrame)
		sillyHackFrame.setContentsMargins(0,0,0,0)
		layout.setContentsMargins(0,0,0,0)
		pg._layout_right.setContentsMargins(5,0,0,0) # ltrb

		TAB = QtGui.QTabWidget(self.widget)
		TAB.setTabPosition(QtGui.QTabWidget.East)
		TAB.setStyleSheet('''{
	            border-top: 1px solid red;
	            border-right: 1px solid red;
	    }''')
		layout.addWidget(TAB)

		return layout, TAB


	def build(self):
		self.__critical('Build %sPage' % self.page_type)
		self.main_layoutX = QtGui.QHBoxLayout(self.widget)
		self.main_layoutX.setContentsMargins(0, 0, 10, 0) # ltrb
		self.main_layoutX.setSpacing(0)

		# add qgrid views
		self._add_view()
		# hide until it's been parented to the correct widget
		#self.view2().hide()

		self._build_pagelayout()
		self.page_layout_widget = self.page_layout
##		if isinstance(self.page_layout, QtGui.QWidget):
##			self.page_layout_widget = self.page_layout
##		else:
##			self.page_layout_widget = self.page_layout.widget
		self.main_layoutX.addWidget(self.page_layout_widget)

		if hasattr(self, 'CONTROLLER'):
			self.page_layout._view_mainLayout = \
				self.CONTROLLER.views.setupLayout(self.page_layout_widget)
		else:
			self.page_layout.set_main_layout()
		self.view2().show()

		self._init_slots_after_build()
		self._after_build() # this must be last

		self._built = True

		self.__info('parent views to layout')
		self.page_layout._splitter_center__top_layout\
		    .addLayout(self.page_layout._view_mainLayout)

		self._hide_stuff()


	def _hide_stuff(self):
		if not self.sidebar:
			self.page_layout.sidebar_widget.hide()
		if not self.sub_tabs:
			self.page_layout._splitter_center__bottom_frame.hide()


	def _add_subtabs(self):
		self.__debug('')
		#module = self._get_module(self.projectname, 'subtabs')


		def on_subtabs_tearoff(parent_widget):
			parent_widget.hide()

		def on_subtabs_restore(parent_widget, parent_layout, widget):
			parent_layout.addWidget(widget)
			parent_widget.show()


		parent_layout = self.page_layout._splitter_center__bottom_layout
		parent_widget = self.page_layout._splitter_center__bottom_frame
		if self.config_page['has_subtabs']:# in ('Project', 'Asset', 'Shot'):
			import qshot.gui.pages.entity_tabs as entity_tabs
			SUBTAB_ARGS = {'projectname': self.projectname,
				           'app_id':      self._app_id,
				           'page_type':   self.page_type,
				           'config_page': self.config_page,
				           'globalGridConfig': self.globalGridConfig}
			sub_tabs = entity_tabs.EntityTabWidget(self.widget, SUBTAB_ARGS)
			parent_layout.addWidget(sub_tabs)

##			subtabs_parentwidget = QtGui.QFrame(self.widget)
##			subtabs_parentlayout = QtGui.QVBoxLayout(subtabs_parentwidget)
##			subtabs_parentwidget.setLayout(subtabs_parentlayout)
##			subtabs_parentwidget.setContentsMargins(10,10,10,10)
##
##			subtabs_parentlayout.setContentsMargins(22,33,44,66)
##			subtabs_parentlayout.addWidget(QtGui.QLabel('haha'))
##			subtabs_parentlayout.addWidget(sub_tabs)

			#self.page_layout._splitter_center.addWidget(subtabs_parentwidget) # messy all over the place

			sub_tabs.signal_window_torn_off.connect(
			    lambda: on_subtabs_tearoff(parent_widget))
			sub_tabs.signal_restore_panel.connect(
			    lambda: on_subtabs_restore(parent_widget, parent_layout, sub_tabs))

			return sub_tabs


	def add_funky_sidebar(self):
		'''Todo: Make this page and project dependent'''
		self.__debug('')
		#if self.page_type in ('Shot', 'Asset'):
		module = self._get_module(self.projectname, 'sidebar')
		if not module:
			return None
		sidebar = module.SideBar(self.widget, config_page=self.config_page)
		sidebar.SEARCH_FIELD_UGLY_HACK = self.page_layout.search_lineedit_UGLY

		sidebar.SEARCH_FIELD_UGLY_HACK.textChangedDelayed.connect(
	        sidebar.sidebar_filters_changed)
		return sidebar


	def add_funky_details(self):
		'''Todo: Make this page and project dependent'''
		self.__debug('')
		#if self.page_type in ('Shot', 'Asset'):
		module = self._get_module(self.projectname, 'details')
		if not module:
			return None
		details = module.Details(self.widget, self.projectname)
		return details


	def add_notes(self):
		'''Todo: Make this page and project dependent'''
		self.__debug('')
		import qshot.entities.note.note_sidepanel as note_sidepanel
		self.note_widget = note_sidepanel.NoteWidget(self.widget, self.config_page)
##		#if self.page_type in ('Shot', 'Asset'):
##		self.note_widget = QtGui.QWidget(self.widget)
##		self.note_layout = QtGui.QVBoxLayout()
##		self.note_widget.setLayout(self.note_layout)
##
##		self.note_box = QtGui.QGroupBox(self.widget)
##		self.note_layout.addWidget(self.note_box)
##
##		self.note_ui = note_ui.Ui_GroupBox()
##		self.note_ui.setupUi(self.note_box)
##
##		spacerItem1 = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
##		                                QtGui.QSizePolicy.Maximum)
##		self.note_layout.addItem(spacerItem1)
##		self.note_layout.addWidget(QtGui.QPushButton('aasasd'))


		return self.note_widget


	def _set_toolbar(self):#, width=None, height=None):
		self.__debug('')
		toolbar_module = self._get_module(self.projectname, 'toolbar')
		if toolbar_module:
			toolbar = toolbar_module.ToolBar(self.widget,
			                            page_type = self.page_type,
			                            project = {'code': self.projectname},
			                            config_global = self.globalGridConfig,
			                            config_page = self.config_page,
			                            view_controller = self.CONTROLLER) # todo: self.classes
		else:
			import qshot.gui.toolbar3 as tb3
			toolbar = tb3.ToolBar(self.widget,
			                   view_controller=self.CONTROLLER)# todo: self.classes

		# set the view buttons state (grid, thumbs, cards)
		if hasattr(toolbar, 'view_buttons'):
			toolbar.view_buttons.set_view_state(self.CONTROLLER.viewManager.currentViewType,
			                                    blockSignals=True)
		return toolbar


	def _add_view(self):
		self.__debug('')
		module = self._get_module(self.projectname, 'grid')
		if not module:
			import qshot.gui.pages.entity_grid as module
		#if page_module
		self.GRID = module.Grid(DADDY = self,
		                       page_type      = self.config_page['page_type'],
		                       projectname    = self.config_page['projectname'],
		                       name           = self.config_page['name'],
		                       app_id         = self.config_page['app_id'],
		                       parent_widget  = self.widget,
		                       classes        = self.config_page['classes2'],
		                       globalGridConfig = self.config_page['config_global'],
		                       initialView    = self.config_page['initialView'],
		                       thumbnailRatio = self.config_page['thumbnailRatio'])

		self.GRID.add_view()
		self.CONTROLLER = self.GRID.CONTROLLER


	def _after_build(self): # signal?
		self.__debug('')
		self._after_build__apply_settings()
		#self._init_slots()


	def _init_slots_after_build(self):
		self.__debug('')
		# connect to contextMenu signal on view

		if hasattr(self, 'CONTROLLER'):
			# todo 2.0: move to subpage
			for view in self.CONTROLLER.views.views():
				self.__signal(self.SIGNALS.connect(
					view, 'showingContextMenu', self, '_on_show_contextmenu'))

				#for view in self.CONTROLLER.views.views():
				if hasattr(view, 'showingTaskMenu'):
					self.__signal(self.SIGNALS.connect(
						view, 'showingTaskMenu', self, '_on_show_taskmenu'))

			self.__signal(self.SIGNALS.connect(
				self.CONTROLLER.VIEW.header(), 'sectionResized', self, '_on_view_changed'))

			self.__signal(self.SIGNALS.connect(
				self.CONTROLLER.VIEW.header(), 'sectionCountChanged', self, '_on_view_changed'))

			self.CONTROLLER.signal_dataLoaded.connect(
				lambda x: self.widget.signal_data_loaded.emit(x))

			# new selectionChanged - routes all view events through one signal from controller
			# passes view and list of a selection dicts
			self.CONTROLLER.signal_selectionChanged.connect(
				self._on_grid_selection_changed)
			self.CONTROLLER.signal_selectionChanged.connect(
				lambda *x: self.widget.signal_view_selection_changed.emit(*x))


			self.CONTROLLER.signal_doubleClick.connect(self.on_double_clicked)

		self.widget._sig_recv_detailpage_save_new.connect(
			self.GRID.INJECT_NEW_PROJECT_LALALA)
		self.widget._sig_recv_detailpage_updated.connect(
			self.GRID.INJECT_PROJECT_CHANGES_LALALA)

		if self.sidebar:
			self.sidebar.sidebar_filters_changed.connect(
				lambda: self._on_sidebar_filters_changed())

		if hasattr(self.sidebar, 'fill_seqlist'):
			# used by Shot, Version, Task, Take etc
			self.widget.signal_got_sequence_list.connect(self.sidebar.fill_seqlist)

		self.views().gridView.receivedDropShit.connect(self._on_received_drop)
		self.views().boxView.receivedDropShit.connect(self._on_received_drop)

		self.widget.data_loaded.connect(self.GRID._on_data_loaded) # when is this used?

		if hasattr(self, '_mixin__init_slots_after_build'):
			self._mixin__init_slots_after_build()



	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __toolbars():pass


	def disable_toolbar(self, busycursor=True):
		'''Disable the toolbar. Run a QTimer that re-enables it after 5 seconds,
		just in case something goes south and the loaded() method (which
		is supposeed to re-enable it) is never called)'''
		self.__debug('')

##		if getattr(self, 'toolBar') is not None:
##			self.toolBar.setEnabled(True)
##		elif hasattr(self, 'gui') and  getattr(self.gui, 'toolBar') is not None:
##			self.gui.toolBar.setEnabled(True)

		if busycursor:
			self.widget.setCursor(Qt.BusyCursor)

		QtCore.QTimer.singleShot(5000, self.enable_toolbar)

	def enable_toolbar(self):
		pass
		#self.__debug('')

##		if getattr(self, 'toolBar') is not None:
##			self.toolBar.setEnabled(True)
##		elif hasattr(self, 'gui') and  getattr(self.gui, 'toolBar') is not None:
##			self.gui.toolBar.setEnabled(True)

#		self.widget.setCursor(Qt.ArrowCursor)

	def add_bottombar(self):
		pass

	def add_sidebar_left(self, width=40):
		pass

	def add_sidebar_right(self):
		pass


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __data():pass

	def load(self, filters=None, clear=True, force=False, inject=None,
		     maintain_selection=True, _caller='EntityPage'):
		self.__critical("%s.load() - caller: %s" % (self.__class__.__name__, _caller))
		if hasattr(self, 'step'):
			self.GRID.STEPSTEPSTEP = self.step
		filters = filters or self.get_filters()

		self.GRID.load(filters,
		               clear=clear,
		               force=force,
		               inject=inject,
		               _caller=_caller)
		self.widget.setCursor(Qt.ArrowCursor)

	def clear_subtabs(self):
		self.__debug('')
		if self.sub_tabs:
			self.sub_tabs.clear()


	def get_filters(self):
		self.__debug('')
		if self.sidebar:
			return self.sidebar.get_filters()
		elif hasattr(self.toolBar, 'get_filters'):
			return self.toolBar.get_filters()


	@property
	def ENTITY_LIST2(self):
		return self.GRID.ENTITY_LIST2


	def get_url_data(self, items=None):
		return {
			'project': self.projectname,
			'seqs': sorted(set([s.seqname for s in self.ENTITY_LIST2]))
		}


	def get_sequences(self, projectname, emit=True):
		'''Returns list of sequence names for current project.
		Used by Shot, Task, Version pages'''
		# Note: we end up here in a rather roundabout weay. Check the trace
		if not projectname:
			self.__debug('get_sequences > no projectname')
			return
		self.__debug('')
		tm = time.time()

		import qshot.reader2
		self.sequences = qshot.reader2.get_seqnames(projectname, title=True, caller='Shotpage.get_sequences')

		message = 'Fetched %i sequences from db in %s seconds' % (len(self.sequences), round(time.time()-tm, 4))
		self.__critical(message)
		print message

		if emit:
			self.__signal("Page.get_sequences > emit got_sequences([%s])" \
			              % len(self.sequences))
			self.widget.signal_got_sequence_list.emit(self.sequences)

		return self.sequences


	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __commands(): pass


	def _save_task(self, step, entities, **kwargs):
		self.__debug('')
		import qshot.sql.save
		self.widget.setCursor(Qt.BusyCursor)
		events = qshot.sql.save.save_task(self.page_type, step, entities, **kwargs)
		#self._after_data_changed(events)
		self.GRID.reload('after task saved', busyCursor=False)
		self.widget.setCursor(Qt.ArrowCursor)


	def set_task_status(self, step, entities, value):
		self._save_task(step, entities, status=value)
	def set_task_comment_status(self, step, entities, value):
		self._save_task(step, entities, comment_status=value)
	def set_task_artist(self, step, entities, value):
		self._save_task(step, entities, artist=value)

	def get_info(self):
		if not hasattr(self, 'GRID') or not self.GRID.ENTITY_LIST2:
			return ''
		count_all = len(self.GRID.ENTITY_LIST2)
		items = self.get_selected_entities()
		count_selected = len(items)

		what = self.page_type.lower()
		if count_all==0:
			text = ''
		elif items and count_all!=count_selected:
			text = '%i/%s %ss' % (count_selected, count_all, what)
		else:
			text = '%i %ss' % (count_all, what)
		self.__debug(text)
		return text

	def __controller():pass

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def views(self): return self.CONTROLLER.views
	def view(self): return self.CONTROLLER.VIEW
	def data(self): return self.CONTROLLER.DATA
	def model(self): return self.CONTROLLER.MODEL
	def columns(self): return self.CONTROLLER.COLUMNS

	def view2(self):
		return self.CONTROLLER.views.currentView


	def clear(self):
		'''Tells the ViewManager to clear all views belonging to page'''
		self.__debug('')

		if self._built:
			self.views().clear()
			self.widget.signal_set_window_title.emit('') # todo: not if subtab
			QtGui.QApplication.processEvents()


	def new_rows(self, ids):
		self.__debug('maintain selection: %s'%ids)

		indexes = []
		view = self.view()
		for index in view.getRows(indexes=True):
			item = index.internalPointer()
			if item.isGroupingRow:
				continue
			id = item.get('id')['value']
			if id in ids:
				indexes.append(index)
		view.selectRows(indexes)


	def get_selected_entities(self): # refactored version, ugly one in Page
		self.__debug('')
		#if not hasattr(self, 'SHOTLIST') and not hasattr(self, 'ENTITY_LIST2'):
		#	return []
		if not self.ENTITY_LIST2:
			err = CONFIG.UserError('No %ss loaded' % self.page_type.lower())
			self.show_error(err)
			raise err

		rows = self.view2().getSelected() # something selected signal
		return [row.sourcedata for row in rows]

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __view_signals():pass

##	def _on_page_selected(self):
##		self.__signal()
##		if hasattr(self, '_mixin__on_double_clicked'):
##			self._mixin__on_double_clicked(view, index)

	def on_double_clicked(self, view, index):
		self.__signal('%i/%i' % (index.row(),index.column()))
		if hasattr(self, '_mixin__on_double_clicked'):
			self._mixin__on_double_clicked(view, index)


	def _on_sidebar_filters_changed(self):
		self.__signal('')
		filters = self.sidebar.get_filters()
		if not filters:
			if self.config_page['auto_load']:
				# clean up this: supposed to show ALL assets etc on load
				# ie show everything when no filters
				# Shot Task Version NO.
				# Asset yes
				self.__critical('no filters - show everything')
				self.load(filters=None, _caller='_on_sidebar_filters_changed')
			else:
				self.views().clear()
		else:
			self.load(filters=filters, _caller='_on_sidebar_filters_changed')


	def _on_show_contextmenu(self, menu):
		self.__debug('')
		if 'Task' in menu.__class__.__name__:
			self._on_show_taskmenu(menu)
			return

		if hasattr(menu, 'reload_data'):
			raise DeprecationWarning('use signal__reload_data')

		if hasattr(menu, 'signal__reload_data'):
			menu.signal__reload_data.connect(
			    lambda: self.GRID.reload(clear=True))

		if hasattr(menu, 'signal_show_message'):
			menu.signal_show_message.connect(
			    lambda *x: self.widget.signal_show_message.emit(*x))

		if hasattr(menu, 'show_panel'):
			menu.show_panel.connect(lambda x: self.widget.show_panel.emit(x)) # decr

		if hasattr(menu, 'show_error'):
			menu.show_error.connect(lambda t, m: self.show_error(m, t))


# disabled for now
##		if hasattr(menu, 'export_data'): 			menu.export_data.connect(self.cmd_export_data)

		if hasattr(menu, 'signal_refresh_thumbnails'):
			menu.signal_refresh_thumbnails.connect(self.cmd_refresh_thumbnails)

		if hasattr(menu, 'signal_set_dirty'):
			menu.signal_set_dirty.connect(lambda x: self.widget.signal_set_dirty.emit(x))

		if hasattr(self, '_mixin__on_show_contextmenu'):
			self._mixin__on_show_contextmenu(menu)

	def _on_show_taskmenu(self, menu):
		self.__debug('')
		self.__signal(self.SIGNALS.connect(
			menu, 'signal_set_task_status', self, 'set_task_status'))
		self.__signal(self.SIGNALS.connect(
			menu, 'signal_set_task_artist', self, 'set_task_artist'))
		self.__signal(self.SIGNALS.connect(
			menu, 'signal_set_taskcomment_status', self, 'set_task_comment_status'))

	def _on_view_changed(self):
		self.__debug('')
		return

	def _on_grid_selection_changed(self, view, rows):
		self.__debug('')
		QtGui.QApplication.processEvents()
		if self.sub_tabs:
			# self.page_type=='Shot':
			self.__debug('call load on subtabs')
			self.sub_tabs.load([r.sourcedata for r in rows],
			                   self.projectname, '', '')
##			else:
##				self.__debug('call load on subtabs')
##				self.sub_tabs.load([r.sourcedata for r in rows],
##								   '', '', '')

		if self.page_type == 'Cut':
			self.__debug('this is Cut page, do nothing')
			return

		if self.details and self.details.isVisible():
			self.__debug('call self.details.set_values')
			self.details.set_values([r.sourcedata for r in rows])

		elif self.note_widget:
			# how to know is visible ASK FOR CURRENT TAB BITCH
			#and self.note_widget.isVisible():
			sourcedata = None
			if rows:
				sourcedata = rows[0].sourcedata

			import qshot.entities.note.note_sidepanel_scratch as note_sidepanel_scratch
			#print('reload(note_sidepanel_scratch.PANEL_load_notes)')
			#reload(note_sidepanel_scratch)
			self.__debug('call load on NotePanel')
			note_sidepanel_scratch.PANEL_load_notes(self.note_widget, self.page_type,
			                                        sourcedata)


	def _on_received_drop(self, view, cell, dropped):
		"""Handle dropped thumbnail"""
		self.__debug('')
		id = cell._rowSourceData['id']
		print id, dropped
		import qshot.gui.thumbnail
		print 'reload qshot.gui.thumbnail'
		reload(qshot.gui.thumbnail)

		if dropped[0].startswith('qshot_drag'):
			dropped[0] = eval(dropped[0].split('|')[-1])
			dropped[0] = dropped[0][0]['path']

		fit = ('','square')[self.page_type in ('Asset','User')]# move to config
		if self.page_type=='Project':
			fit = '16:9'

		if self.page_type=='Asset':
			if any([dropped[0].endswith(x) for x in ('.ma','.mb','.blend','.obj','.ztl')]):
				from qshot.sql.model import Asset
				ass = Asset.find_one(Asset.id==id)
				ass.path_ref = dropped[0]
				if not ass.path_root:
					ass.path_root = Path(dropped[0]).parent
				Asset.commit()
				self.GRID.reload(_caller='_on_received_drop')
				return
			elif Path(dropped[0]).isdir():
				from qshot.sql.model import Asset
				ass = Asset.find_one(Asset.id==id)
				ass.path_root = Path(dropped[0]).parent
				Asset.commit()
				self.GRID.reload(_caller='_on_received_drop')
				return

		qshot.gui.thumbnail.save_thumbnail(self, self.page_type, id, dropped[0],
		                                   fit=fit, widget=self, fancy_return=True)

	def _on_hotkey_pressed(self, hotkey):
		if hotkey in ('Ctrl+S', 'Ctrl+N', 'Ctrl+R', 'Ctrl+D', 'Ctrl+E')\
		   and self.note_widget:
			self.note_widget._on_hotkey_pressed(hotkey)




	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __pages(): pass

	def set_projectname(self, projectname):
		# this should be decrepated
		self.__debug('')
		projectname = str(projectname) # sip
		self.__debug("EntityPage.set_projectname('%s')" % projectname)

		self.clear()
		self.projectname = projectname

		if self._built:
			# save current project's view settings???
			self.load("%s.set_projectname('%s')" % (self.__class__.__name__, projectname))
			self._view_settings_apply()


	def _on_deselected(self):
		'''Called by StackedLayout.set_page > on_page_selected'''
		pass


	def _after_page_selected(self, previous_page, **kwargs):
		'''Called by Main.set_page. Page has already been switched when we get
		here.

		Automatic loading of data when showing a page for the first time is
		usually done from here.

		:param EntityPage previous_page: The previously shown page.
		This may be used to synchronize selection/entities between pages.'''
		self.__debug('')

		self.widget.set_debug_text.emit('')

		if kwargs.get('names'):
			self.__debug('syncing Shot/Take page; set toolbar stuff')
			self.toolBar.clear(blockSignals=True)
			self.toolBar.custom.setChecked(True)
			self.toolBar.custom.show()
			qth.setValue(self.toolBar.custom, True, True)
			qth.setValue(self.toolBar.shotnames, ','.join(kwargs['names']), True)

			# unset seqname - maybe we could have synced that, but keep it simple

			#if hasattr(self, 'seqname'):
			self.__debug("self.seqname=''")
			self.seqname = ''

			try:
				self.toolBar.initial_load()
			except:
				pass
			self.load('_after_page_selected')

		#self.gui
		if not self.widget.children():
			# TODO: DO WE WANT TO CALL BUILD HERE OR FROM SELF.ADD_PAGE
			# this messes up with load - initial load is always a pain
			# todo: autoload yeah no
			# y
			self.build()
			try:
				window = self.widget.parent().parent().parent()
				if window.BUILDING_WINDOW:
					return
			except:
				pass
			self._auto0000_lo00000ad()

	def _auto0000_lo00000ad(self):
		if self.config_page['auto_load']:
			self.load(None, _caller='_after_page_selected()')
			self.config_page['auto_load'] = -1

##			if self.page_type=='Project':
##				self.page.gui = self.page.page_layout
##				self.page.page_layout.gui.view_parent.setLayout(
##					self.page.CONTROLLER.viewManager.mainLayout)
##
##				self.page.page_layout.pagelayout_filters_changed.connect(
##					lambda flt: self.page.load(_caller='pagelayout_filters_changed',filters=flt))

##		self.widget.repaint()
##		if self.config_page['page_type']=='Asset':
##			window = self.widget.parent().parent().parent()
##			window.resize(self.widget.width()+1, self.widget.height())
##			QtGui.QApplication.processEvents()
##			window.resize(self.widget.width()-1, self.widget.height())
##			QtGui.QApplication.processEvents()



	def _toggle_views(self, which):
		self.__debug('')
		if not self.widget.isVisible():
			self.__signal('cancelled; page not visible')
		else:
			self.__signal('call controller.views.setLayout')
			self.CONTROLLER.views.setLayout(which)

	def _set_thumbnail_size(self, value):
		self.__debug('')
		self.CONTROLLER.views.setThumbSize(value)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __show_stuff():pass


	def show_error(self, err, title='Error'):
		self.__debug('')

		if isinstance(err, Exception):
			title = err.__class__.__name__
			message = str(err)
		else:
			message = err

		QtGui.QMessageBox.critical(self.widget, title,  message,
				                   QtGui.QMessageBox.Ok)

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __settings():pass

	def _view_Qsettings(self, etype='', projectname=''):
		self.__debug('')
		etype = etype or self.page_type
		projectname = projectname or getattr(self, 'projectname', '')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup('views')
		settings.beginGroup('%s/%s' % (etype, projectname))
		return settings

	def get_setting(self, what):
		self.__debug('')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)

		if what=='seqname':
			self.__error('storing seqname disabled')
			return ''
			return QtCore.toString(settings.value(self.projectname+'/seqname', default))
		elif what=='step':
			default_steps = qshot.config_tasks.get_steps('Shot', self.projectname)
			step = settings.value(self.projectname+'/step') # hmm
			if not step:
				step = default_steps[0]
			return step
		raise ValueError('Unknown QSettings key: %s' % what)


	def settings_save(self):
		self.__debug('')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)

##		if hasattr(self, 'splitter'):
##			settings.setValue('splitter_geometry', self.splitter.saveGeometry())
##			settings.setValue('splitter_state', self.splitter.saveState())

		if hasattr(self, 'step'):
			prefix = self.projectname+'/step'
			settings.setValue(prefix, self.step)
			self.__debug("    %s: '%s'" \
						 % (prefix , settings.value(prefix, '')))
		else:
			self.__debug("%sPage has no steps" % self.page_type)

	def _after_build__apply_settings(self):
		SPLASH.showMessage('Loading settings 1')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.page_type)
		SPLASH.showMessage('Loading settings')


	def cmd_refresh_thumbnails(self, fit=None):
		entities = self.get_selected_entities()
		import qshot.gui.thumbnail.thumbnail_scratch as thumbnail_scratch
		print 'RELOAD thumbnail_scratch'
		reload(thumbnail_scratch)
		thumbnail_scratch.refresh_thumbnails(self, entities, fit)


	def cmd_open_dir(self, paths=''):
		if isinstance(paths, basestring):
			paths = paths,

		if not paths or paths==('',):#('',) bah
			#page = self.current_page()
			rows = self.view().getSelected()

			if not rows:
				QtGui.QMessageBox.warning(self.gui.centralwidget,
								          'Angry man says:', 'Nothing selected.',
								          QtGui.QMessageBox.Ok)
				return

		if self.page_type!='Project':
			raise Exception('OPEN_DIR NOT IMPLEMENTED')

		paths = [r.sourcedata['path_root'] for r in rows]
		paths = [p for p in paths if p]

		if not paths:
			QtGui.QMessageBox.critical(self.gui.centralwidget,
						               'Can\'t do that!',
						               'The root folder has not been set for any of the selected items',
						               QtGui.QMessageBox.Ok)
			return

		missing = []
		for path in paths:
			if os.path.exists(path):
				if path.startswith('//'):
					path = path.replace('/','\\')
				os.startfile(path)
			else:
				missing.append(path)

		if missing:
			QtGui.QMessageBox.critical(self.gui.centralwidget, u'Error',
						               ('Could not find\n.%s\nPlease make sure that you\'re '
						                'connected to the server')%'\n'.join(missing),
						               QtGui.QMessageBox.Ok)
	def set_focus_searchfield(self):
		self.__debug('')
		self.page_layout.search_lineedit_UGLY.setFocus()






class _QtContext(object):
	def __init__(self, parent=None, layout=None):
		super(_QtContext, self).__init__(parent)
		self._parent = parent
		self._parentLayout = layout
		if hasattr(self, 'setMargin'):
			self.setMargin(0)
		if hasattr(self, 'setSpacing'):
			self.setSpacing(0)
		self.setContentsMargins(0,0,0,0)

class qHBoxLayout(_QtContext, QtGui.QHBoxLayout):
	pass
class qVBoxLayout(_QtContext, QtGui.QVBoxLayout):
	pass
class qWidget(_QtContext, QtGui.QWidget):
	pass
class qTabWidget(_QtContext, QtGui.QTabWidget):
	pass
class qGroupBox(_QtContext, QtGui.QGroupBox):
	pass
class _StatefulSplitter(qshot.qt.widgets.stateful.StatefulSplitter):
	def __enter__(self, *args): return self
	def __exit__(self, *args): return self