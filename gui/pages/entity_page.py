import time, datetime
from copy import deepcopy
_now = datetime.datetime.now

from qshot.qt import QtCore, QtGui#, QtWebKit
Qt, pyqtSignal = QtCore.Qt, QtCore.pyqtSignal


from qshot.gui.splashscreen import SPLASH

SPLASH.showMessage('Loading qshot.lib.qpath')
from qshot.lib.qpath import Path

SPLASH.showMessage('Loading qshot.lib.helpers')
import qshot.lib.helpers as h

SPLASH.showMessage('Loading qshot.qt.qthelpers')
import qshot.qt.qthelpers as qth

SPLASH.showMessage('Loading qshot.qt.color')
from qshot.qt.color import Color2

SPLASH.showMessage('Loading qshot.config_tasks')
import qshot.config_tasks

SPLASH.showMessage('Loading qshot.config')
import qshot.config as CONFIG
f = CONFIG.fieldnames

SPLASH.showMessage('Loading qshot.loggers')
import qshot.loggers as loggers


SPLASH.showMessage('Loading qshot.qt.icons')
import qshot.qt.icons as qicons

SPLASH.showMessage('Loading qshot.qgrid.controller')
import qshot.qgrid.controller

SPLASH.showMessage('Loading qshot.shotlist')
import qshot.shotlist

SPLASH.showMessage('Loading qshot.gui.threads')
import qshot.gui.threads as threads

SPLASH.showMessage('Loading qshot.gui.columnconfig')
import qshot.gui.columnconfig as columnconfig

SPLASH.showMessage('Loading qshot.gui.toolbar')
import qshot.gui.toolbar as toolbar

SPLASH.showMessage('Loading qshot.gui.settings')
import qshot.gui.settings

LABELS = False
SPLASH.showMessage('Loading qshot.gui.widgets')
from qshot.gui.widgets import RotatedLabel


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

	kuk = pyqtSignal()
	got_sequence_list = pyqtSignal(list)
	data_loaded = pyqtSignal(list)
	got_imseq = pyqtSignal(unicode, unicode, unicode)
	restore_defaults = pyqtSignal()
	show_panel = pyqtSignal(str)
	#model_data_changed = pyqtSignal()
	model_sorted = pyqtSignal(int, int, str)
	database_error = pyqtSignal(list)

	view_selection_changed = QtCore.pyqtSignal(list)
	set_window_title = QtCore.pyqtSignal(str)
	set_url = QtCore.pyqtSignal(dict)
	set_debug_text = QtCore.pyqtSignal(str)

	switch_to = QtCore.pyqtSignal(str, list)

	# belongs to VersionPage
	load_media_from_versionpage = QtCore.pyqtSignal(list)


	def __init__(self, parent, page):
		super(EntityPage_mainWidget, self).__init__(parent)
		self._WIDGET_NAME = page._PAGE_NAME# or self.__class__.__name__
		self.page = page


	def emit_restore_defaults(self):
		self.__signal('emit restore defaults')
		self.restore_defaults.emit()

