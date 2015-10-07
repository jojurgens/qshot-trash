import time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot.loggers import get_logname, register_logger
import qshot.config as CONFIG
import qshot.reader2 as read
import qshot.qgrid.controller
from qshot.gui.splashscreen import SPLASH
import entity_grid_inject
import entity_grid_load
import qshot.api.requests as requests

_LOGNAME = get_logname(__file__)
LOAD_LOGGING = False


class Grid(entity_grid_inject.GridInject,
           entity_grid_load.GridLoader):
	__logname = 'qgui.entity_pages.Grid'
	__debug = register_logger(_LOGNAME+'.Grid').debug
	__info = register_logger(_LOGNAME+'.Grid').info
	__critical = register_logger(_LOGNAME+'.Grid').critical
	__signal = register_logger(_LOGNAME+'.Grid.signals').warn
	__error = register_logger(_LOGNAME+'.Grid').error

	def __init__(self,
		         DADDY = None,
	             page_type = '',
	             projectname = '',
	             name = '',
	             auto_load = False,
	             app_id = None,
	             parent_widget = None,
	             classes = None,
	             gridConfig = None
	             ):
		#del(fiskefett) #debug
		self.DADDY = DADDY
		self.gridConfig = gridConfig
		if auto_load:
			print 'auto load argument is deprecated' # breakpoint 2015-09-02
		#self.auto_load = auto_load
		self.page_type = page_type
		self.projectname = projectname
		self._name = name
		self._parent_widget = parent_widget
		self._classes = classes
		self._app_id = app_id
		self.ENTITY_LIST2 = []
		self.RECEIVED = []
		self._current_filters = qshot.NO_VALUE
		self._selected_rows = None


	def add_view(self):
		self.__debug('')
		columnconfig_module = qshot._get_page_module(self.page_type,
				                                     self.projectname, 'columns')
		if CONFIG.IS_DEV:
			columnconfig = columnconfig_module.ColumnConfig(
			                                    projectname=self.projectname,
			                                    gridConfig = self.gridConfig,
			                                    junior=self.gridConfig.get('junior', False))
		else:
			try:
				columnconfig = columnconfig_module.ColumnConfig(
					                                  projectname=self.projectname,
					                                  gridConfig = self.gridConfig,
					                                  junior=self.gridConfig.get('junior', False))
			except Exception:
				print '3831 columnconfig_module.ColumnConfig argument error'
				columnconfig = columnconfig_module.ColumnConfig(
					                                  projectname=self.projectname,
					                                  junior=self.gridConfig.get('junior', False))

		self.CONTROLLER = qshot.qgrid.controller.Controller(
			name = '%s/%s' % (self._name, self.projectname),
			app_id = self._app_id,
			parent = self._parent_widget,
			classes = self._classes,
			columnConfig = columnconfig.columns,
		    **self.gridConfig
		)
		self._views = self.CONTROLLER.viewManager

		self.CONTROLLER.signal_modelDataEdited.connect(
		                                        lambda *x: self._on_data_edited(*x))
		def modelSorted(*x):
			# not sure what this does, something that happens after grouping
			try:
				self.DADDY.widget.model_sorted.emit(*x) # does nothing
			except:
				pass
		self.CONTROLLER.signal_modelSorted.connect(modelSorted)

		if CONFIG.TASK_TOTAL:
			self.CONTROLLER.signal_reload_no_limit_for_fucks_sake.connect(
			    lambda *x: self.reload(limit=0))

	def __load(): pass






	def __save(): pass

	def _on_data_edited(self, column, rowdata, value, bugfixwhore=None,
	                    MULTI_SAVE=False, highlight=False):
		import qshot.sql.save
		if CONFIG.PRINT_SETTING_DATA:
			print '$edit: _on_data_edited 1'

		# validate_save entity_type  key
		#               Asset        code
		#               Take         status
		if self.page_type=='Asset' and column.code=='code':
			message = ('Are you absolutely sure that you want to rename this asset?\n'
			           'If any work has been done on it, or tasks have already been\n'
			           'this may cause a lot of problems.\n\n'
			           'If you\'re currently setting up a new project, or are simply \n'
			           'adding some thingamaboob that you\'ve just modeled, you\'ll\n'
			           'probably be fine. Otherwise, talk to Jo first.')
			reply = QtGui.QMessageBox.question(self.view(),
		            'Careful, young Skywalker', message,
		            QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
		            QtGui.QMessageBox.Yes)
			if reply==QtGui.QMessageBox.No:
				self.reload()
				return
		if CONFIG.PRINT_SETTING_DATA:
			print '$edit: _on_data_edited 2'

		if bugfixwhore is not None:
			bugfixwhore
		if bugfixwhore and bugfixwhore in self.RECEIVED:
			# are we still using bugfixwhore?
			self.__signal('already received, abort')
			self.RECEIVED.append(bugfixwhore)
			# breakpoint!
			return
		self.RECEIVED.append(bugfixwhore)
		if CONFIG.PRINT_SETTING_DATA: # 2.37 KeyError
			print '$edit: _on_data_edited 3'

		self.__signal('received model.DATA_CHANGED')
		try:
			self.DADDY.widget.setCursor(Qt.BusyCursor)
		except:
			try:
				self.DADDY.DADDY.widget.setCursor(Qt.BusyCursor)
			except:
				pass

		if isinstance(column, basestring):
			column # breakpoint
		if CONFIG.PRINT_SETTING_DATA:# 2.37 KeyError
			print '$edit: _on_data_edited 4'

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

		if CONFIG.PRINT_SETTING_DATA:
			print '$edit: _on_data_edited 5'

		if not MULTI_SAVE:
			rowdata = [rowdata]
		self.__debug('call requests.set_value)')
		changed_records = requests.set_value(rowdata[0]['entity_type'],
	                                         [d['id'] for d in rowdata],
	                                         column['code'],
	                                         value)

		if CONFIG.PRINT_SETTING_DATA:
			print '$edit: _on_data_edited 6'

		# injsct changed data
		self._after_data_changed(column['code'], value, changed_records,
	                             highlight=highlight)

		try:
			self.DADDY.widget.setCursor(Qt.ArrowCursor)
		except:
			self.DADDY.DADDY.setCursor(Qt.ArrowCursor)

		if CONFIG.PRINT_SETTING_DATA:# 2.37 KeyError
			print '$edit: _on_data_edited 8'


	# moved all inject methods from here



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
	def view(self):
		#print 'DEPRECATED: Grid.view()'
		return self.CONTROLLER.VIEW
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