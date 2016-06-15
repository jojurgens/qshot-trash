import time
import qshot
import qshot.api as api
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.config as CONFIG
import qshot.reader2 as read
import qshot.gui.pages.entity_grid_load  as entity_grid_load1
import qshot.gui.pages.entity_grid_load2 as entity_grid_load2
import qshot.gui.pages.entity_grid_inject as entity_grid_inject
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
if qshot.QGRID1:
	import qshot.qgrid.controller as qgrid_controller
else:
	import qshot.qgrid2.controller as qgrid_controller

class Grid(entity_grid_inject.GridInject):
	__debug = loggers.register_logger(_LOGNAME+'.Grid').debug
	__info = loggers.register_logger(_LOGNAME+'.Grid').info
	__critical = loggers.register_logger(_LOGNAME+'.Grid').critical
	__signal = loggers.register_logger(_LOGNAME+'.Grid.signals').warn
	__error = loggers.register_logger(_LOGNAME+'.Grid').error
	_loadlog = loggers.LOADLOG
	_loadlog2 = loggers.LOADLOG2

	def __init__(self,
	             DADDY = None,
	             page_type = '',
	             project = None,
	             projectname = '',
	             name = '',
	             MEGA = None,
	             app_id_REFACTOR_2015 = None,
	             parent_widget = None,
	             modules = None,
	             gridConfig = None
	             ):
		self._DADDY = DADDY # never accessed?
		self.APP = MEGA
		self._pageGui = DADDY
		if hasattr(DADDY, 'DADDY'):
			self._parentPage = DADDY.DADDY
		else:
			self._parentPage = 'UUUUUNKNOOOOOOOOOOWN'
		self.gridConfig = gridConfig
		self.page_type = page_type
		self.projectname = project
		self.projectname = projectname
		self._name = name
		self._parent_widget = parent_widget
		self.modules = modules or {}
		self._app_id_REFACTOR_2015 = app_id_REFACTOR_2015
		self.ENTITY_LIST2 = []
		self.RECEIVED = []
		self._selected_rows = None

		if page_type in qshot.LOADER2: # ['Sequence', 'Version']
			self.LOADER = entity_grid_load2.GridLoader(self, self.APP, project)
		else:
			self.LOADER = entity_grid_load1.GridLoader(self, self.APP, project)
		self.LOADER.parent = self
		self.LOADER.pageType = self.page_type
		self.LOADER.projectname = self.projectname
		self.LOADER._current_filters = qshot.NO_VALUE
		self.LOADER.DADDY = DADDY

	@property
	def sourceData(self):
		id_grid = id(self.ENTITY_LIST2)
		id_page = id(self.DADDY.ENTITY_LIST2)
		id_cont = id(self.CONTROLLER.DATA.sourceData)
		if not id_grid == id_page and id_page is id_cont:
			print 'sourcedata mismatch'
		return self.ENTITY_LIST2

	def _afterLoad(self, *args, **kwargs):
		#print 'DONT CALL GRID._afterLoad'
		self.LOADER._afterLoad(*args, **kwargs) # temp rerouting

	def add_view(self):
		self.__debug('')
		if 'columns' in self.modules and callable(self.modules['columns']):
			columnClass = self.modules['columns']
		else:
			module = qshot._get_page_module(self.page_type, self.projectname,
				                            'columns', modules=self.modules)
			columnClass = module.ColumnConfig
		# this shit, man - classes is passing the module, not the class. Need to refactor
		colConfig = columnClass(projectname=self.projectname,
		                        gridConfig = self.gridConfig,
		                        junior=self.gridConfig.get('junior', False))

		self.CONTROLLER = qgrid_controller.Controller(
		                        name = '%s/%s' % (self._name, self.projectname),
		                        app_id_REFACTOR_2015 = self._app_id_REFACTOR_2015,
		                        parent = self._parent_widget,
		                        classes = self.modules,
		                        columnConfig = colConfig.columns,
		                        **self.gridConfig)
		self._views = self.CONTROLLER.viewManager

		self.CONTROLLER.signal_modelDataEdited.connect(
		    lambda *x: self._on_data_edited(*x))

##		def modelSorted(*x):
##			# not sure what this does, something that happens after grouping
##			if hasattr(self._DADDY.widget, 'model_sorted'):
##				print DeprecationWarning("self._DADDY.widget.model_sorted.emit(*x) # does nothing")
##		self.CONTROLLER.signal_modelSorted.connect(modelSorted)