class EntityPage(object):
	type = None
	SQL = False
	project_specific = False # always show regardless of project if False; otherwise hide when switching projects

	__logname = 'qgui.entity_pages.EntityPage'
	__debug = loggers.register_logger(__logname).debug
	__critical = loggers.register_logger(__logname).critical
	__signal = loggers.register_logger(__logname+'.signals').warn
	__error = loggers.register_logger(__logname+'.signals').error

	_classes = {}
	_defaults = {}
	_column_config = None

	#_auto_load = False

	def __init__(self, parent,
	             projectname = '',
	             controller = None,
	             #classes = None,
	             data = None,
	             groupBy = '',
	             columnConfig = None,
	             datasource = '', # cache/maya, sql
	             dataShitFuck = None, # yes, and...?
	             editable = None,
	             app_id = None,
	             parent_window_visible = False,
	             beta = None,
	             parent_widget = None,
	             globalGridConfig = None,
	             **kwargs):
		self.__critical('%s.__init__()' % self.__class__.__name__)

		if not app_id:
			raise ValueError('app_id')
		self.RECEIVED = []
		self._session = None
		self._app_id = app_id
		self._name = '%s_%s_%s' % (app_id[0], app_id[1], self.__class__.__name__)
		self._widget_name = self._name

		self._PAGE_NAME = '%s/%s' % (projectname, self.__class__.__name__)

		if not globalGridConfig:
			raise ValueError('globalGridConfig')

		self.globalGridConfig = globalGridConfig

		self._beta = beta

		self.columnConfig = columnconfig or self._column_config

		self.projectname = projectname
		self.args = locals().copy()
		del(self.args['self'], self.args['projectname'])
		self.SIGNALS = SignalSlotManager(self)

		for k, v in self._defaults.items():
			if self.args.get(k) is None:
				self.args[k] = v

		self.loader = None

		self.widget = EntityPage_mainWidget(parent, self)

		self.widget.setContentsMargins(0,0,0,0)
		self.widget.daddy = self
		self.widget.kuk.emit()

		# child window - set to None until they're created
		self._mail_window = None

		# will be set to True when page contents are built, upon selecting the page
		self._built = False
		self._parent_window_visible = False
		self._view_settings = {}

		self._init_slots()
		#self._init_threads()

	@property
	def session(self):
		self.__debug('')
		if not self._session:
			from qshot.sql2.session import SESSION
			self._session = SESSION
		return self._session


	def _init_slots(self):
		self.__debug('')
		self.__signal(self.SIGNALS.connect(
		    self.widget, 'data_loaded', self, '_on_data_loaded'))

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __build():pass



	def build(self):

		if self.type not in ('Shot', 'Project'):
			# ugly temp hack to ONLY use full page layout with Shot
			return self.build_old()

		self.__critical('BUILD %sPage' % self.type)
		self.main_layoutX = QtGui.QHBoxLayout(self.widget)
		#self.main_layoutX.addWidget(QtGui.QLabel('main_layoutX'))
		self.main_layoutX.setContentsMargins(0, 0, 10, 0) # ltrb
		self.main_layoutX.setSpacing(0)

		#if self.type=='Shot':
		self._add_view()

		if self.type=='Shot':
			subtabs_splitter = self.add_subtabs()
			self.sidebar = self.add_funky_sidebar()
		self.toolBar = self._set_toolbar()
		#self.sidebar = self.add_funky_sidebar()
		self.sidebar_right = self.add_sidebar_right()

		if self.type=='Shot':
			from qshot.entities.shot.page.shot_page_layout import ShotPageLayout
			self.page_layout = ShotPageLayout(self.widget, self._widget_name)
		elif self.type=='Project':
			from qshot.entities.project.page.project_page_layout import PageLayout
			self.page_layout = PageLayout(self.widget, self._widget_name)
			self.page_layout.detailpage_saved_updates2.connect(self.INJECT_PROJECT_CHANGES_LALALA)
			self.page_layout.detailpage_saved_new2.connect(self.INJECT_NEW_PROJECT_LALALA)
			self.page_layout.show_info_popup2.connect(self.show_info_popup)
			#subtabs_splitter = self.page_layout._add_subtabwidget_tabs()
		elif self.type=='User':
			from qshot.entities.user.page.user_page_layout import PageLayout
			self.page_layout = PageLayout(self.widget, self._widget_name)
			self.page_layout.detailpage_saved_updates2.connect(self.INJECT_PROJECT_CHANGES_LALALA)
			self.page_layout.detailpage_saved_new2.connect(self.INJECT_NEW_PROJECT_LALALA)
			#subtabs_splitter = self.page_layout._add_subtabwidget_tabs()
		else:
			from qshot.gui.pages.page_layout import PageLayout
			self.page_layout = PageLayout(self.widget, self._widget_name,
		                                  self.sidebar, self.sidebar_right)

		if isinstance(self.page_layout, QtGui.QWidget):
			self.page_layout_widget = self.page_layout
		else:
			self.page_layout_widget = self.page_layout.widget
		self.main_layoutX.addWidget(self.page_layout_widget)

		if self.type=='Shot':
			self.page_layout._sidebar_layout.addWidget(self.sidebar)

		if hasattr(self, 'CONTROLLER'):
			self.page_layout._view_mainLayout = \
			    self.CONTROLLER.views.setupLayout(self.page_layout_widget)
		else:
			self.page_layout.set_main_layout()

		if self.type=='Shot':
			center_top = self.page_layout._splitter_center__top_frame
			center_top.addWidget(self.toolBar)
			center_top.addLayout(self.page_layout._view_mainLayout)

			center_bottom = self.page_layout._splitter_center__bottom_frame
			center_bottom.addWidget(subtabs_splitter)

			self.page_layout._layout_left.insertWidget(2, self.sidebar_right)

		if self.type=='Shot':
			from qshot.entities.shot.page.shot_page import DetailsPane
			self.details_pane = DetailsPane(self.widget)
			self.page_layout._splitter_mainx.addWidget(self.details_pane)

		self._init_slots_after_build()
		self._init_threads(self.main_layoutX)
		self._after_build() # this must be last

		self._built = True


	def add_subtabs(self):
		self.page_layout._add_subtabwidget_tabs()

		return self.page_layout.sub_tabs


	def build_old(self):
		self.__critical('BUILD %sPage' % self.type)



		'''
		   |---------------|--------------------------|------------------|
        l  |  sidebar_left |   layout_views           |  toolbar_right   |
        a  |               |   ---------------------  |                  |
		y  |               |   topbar                 |                  |
		o  |               |   views                  |                  |
		u  |               |   bottombar              |                  |
		t  |               |                          |                  |
		   |---------------|--------------------------|------------------|
		'''

		from qshot.gui.widgets import RotatedLabel
		def WITH(x):
			return x is not None

		self.main_layout = QtGui.QHBoxLayout(self.widget)

		if WITH(self.main_layout):
			self.main_layout.setMargin(0)

			if CONFIG.debug['show_layout_labels']:
				self.main_layout.addWidget(RotatedLabel('EntityPage.layout'))

##			self.sidebar = self.add_funky_sidebar()
##
##			if WITH(self.sidebar):
##				sidebar_daddy = QtGui.QVBoxLayout(self.widget)
##				self.main_layout.addLayout(sidebar_daddy)
##				sidebar_daddy.addWidget(self.sidebar)
##				sidebar_daddy.setContentsMargins(0,0,0,0)
##				self.sidebar.setFixedWidth(250)

			self.layout_center = QtGui.QVBoxLayout(self.widget)

			if WITH(self.layout_center):
				self.main_layout.addLayout(self.layout_center)
				self.layout_center.setContentsMargins(0,0,0,0) # ltrb

				if CONFIG.debug['show_layout_labels']:
					self.layout_center.addWidget(
					    QtGui.QLabel('EntityPage.layout_views'))

				# ADD VIEWS
				self._add_view()
				self.view_parent = self.CONTROLLER.views.setupLayout(None)

				# ADD TOOLBAR
				# (after adding views, cause toobar needs the view controller)
				#try:
				self.toolBar = self._set_toolbar()#height=25
				if self.toolBar:
					self.toolBar.setContentsMargins(0,7,0,0) # ltrb
					self.layout_center.addWidget(self.toolBar)

				if self.type!='Shot':
					print 'temp layout hack'
					self.layout_center.addLayout(self.view_parent)

				#self.add_subtabs()

			try:
				self.sidebar_right = self.add_sidebar_right()
				self.main_layout.addWidget(self.sidebar_right)
			except:
				pass

		self._init_slots_after_build()
		self._init_threads(self.main_layout)
		self._after_build() # this must be last

		self._built = True



	def add_funky_sidebar(self):
		'''Todo: Make this page and project dependent'''
		self.__debug('')
		if self.type=='Shot':
			import qshot.entities.shot.page.shot_sidebar # default module; just for ide navigation

			module = self._get_module(self.projectname, 'shot_sidebar')

			##		project_override_dir = Path(qshot.rootdir, 'projects/%s/gui/pages/shot' % self.projectname)
			##
			##		if Path(project_override_dir, 'shot_sidebar.py').exists():
			##			import imp
			##			modules = imp.find_module('shot_sidebar', [project_override_dir])
			##			shot_sidebar_override = imp.load_module('shot_sidebar', *modules)
			##
			##			return shot_sidebar_override.ShotSidebar(self.widget, self.projectname)

			return module.SideBar(self.widget, self.projectname)

		elif self.type=='Project':
			#import qshot.entities.project.page.project_sidebar as sidebar
			#return sidebar.SideBar(self.widget, self.projectname)
			return QtGui.QWidget()
		else:
			return QtGui.QWidget()

	def _set_toolbar(self, width=None, height=None):
		pass

	def _add_view(self):
		self.__debug('')

		self.args['kwargs'].pop('classes','')# temp

		self.CONTROLLER = qshot.qgrid.controller.Controller(
		                            name = '%s/%s' % (self._name, self.projectname),
		                            app_id = self._app_id,
		                            parent = self.widget,
		                            classes = self._classes,
		                            data = self.args['data'],
		                            columnConfig = self._column_config.columns,
		                            groupBy = self.args['groupBy'],
		                            editable = self.args['editable'],
		                            globalGridConfig = self.args['globalGridConfig'],
		                            **self.args['kwargs'])


	def _after_build(self): # signal?
		self._after_build__apply_settings()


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

			self.CONTROLLER.VIEW.selectionChanged2.connect(
				lambda x: self.widget.view_selection_changed.emit(x))

			self.CONTROLLER.VIEW.selectionChanged2.connect(
				self._on_selection_changed)

			self.CONTROLLER.VIEW.doubleClicked.connect(self.on_double_clicked)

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
		self.__debug('')

##		if getattr(self, 'toolBar') is not None:
##			self.toolBar.setEnabled(True)
##		elif hasattr(self, 'gui') and  getattr(self.gui, 'toolBar') is not None:
##			self.gui.toolBar.setEnabled(True)

		self.widget.setCursor(Qt.ArrowCursor)

	def add_bottombar(self):
		pass

	def add_sidebar_left(self, width=40):
		pass

	def add_sidebar_right(self):
		pass

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __data():pass

	def _before_load(self, clear=True, maintain_selection=False, select_rows=None):
		self.__debug('')

		self.disable_toolbar()

		if select_rows:
			self.selected_rows = select_rows
		elif maintain_selection:
			self.selected_rows = [x.treeItemx.get('id')['value']\
			                      for x in self.view().getSelected()\
			                      if not x.item.isGroupingRow]
		else:
			self.selected_rows = []

		if clear:
			self.clear()
			QtGui.QApplication.processEvents()




	def _on_data_loaded(self, entitylist=None, inject=False):
		self.__critical('%s._on_data_loaded() - %s entities' % (self.__class__.__name__, len(entitylist)))
# wtf
##		if isinstance(entitylist, list) and len(entitylist)==1:
##			entitylist = entitylist[0]

##		if entitylist is not None:
##			self.SHOTLIST = entitylist
##		else:
##			entitylist = qshot.shotlist.ShotList(empty=True)

		if not entitylist:
			self.clear()
			self.enable_toolbar()
			return

		if not isinstance(entitylist, list):
			raise TypeError('30939')
		elif entitylist:
			if not isinstance(entitylist[0], dict):
				raise TypeError('23020')

		# todo: Copying shold happen deeper down, but do it here to be on teh safe side
		#entitylist_copy = [e.copy() for e in entitylist]
		if inject:
			self.ENTITY_LIST2.extend(entitylist)
		else:
			self.ENTITY_LIST2 = entitylist

##		KUK = []
##		tm = time.time()
##		for i in range(100):
##			KUK.extend(deepcopy(entitylist))
##		print 'DEEPCOPY %i items, %s seconds' % (len(KUK), time.time()-tm)
##		KUK = []
##		tm = time.time()
##		for i in range(100):
##			KUK.extend([e.copy() for e in entitylist])
##		print '[:] %i items, %s seconds' % (len(KUK), time.time()-tm)

		#try:
		#entitylist_data = entitylist.extract()
##		except:
##			print 'solan EntityList cock'
##			entitylist_data = entitylist

		# todo: store groupBy, sortBy somewhere
		if CONFIG.debug['print_load_time']:
			tm = time.time()
			print 'H28A %s - %s._on_data_loaded() > call updateView()' \
				  % (_now().strftime('%S:%f'), self.__class__.__name__)

		# ======================================================================
		# UPDATE VIEW data - s
		self.CONTROLLER.updateView(entitylist,
		                           emit_layout_changed = False,
		                           inject = inject,
		                           **self.args['kwargs'])
		# ======================================================================

		if CONFIG.debug['print_load_time']:
			print 'H28A %s - updateView done: %s sec' \
			      % (_now().strftime('%S:%f'), round(time.time()-tm,4))
			print 'H28A' + (' '*13) + 'total: %s sec' \
			      % round(time.time()-CONFIG.debug['load_time_total'], 5)
		#self._emit_layoutChanged() # disabkled in 2.0, maybe we don't need?

		self.CONTROLLER.MODEL.DATA_EDITED.connect(self._on_data_edited)
		self.CONTROLLER.MODEL.DATA_SORTED.connect(lambda *x: self.widget.model_sorted.emit(*x))