##		if CONFIG.TASK_TOTAL:
##			self.CONTROLLER.signal_reload_no_limit_for_fucks_sake.connect(
##			    lambda *x: self.reload())

	def __save(): pass

	def _on_data_edited(self, column, rowdata, value, bugfixwhore=None,
	                    MULTI_SAVE=False, highlight=False):

		if bugfixwhore and bugfixwhore in self.RECEIVED:
			# are we still using bugfixwhore?
			self.__info('_on_data_edited bugfixwhore - already received, abort')
			self.RECEIVED.append(bugfixwhore)
			# breakpoint!
			return
		self.RECEIVED.append(bugfixwhore)

		if not self.APP.validate(self.page_type, column, value, rowdata):
			# Just reload whole grid, so updated value is removed.
			# Of course this should be done in a  better way
			self.reload()
			return

		if isinstance(rowdata, dict):
			# Appearently, this is called with list when saving multiple rows,
			# and just single row otherwise. Clean up later
			rowdata = [rowdata]

		self.APP.window.setCursor(Qt.BusyCursor)

		# TAKE HACK
		if isinstance(rowdata, list):
			print '#bug 38939: rowdata type 1: list' # breakpoint 2015-03-30
			# wtf, is this SOMETIMES passed as list and sometimes as dict or whaaaat
			if rowdata[0]['entity_type'] == 'Take'\
			   and (column=='status'\
			        or isinstance(column, dict) and column.get('code')=='status'):
				#228b status
				import qshot.programs.dragon.commands as take_commands
				changed = []
				for row in rowdata:
					changed_status = take_commands.set_take_status(row, value, widget=self.view2())
					if not changed_status:
						return

		# sloppy coding - sometimes we get a list and sometimes just one entity
		if isinstance(rowdata, api.Entity):
			rowdata = [rowdata]

		changed_records = self.APP.set_value(rowdata[0]['entity_type'],
	                                         [d['id'] for d in rowdata],
	                                         column['code'],
	                                         value)

		self._after_data_changed(column['code'], value, changed_records,
			                     highlight=highlight)

		self.APP.window.setCursor(Qt.ArrowCursor)


	def _after_data_changed(self, colname, value, changed_records, highlight=False):
		'''Called by _on_data_edited, set_task_value,
		set_task_comment_status, set_task_artist - after an edit has been
		saved to the database'''
		if changed_records:
			self.__debug('update data after database commit: %s.%s = %s' % (changed_records[0], colname, value))
		else:
			self.__debug('No changes saved: %s = %s' % (colname, value))

		#import qshot.gui.pages.entity_page_scratch as entity_page_scratch

		for record in changed_records:
			self.inject_update_records(colname, changed_records, highlight=highlight)
		self._emit_layoutChanged()


	def __qgrid(): pass

	def _emit_layoutChanged(self):
		self.__debug('')
		self.model().layoutChanged.emit()


	def views(self): return self.CONTROLLER.views
	def view(self): return self.CONTROLLER.VIEW
	def data(self): return self.CONTROLLER.DATA
	def model(self): return self.CONTROLLER.MODEL
	def columns(self): return self.CONTROLLER.COLUMNS

	def view2(self):
		return self.CONTROLLER.views.currentView

	def select_rows_by_id(self, ids, emit_selection_changed=False):
		self.CONTROLLER.viewManager.selectRowsById(ids, emit_selection_changed)


	def __misc(): pass

	def show_info_popup(self, lines, timeout=2000, closable=False):
		self.__debug('')
		from qshot.qt.gpl.message import PopupMessageWidget
		import qshot.ui.icons_gui.gui_qrc

		parent = self.DADDY
		if isinstance(lines, basestring):
			lines = [lines]

		if not hasattr(self, 'popup') or self.popup is None:
			self.popup = PopupMessageWidget(self.view2())

		if closable:
			timeout = None
			message = lines[0] + (' <img src=":/icons/transparent.png"> '
			                      '<a href="Undo">Undo</a> <img src=":/icons/transparent.png"> '
			                      '<a href="X"><img src=":/icons/close.png"></a>')
			if len(lines)>1:
				message += '<br>' + '<br>'.join(lines)
		else:
			message = '<br>'.join(lines)
		self.popup.showMessage(message, timeout=timeout)

		left_pos = (self.view2().width()/2) - (self.popup.width()/2)
		self.popup.updatePosition(QtCore.QPoint(left_pos, 1))
		return self.popup

	def _debug_info(self):
		errlog = {'ERRLOG:current_filters': self._current_filters,
		          'ERRLOG:entitylist': [x.get('ID') for x in self.ENTITY_LIST2],
		          'ERRLOG:selected': [x.treeItemx.get('id')['value']\
		                              for x in self.view2().getSelected()\
		                              if not x.treeItemx.isGroupingRow],
		          'ERRLOG:daddy': self.DADDY._debug_info(detailed=False),
		          'ERRLOG:view': self.view2()}
		return errlog