##		if self._use_thumbnailthread() and self.has_thumbnails():
##			try:
##				self._run_thumbnail_thread()
##			except Exception as err:
##				self.__error(err)

		# this doesnt work on ProjectPage, UserPage
		self.widget.set_window_title.emit(self.get_info())

		if getattr(self, 'selected_rows', None):
			self.select_rows(self.selected_rows)

		self.enable_toolbar()

		#self.widget.model_data_changed.emit()
		QtGui.QApplication.processEvents()

	#@execute_with_catch
	#@execute_protected
	def _on_data_edited(self, column, rowdata, value, bugfixwhore):
		if isinstance(column, list):
			column = column[0]
		if isinstance(value, dict) and 'VALUE' in value:
			value = value['VALUE']
		#self.widget.model_data_changed.emit() # first or last?
		if bugfixwhore in self.RECEIVED:
			self.__signal('already received, abort')
			self.RECEIVED.append(bugfixwhore)
			return
		self.RECEIVED.append(bugfixwhore)

		self.__signal('received model.DATA_CHANGED')
		import qshot.write
		self.widget.setCursor(Qt.BusyCursor)

		#if CONFIG._is_dev:
		changed_records = qshot.write.set_value(self.type, rowdata['id'], column['code'], value)
		self._after_data_changed(rowdata['id'], column['code'], value, [changed_records])
##		else:
##			try:
##				changed_records = qshot.write.set_value(self.type, rowdata['id'], column['code'], value)
##				self._after_data_changed(changed_records)
##			except Exception as err:
##				self.__error('_on_data_edited: %s' % err)
##				self.widget.database_error.emit([err])
##				self.load('database error')

		self.widget.setCursor(Qt.ArrowCursor)

	def INJECT_PROJECT_CHANGES_LALALA(self, changed):
		entities_by_id = dict((int(e['id']),e) for e in self.ENTITY_LIST2)
		rows_by_id     = dict((int(e['id']['value']),e) for e in self.data())

		for ID, key, value in changed:
			data = entities_by_id[ID['id']]
			data[key] = value
			if key=='path_thumbnail':
				key = 'thumbnail'
			row  = rows_by_id[int(ID['id'])]
			cell = row.get(key)
			if cell:
				cell.inject(value, self.model())

	def INJECT_NEW_PROJECT_LALALA(self, new):
		if not isinstance(new, (list,tuple)):
			raise TypeError('39238: Expected list')
		self._on_data_loaded(new, inject=True)



	def _after_data_changed(self, id, colname, value, changed_records):
		'''Called by _on_data_edited, set_task_status,
		set_task_comment_status, set_task_artist - after an edit has been
		saved to the database'''
		self.__debug('update data after database commit: %s.%s = %s' % (changed_records[0], colname, value))

		def inject(colname, id, value):
			self.__debug('inject data; %s %s' % (id, value))

			entity = [e for e in self.SHOTLIST if e.id==id][0]
			row = self.data().find_one('id', id)
			c = row.get(colname) # cell data
			#value = changed_records[0][colname]
			entity[colname] = value
			c['value'] = c['value_sort'] = c['value_edit'] = value
			c['value_display'] = (str(value), '')[value is None]

		inject(colname, id, changed_records[0][colname])

		if colname in ('cut_in', 'cut_out'):
			duration = changed_records[0]['cut_duration']
			inject('cut_duration', id, duration)
			inject('seconds', id, h.sec2str(float(duration)/24, decimals=1, shortname=True))

			row = self.data().find_one('id', id)
			#shotdata['seconds'] = h.sec2str(float(shotdata['cut_duration']) / 24, shortname=True, decimals=1)

			#if changed_records[0].cut_out < changed_records[0].cut_in:
			wrong = changed_records[0].cut_out < changed_records[0].cut_in\
			    or changed_records[0].cut_duration < 0

			for k in ('cut_in', 'cut_out', 'cut_duration'):
				cell = self.data().find_one('id', id).get(k)
				if wrong and cell['value'] is not None:
					self.data().SET_COLOR_2('text', k, row, -1, Color2('red'))
				else:
					self.data().SET_COLOR_2('text', k, row, -1, None)

			self._emit_layoutChanged()

##		if updated:
##			inject = {}
##			for s in self.SHOTLIST:
##				imseq_info = s.data.image_sequence_info
##				if imseq_info:
##					if s.data.image_sequence not in (None, '', '...'):
##						inject[s['id']] = {
##							#'qube': s.data.qube,
##							'image_sequence': s.data.image_sequence,
##							'image_sequence_info': imseq_info,
##							'image_sequence_info': '%s\n%s old' % (imseq_info['modified_str'],
##							                                 imseq_info['modified_age'])
##						}
##						if 'qube' in s.data:
##							inject[s['id']]['qube'] = s.data.qube
##			self.load('pelle_sql_save',
##			          clear=False,
##			          inject=inject,
##			          maintain_selection=True)


	def get_url_data(self, items=None):
		return {
		    'project': self.projectname,
		    'seqs': sorted(set([s.seqname for s in self.SHOTLIST]))
		}


	def get_info(self, items=None):
		if not self.__dict__.get('SHOTLIST'):
			return ''
		count_all = len(self.SHOTLIST)
		items = items or []
		count_selected = len(items)

		what = self.type.lower()
		if count_all==0:
			text = ''
		elif items and count_all!=count_selected:
			text = '%i/%s %ss' % (count_selected, count_all, what)
		else:
			text = '%i %ss' % (count_all, what)
		self.__debug(text)
		return text


	def _emit_layoutChanged(self):
		if CONFIG.QUBE_GROUPSHIT:
			if self.model().modelGroupBy=='qube' \
			   and getattr(self, '_qube_fetched') is False:
				return
		self.model().layoutChanged.emit()

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __commands(): pass


	def _save_task(self, ids, **kwargs):
		self.__debug('')
		import qshot.sql.save
		reload(qshot.sql.save)
		events = qshot.sql.save.save_task(ids, **kwargs)
		#self._after_data_changed(events)
		self.load('after task saved', force=True)


	def set_task_status(self, ids, value):
		self.__debug('')
		self._save_task(ids, status=value)


	def set_task_comment_status(self, ids, value):
		self.__debug('')
		self._save_task(ids, comment_status=value)


	def set_task_artist(self, ids, value):
		self.__debug('')
		self._save_task(step, ids, artist=value)

	def __threads():pass

	def _on_found_imseq(self, shotname, imseq_version, emit_layoutChanged=True): # todo: move UP ^
		self.__debug('')
		row = self.data().find_one('code', str(shotname))
##		try:
##			row['image_sequence_info'].inject(imseq)
##		except:
##			pass
		if row and imseq_version not in (None, [19865623]):
			row['version_latest'].inject(imseq_version)
		self._emit_layoutChanged()
	"""
		# signalled by ImseqThread for each imseq that is found.
		# Adds the imseq path to TreeView.Data *and* shotlist

##		if loggers.annoying_logging['gui.threads.ImseqThread']:
##			self.__signal('')
		if self.type=='Take':
			imseq, imseq_info = imseq['HACK']
		else:
			imseq = imseq[0] # passed inside list, to preserve object
			imseq_info = imseq.info

		# solan imseq takes hacking
		if self.projectname=='solan' and '_VERSION' in imseq:
			imseq = ''

		# update view's data
		# TODO: refactor, extract row get?
		# solamn thumbnail thread has similar
		rows = [(i,s) for i, s in enumerate(self.data())\
	              if s['name']['value']==shotname]
		if not rows:
			return
		else:
			rownum, row = rows[0]
		del(rows, i, s)

		for k in ('value', 'value_display', 'value_edit', 'value_sort'):
			row['image_sequence'][k] = imseq
		row['image_sequence_info'] = imseq_info

		# todo: solan/pelle specific
		if '%' in imseq and not imseq_info['missing']:
			# beta hack
			try:
				# hm, this or cut in/out. audio gonna be wrong
				imseq_realpath = imseq % imseq_info.get('framerange',
					        imseq_info.get('VERSION_framerange'))[0]
			except:# solan takes BETA HACK
				try:
					imseq_realpath = str(imseq) % imseq_info['framerange'][0]
				except:
					imseq_realpath = 'ERROR-3939'

			row['image_sequence']['value_display'] = imseq

		if 'imseq_status' in row:
			row['imseq_status'].update({
		        'value': imseq_info,
		        'value_display': imseq_info['status']
		    })

		if imseq_info.get('modified_str'):
			row['_SOURCE_DATA']['image_sequence_info'] = imseq_info['modified_str']
			row['image_sequence_info'].update({
			    'value': imseq_info['modified_str'],
			    'value_display': '%s\n%s old' % (imseq_info['modified_str'],
			                                     imseq_info['modified_age'])
			})

		# CHANGE THIS TO NEW STYLE
		#self.data().setTooltip(rownum, row)
		#self.data().setText_imseq_html(row)

		if emit_layoutChanged and self.projectname!='solan':
			self._emit_layoutChanged()

		# update original shotlist
		if str(shotname) not in self.SHOTLIST.named:
			# todo: cancel old thread
			# most likely, this is from and old thread and no longer interesting
			print 'Cancel outdated thread callback', str(shotname)
			return

		self.SHOTLIST.named[str(shotname)].update({
	        'image_sequence': unicode(imseq),
	        'image_sequence_info': imseq_info
	    })

		if self.projectname=='solan':
			import qshot.solan.solan_imseqs
			if CONFIG.reload_scripts: reload(qshot.solan.solan_imseqs)
			return qshot.solan.solan_imseqs.solan_Shot__on_found_image_sequence(
			    self, row, imseq, imseq_info, emit_layoutChanged)

		return row
	"""

	def _init_threads(self, parent):
		# Bobby Banana wanted to join the party
		self.__debug('')
		self.threads = threads.ThreadManager(parent, beta=self._beta)
##		self.threads.thread_started.connect(
##		    lambda: self.sidebar_right.spinner.on_thread_started(self.threads))
##		self.threads.thread_stopped.connect(
##		    lambda: self.sidebar_right.spinner.on_thread_stopped(self.threads))


	def thread_run(self, what):
		pass


	def thread_stop(self, what):
		self.__debug('')
		try:
			self.threads.stop_thread(what)
		except AttributeError:
			self.__error("%sPage has no thread named '%s'" % (self.type, what))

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
			self.widget.set_window_title.emit('')
			QtGui.QApplication.processEvents()

		# stop any running threads belonging to page (what others are there?)
		# todo: better way of stopping threads on page load
		self.thread_stop('ImseqThread')


	def select_rows(self, ids):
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


	def get_selected_entities(self): # refactored version, ugly one in ShotPage
		self.__debug('')
		if not hasattr(self, 'SHOTLIST'):
			return []
		if not self.SHOTLIST:
			err = UserError('No %ss loaded' % self.type.lower())
			self.show_error(err)
			raise err

		selectedRows = self.view2().getSelected() # something selected signal
		selectedShots = []
		for row in selectedRows:
			# todo: extract this to treeView
			# todo: ignore disabled shots
			selectedShots.append(row.treeItemx.get('name')['value'])
		shots = [s for s in self.SHOTLIST.shots if s['name'] in selectedShots]
		self.__debug('got %i shots' % len(shots))

		return shots


	def get_enabled_entities(self):
		#print('get_enabled_entities Not implemented')
		return self.SHOTLIST.shots

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __view_slots():pass

	def on_double_clicked(self, index):
		self.__signal('%i/%i' % (index.row(),index.column()))


	def _on_show_contextmenu(self, menu):
		self.__debug('')
		if isinstance(menu, list):
			menu = menu[0]
		if hasattr(menu, 'reload_data'):
			def reload_data():
				self.__debug('')
				self.load('_on_show_contextmenu',
				          clear=True, maintain_selection=True)
			menu.reload_data.connect(reload_data)
		if hasattr(menu, 'export_data'):
			menu.export_data.connect(self.cmd_export_data)


	def _on_show_taskmenu(self, menu):
		self.__debug('')
		menu = menu[0]
		self.__signal(self.SIGNALS.connect(
	        menu, 'set_task_status_sig', self, 'set_task_status'))
		self.__signal(self.SIGNALS.connect(
	        menu, 'set_task_artist_sig', self, 'set_task_artist'))
		self.__signal(self.SIGNALS.connect(
	        menu, 'set_task_comment_status_sig', self, 'set_task_comment_status'))

	def _on_view_changed(self):
		self.__debug('')
		return

	def _on_selection_changed(self, rows):
		if hasattr(self, 'sub_tabs'):
			self.sub_tabs.load([r.sourcedata for r in rows])

	#---------------------------------------------------------------------------
	#---------------------------------------------------------------------------

	def __pages(): pass

	def set_projectname(self, projectname):
		# this should be decrepated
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


	def show_info_popup(self, lines, timeout=4000):
		self.__debug('')
		from qshot.qt.gpl.message import PopupMessageWidget
		popup = PopupMessageWidget(self.widget)
		popup.showMessage('<br>'.join(lines), timeout=timeout)

		left_pos = (self.widget.width()/2) - (popup.width()/2)
		popup.updatePosition(QtCore.QPoint(left_pos, 30))
		return popup

	def show_error(self, err, title='Error'):
		self.__debug('')

		if isinstance(err, Exception):
##			if err.__class__.__name__ not in ('UserError', 'ShotgunError', 'WindowsError', 'OSError'):
##				message = errorType + str(err)
##			else:
##				message = str(err)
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
		etype = etype or self.type
		projectname = projectname or getattr(self, 'projectname', '')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup('views')
		settings.beginGroup('%s/%s' % (etype, projectname))
		return settings

	def get_setting(self, what):
		self.__debug('')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.type)

		if what=='seqname':
			self.__error('storing seqname disabled')
			return ''
			return QtCore.toString(settings.value(self.projectname+'/seqname', default))
		elif what=='step':
			default = qshot.config_tasks.get_steps('Shot', self.projectname)
			step = settings.value(self.projectname+'/step', default) # hmm
			return step
		raise ValueError('Unknown QSettings key: %s' % what)


	def settings_save(self):
		self.__debug('')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.type)

##		if hasattr(self, 'splitter'):
##			settings.setValue('splitter_geometry', self.splitter.saveGeometry())
##			settings.setValue('splitter_state', self.splitter.saveState())

		if hasattr(self, 'step'):
			prefix = self.projectname+'/step'
			settings.setValue(prefix, self.step)
			self.__debug("    %s: '%s'" \
			    % (prefix , settings.value(prefix, '')))
		else:
			self.__debug("%sPage has no steps" % self.type)

	def _after_build__apply_settings(self):
		SPLASH.showMessage('Loading settings 1')
		settings = QtCore.QSettings(*self._app_id)
		settings.beginGroup(self.type)
		SPLASH.showMessage('Loading settings')
##
##		if hasattr(self, 'splitter'):
##			geometry = settings.value('splitter_geometry', None)
##			if geometry:
##				self.splitter.restoreGeometry(geometry)
##				self.splitter.restoreState(settings.value('splitter_state', None))



	def cmd_export_data(self, format):
		import qshot.scratch
		reload(qshot.scratch)
		qshot.scratch.export_data(
		    self.data(),
		    self.columns().getColumnNames(False),
		    format)



def export_data(data, columnnames, format='csv'):
	1
	from qshot.lib.dicts import odict
	page = self.current_page()
	data_orig = page.SHOTLIST.extract(deepcopy=True)
	data = []
	for d in data_orig:
		if d['status']=='ip':
			continue
		dd = odict()
		for k in ('name', 'sequence', 'shot', 'layer', 'take'):
			dd[k] = d[k]
		#dd['finished'] = d['finished']
		#dd['path'] = d['image_sequence'].replace('N:/solan/footage/takes.csv','')
		#dd['notes'] = d['notes']
		#data.append(dd)
		d['imseq_status'] = d['imseq']['status']
		d['missing_frames'] = d['imseq']['missing_frames']
		#d['synced'] = d['synced']['value']

		for k in ('tech', '_sql', '_source_obj', 'imseq', 'image_sequence_info',
	              'seconds', 'cut_duration', 'audio', 'nicename'):
			d.pop(k, None)

		#if 'imseq' in d:# and '_sql' in d['imseq']:
		#	d['imseq'] = d['imseq'].copy()
		#	d['imseq'].pop('_sql', None)
		d.pop('imseq_info', None)
		d.pop('imseq_info', None)
		data.append(d)

	from qshot.sql.util.write_csv import write_csv
	csv = Path('N:/solan/footage/reports/takes.csv').append_date(now=True)
	try:
		write_csv(
	        fieldnames = data[0].keys(),
	        dictrows = data,
	        filename = csv)
	except Exception as err:
		page.show_error(title = err.__class__.__name__,
	                    err = err)

	csv.startfile()
	QtGui.QMessageBox.information(self.window, 'Happy Monkey',
                                  'Set Separator options to tab when opening in OpenOffice',
                                  QtGui.QMessageBox.Ok)




class DockArea(QtGui.QMainWindow):
	def setupUi(self, MainWindow):

		self.centralwidget = QtGui.QWidget(MainWindow)

		self.mainLayout = QtGui.QVBoxLayout(self.centralwidget)

		#self.groupBox = QtGui.QGroupBox(self.centralwidget)

		#self.verticalLayout.addWidget(self.groupBox)
		MainWindow.setCentralWidget(self.centralwidget)
		self.bot_dockWidget = QtGui.QDockWidget(MainWindow)
		self.bot_dockWidget.setAllowedAreas(QtCore.Qt.BottomDockWidgetArea|QtCore.Qt.RightDockWidgetArea)

		self.dockWidgetContents = QtGui.QWidget()

		self.bot_dockWidget.setWidget(self.dockWidgetContents)
		MainWindow.addDockWidget(QtCore.Qt.DockWidgetArea(8), self.bot_dockWidget)
		self.right_dockWidget = QtGui.QDockWidget(MainWindow)
		self.right_dockWidget.setFeatures(QtGui.QDockWidget.AllDockWidgetFeatures)
		self.right_dockWidget.setAllowedAreas(QtCore.Qt.AllDockWidgetAreas)

		self.right_dockWidgetContents = QtGui.QWidget()

		self.right_dockWidget.setWidget(self.right_dockWidgetContents)
		MainWindow.addDockWidget(QtCore.Qt.DockWidgetArea(2), self.right_dockWidget)





##class PageLayout(QtGui.QWidget):
##	_WIDGET_NAME = 'PageLayout'
##	def __init__(self, parent, widget_name, sidebar, sidebar_right):
##		from qshot.entities.shot.page.shot_page import qGroupBox, qHBoxLayout, qVBoxLayout, \
##		     qTabWidget, qWidget, RotatedLabel, SIDEBAR_WIDTH, FitteTab, LABELS, \
##		     _StatefulSplitter
##		super(PageLayout, self).__init__(parent)
##		self._WIDGET_NAME = widget_name
##		self.SIDEBAR = sidebar
##		self.SIDEBAR_RIGHT = sidebar_right
##		#self.parent = parent
##		#self.view_controller = view_controller
##
##		self.main_layoutX = qHBoxLayout(self)#.main_layoutX
##
##		def WITH(x):
##			return True
##		if WITH(self.main_layoutX):
##			if LABELS:
##				self.main_layoutX.addWidget(RotatedLabel('main_layoutX'))
##
##			sidebar_widget = qWidget(self)
##			if WITH(sidebar_widget):
##				self.main_layoutX.addWidget(sidebar_widget)
##				sidebar_widget.setMinimumWidth(SIDEBAR_WIDTH)
##				sidebar_widget.setMaximumWidth(SIDEBAR_WIDTH)
##
##				# sidebar_widget_layout
##				sidebar_widget_layout = qVBoxLayout(sidebar_widget)
##				if WITH(sidebar_widget_layout):
##					sidebar_widget.setLayout(sidebar_widget_layout)
##					sidebar_widget_layout.setContentsMargins(10, 10, 0, 10) # ltrb
##
####					buttons = qHBoxLayout()
####					sidebar_widget_layout.addLayout(buttons)
####
####					save_search = QtGui.QPushButton('')
####					save_search.setMaximumWidth(16)
####					save_search.setMaximumHeight(16)
####					save_search.setIcon(qicons.actions.save_grey.getQIcon())
####					buttons.addWidget(save_search)
####
####					menu = QtGui.QMenu()
####					from qshot.qt.qthelpers import makeAction
####					makeAction(menu, 'Save Filters')
####					makeAction(menu, 'Edit Saved Filters...')
####					menu.addSeparator()
####					makeAction(menu, 'My Tasks')
####					makeAction(menu, 'My happy filter')
####					makeAction(menu, 'Some shit I saved')
####
####					save_search.setMenu(menu)
####
####					spacerItem = QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
####	                                   QtGui.QSizePolicy.Minimum)
####					buttons.addItem(spacerItem)
######
######					fullscreen = QtGui.QPushButton('fullscreen')
######					fullscreen.setMaximumWidth(50)
######					fullscreen.setMaximumHeight(15)
######					self.FULLSCREEN = False
######					def FULLSCREN(*x):
######						if not self.FULLSCREEN:
######							self.parent().parent().parent().parent().showFullScreen()
######							self.FULLSCREEN = True
######						else:
######							self.parent().parent().parent().parent().showNormal()
######							self.FULLSCREEN = False
######					fullscreen.clicked.connect(FULLSCREN)
######					buttons.addWidget(fullscreen)
##
##
##					self.spacer(sidebar_widget_layout, 1, 20)
##					if LABELS:
##						sidebar_widget_layout.addWidget(QtGui.QLabel('sidebar_widget'))
##
##
####					from qshot.qt.widgets.separator import Separator
####					sep = sidebar_widget_layout.addItem(Separator())
##
##					sidebar_groupbox = qGroupBox()
##					if WITH(sidebar_groupbox):
##						sidebar_groupbox.setContentsMargins(0, 0, 0, 0)
##						sidebar_groupbox.setFlat(True)
##
##						self._sidebar_layout = QtGui.QVBoxLayout()
##						self._sidebar_layout.setContentsMargins(0, 10, 20, 0) # ltrb
##						if LABELS:
##							self._sidebar_layout.addWidget(QtGui.QLabel('_sidebar_layout'))
##
##						sidebar_groupbox.setLayout(self._sidebar_layout)
##						sidebar_widget_layout.addWidget(sidebar_groupbox)
##
##						# search lineEdit
##						qHbox = qHBoxLayout()
##						if WITH(qHbox):
##							self._sidebar_layout.addLayout(qHbox)
##							qHbox.setContentsMargins(0, 0, 0, 0) # ltrb
##
####							fisk = QtGui.QPushButton('s ')
####							fisk.setFlat(True)
####							fisk.setMaximumWidth(15)
####							qHbox.addWidget(fisk)
####							fisk = QtGui.QPushButton(' x')
####							fisk.setFlat(True)
####							fisk.setMaximumWidth(15)
####							qHbox.addWidget(fisk)
##
##
##
##							save_search = QtGui.QPushButton('')
##							save_search.setMaximumWidth(16)
##							save_search.setMaximumHeight(16)
##							save_search.setIcon(qicons.actions.save_grey.getQIcon())
##							qHbox.addWidget(save_search)
##
##							menu = QtGui.QMenu()
##							from qshot.qt.qthelpers import makeAction
##							makeAction(menu, 'Save Filters...')
##							makeAction(menu, 'Edit Saved Filters...')
##							menu.addSeparator()
##							makeAction(menu, 'My Tasks')
##							makeAction(menu, 'My happy filter')
##							makeAction(menu, 'Some shit I saved')
##
##							save_search.setMenu(menu)
##
##
##							self.spacer(qHbox, 7, 1)
##							qHbox.addWidget(QtGui.QLineEdit())
##
##
####						self.sidebar.setMinimumWidth(250)
####						self.sidebar.setMaximumWidth(250)
##
##						#self._sidebar_layout.addWidget(self.sidebar)
##
##		# main_tabWidget
##		kakakak = qHBoxLayout()
##		if WITH(kakakak):
##			kakakak.setContentsMargins(0, 10, 0, 0) # ltrb
##			self.main_layoutX.addLayout(kakakak)
##			#spacerItem = QtGui.QSpacerItem(1, 20, QtGui.QSizePolicy.Fixed,
##			#                               QtGui.QSizePolicy.Minimum)
##			#kakakak.addItem(spacerItem)
##
##			main_tabWidget = FitteTab(self)
##			if WITH(main_tabWidget):
##				kakakak.addWidget(main_tabWidget)
##				main_tabWidget.setDocumentMode(True)
##
##				# self._splitter_mainx
##				self._splitter_mainx = _StatefulSplitter(self,
##				                    self._WIDGET_NAME+'/splitter_mainx')
##				if WITH(self._splitter_mainx):
##					self.main_layoutX.addWidget(self._splitter_mainx)
##
##					# self._widget_left
##					self._widget_left = qWidget()
##					if WITH(self._widget_left):
##						# self._layout_left
##						self._layout_left = qHBoxLayout()
##						if WITH(self._layout_left):
##							self._layout_left.setSpacing(10)
##							self._widget_left.setLayout(self._layout_left)
##							if LABELS:
##								self._layout_left.addWidget(RotatedLabel('splitter_mainx>widget_left>layout_left'))
##
##							# self._splitter_center
##							self._splitter_center = _StatefulSplitter(self,
##							            self._WIDGET_NAME+'/splitter_center')
##
##							if WITH(self._splitter_center):
##								self._splitter_center.setOrientation(Qt.Vertical)
##								self._layout_left.addWidget(self._splitter_center)
##
##								frame, layout = self.silly_frame(
##								    'ShotPageLayout._splitter_center__top_frame', self._splitter_center)
##								self._splitter_center__top_frame = layout
##
##								frame, layout = self.silly_frame(
##								    'ShotPageLayout._splitter_center__bottom_frame', self._splitter_center)
##								self._splitter_center__bottom_frame = layout
##
##								#self._layout_left.setSpacing(29)
##
##								#self.views = self.add_views(parent.widget)
##								#self._splitter_center.addWidget(self.views)
##								#self._splitter_center = self._splitter_center
##								self.spacer(self._layout_left, 1, 10)
####
####								import qshot.gui.pages.entity_tabs as entity_tabs
####								self.sub_tabs = entity_tabs.EntityTabWidget(
####									parent.widget, self.projectname, self._app_id, self.globalGridConfig)
####								self._splitter_center.addWidget(self.sub_tabs)
##
####							self.sidebar_right = QtGui.QPushButton('self.parent.add_sidebar_right()')
####							#self.layout_center.addWidget(self.sidebar_right)
####							self._layout_left.addWidget(self.sidebar_right)
######
##							self._splitter_mainx.addWidget(self._widget_left)
####
##				main_tabWidget.addTab(self._splitter_mainx, 'Shots')
##				main_tabWidget.addTab(QtGui.QWidget(), 'Shot Details')
##				main_tabWidget.addTab(QtGui.QWidget(), 'Takes')
##				main_tabWidget.addTab(QtGui.QWidget(), 'Versions')
##				main_tabWidget.addTab(QtGui.QWidget(), 'Tasks')
##
##
##
####		right_tab = qTabWidget()# as right_tab:
####		self._splitter_mainx.addWidget(right_tab)
####		right_tab.setTabPosition(QtGui.QTabWidget.East)
####		right_tab.setDocumentMode(True)
####		right_tab.setContentsMargins(10,7,0,0) # ltrb
##
##
##
##	def spacer(self, layout, width, height):
##		spacerItem = QtGui.QSpacerItem(width, height, QtGui.QSizePolicy.Fixed,
##	                                   QtGui.QSizePolicy.Minimum)
##		layout.addItem(spacerItem)
##		return spacerItem
##
##	def silly_frame(self, name, splitter):
##		frame = QtGui.QFrame(self)
##		splitter.addWidget(frame)
##		layout = QtGui.QVBoxLayout(self)
##		if LABELS:
##			layout.addWidget(QtGui.QLabel(name))
##		frame.setLayout(layout)
##		return frame, layout
##
##	def add_views(self, parent):
##		frame = QtGui.QFrame(parent)
##		frame.setStyleSheet('background-color=blue')
##		#parent.addWidget(frame)
##
##		#self.parent._add_view()
##		self.view_mainLayout = self.view_controller.views.setupLayout(frame)
##
##		if LABELS:
##			self.view_mainLayout.insertWidget(0, QtGui.QLabel('controller.views.mainLayout'))
##
####		self.toolBar = self.parent._set_toolbar()
####		if self.toolBar:
####			self.toolBar.setContentsMargins(0,7,0,0) # ltrb
####			self.view_mainLayout.insertWidget(0, self.toolBar)
####		frame.setLayout(self.view_mainLayout)