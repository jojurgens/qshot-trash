# -*- coding: utf-8 -*-
# 3.0
import datetime as dt

import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks
import qshot.entities.task.page.task_sidebar_scratch as sb_scratch
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.sql.model as m
import qshot.ui.sidebar_task_date_ui as sidebar_task_date_ui
import qshot.ui.sidebar_version_date_ui as sidebar_version_date_ui
from qshot.qt.widgets.separator import Separator
from qshot.entities.task.page import kUSERS, kPROJECTS, HIDE_STEPS, NOT_WORK_STATUSES

if qshot.QGRID1:
	from qshot.qgrid.controller import Controller
else:
	from qshot.qgrid2.controller import Controller

import qshot.api as api
PROJECTCACHE = api.cache.ProjectCache()

import qshot.loggers as loggers
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)


def __box_baseClass(): pass

##import qshot.qgrid2.delegates as qgrid_delegates
##class DiddleDaddle(qgrid_delegates.BaseDelegate):

class TaskFilterBox(QtGui.QFrame):
	#signal_filterBoxNEW_changed = QtCore.pyqtSignal(str)
	#signal_filterBoxNEW__isDirty = QtCore.pyqtSignal(bool)
	signal_boxfilters2_changed = QtCore.pyqtSignal(str)
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('taskbox.TaskFilterBox')


	_columns = [{
		        'code': 'id',
		        'name': 'id',
		        'datatype': 'int',
		        'hidden': True
		    },{
		        'code': 'icon',
		        'datatype': 'icon',
		        'width': 20
		    },{
		        'code': 'code',
		        'width': 180,
		        'hidden': True
		    },{
		        'code': 'name',
		        'width': 120
		    },{
		        'code': 'weight',
		        'datatype': 'int',
		        'width': 22,
		        'hidden': True
		    },{
		        'code': 'count',
		        'datatype': 'int',
		        'width': 22
		    }]
	_show_reload_button = True


	def __init__(self, parent, what, lazy=False, height=None, _debug_printing=False,
	             values=None, show_count=False, ):
		super(TaskFilterBox, self).__init__(parent)
		self._debug2('')

		assert isinstance(parent, QtGui.QWidget)
		assert isinstance(what, basestring)
		self.DICT = self.__dict__
		self.what = what
		self._debug_printing = _debug_printing

		assert isinstance(what, basestring)
		self.values = values
		self.dirty = False
		self.what = what
		self.show_count = show_count

		if height:
			self.setMinimumHeight(height)
			self.setMaximumHeight(height)

		if not lazy:
			self.build()

	def build(self):
		self._debug2('')
		self.mainLayout = QtGui.QVBoxLayout(self)
		#self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(5,10,5,10) # ltrb

		self.grid = Controller(self,
		                       name = 'asdfasf',
		                       app_id_REFACTOR_2015 = ['asdas', 'asd'],
		                       columnConfig = self._columns,
		                       showGridLines = False,
		                       prettyBlue = True,
		                       #minimumRowHeight = 18,
		                       #maximumRowHeight = 18,
		                       alternatingRowColors = False)

		self.grid.VIEW.header().hide()
		self.grid.VIEW.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

		if CONFIG.EMIT_DATA:
			self.grid.signal_afterSelectionChanged_DATA.connect(
				lambda *x: self.signal_boxfilters2_changed.emit(self.what))
			self.grid.signal_afterSelectionChanged_DATA.connect(self.set_box_dirty)
		elif CONFIG.EMIT_INDEXES:
			self.grid.signal_afterSelectionChanged_INDEXES.connect(
			    lambda *x: self.signal_boxfilters2_changed.emit(self.what))
			self.grid.signal_afterSelectionChanged_INDEXES.connect(self.set_box_dirty)
		elif CONFIG.EMIT_VIEW:
			self.grid.signal_afterSelectionChanged_VIEW.connect(
			    lambda *x: self.signal_boxfilters2_changed.emit(self.what))
			self.grid.signal_afterSelectionChanged_VIEW.connect(self.set_box_dirty)

		self.mainLayout.addWidget(self.grid.VIEW)
		self.mainLayout.setContentsMargins(5,15,5,5)

		if self._show_reload_button:
			# 2016-12-task_sidebar
			def reload():
				# this is just a hack
				sidebar = self.parent().parent().parent().parent().parent()
				taskSidebarGuiValues = getGuiValues(sidebar, 'boxReload')
				self.load(taskSidebarGuiValues)

			self._reloadButton = qtw.PushButton(self, 'Reload',
			                                    clicked=reload,
			                                    parentLayout=self.mainLayout)

		CONFIG._set_tooltip(self, '1736a - sidebar.TaskFilterBox')
		CONFIG._set_tooltip(self.grid.VIEW, '1736b - sidebar.TaskFilterBox.grid')


	def load(self, taskSidebarGuiValues):
		"""If any rows are currently selected, make sure that theyre still shown
		after applying filters, even if no matches"""
		self._debug('')
		current_selection = self.get_selected()
		self.gui_values = taskSidebarGuiValues.copy()

		if len(current_selection)>2:
			self.get_selected_text()

		self.querybuilder = BuildBoxQuery(self.what,
		                                  parent_sidebar = self.parent(),
		                                  parent_box = self,
		                                  _debug_printing = self._debug_printing)
		self.records = self.querybuilder.FIND(taskSidebarGuiValues)

		records_by_id = dict((x['id'], x) for x in self.records)
		self.previous_selection_by_id = dict((x.sourcedata['id'], x.sourcedata) \
		                                     for x in current_selection)

		for x in self.previous_selection_by_id:
			if x not in records_by_id:
				x = self.previous_selection_by_id[x]
				if self.what=='status2':
					x['code'] = x['code'].split('-')[1]
				x['count'] = 0
				self.records.append(x)

		self._load_data_in_grid()

##		q = self.querybuilder.query_new
##		if CONFIG.debug['show_request_as_tooltip']:
##			self.setToolTip(u'%s\n%s' % (q.time,q.print_(print_=False)))


	def _load_data_in_grid(self):
		self._debug('')
		[x['code'] for x in self.records]
		self.grid.updateView(self.records)
		if self.previous_selection_by_id:
			self.select_rows(self.previous_selection_by_id) # infinite task loop here?


	def get_selected(self): # move to daddy
		self._debug('')
		return self.grid.VIEW.getSelected()


	def hasFilters(self):
		#print 'TaskFilterBox not implemented'
		return len(self.get_selected()) > 0


	def get_selected_text(self): # move to daddy
		"""Return list of ``code`` value for each selected item. If code is 'none', returns ''"""
		self._debug('')
		text = []
		#if not hasattr(
		for row in self.grid.VIEW.getSelected(): # len(self.grid.VIEW.getSelected())
			data = row.sourcedata
			#assert all([x.isalpha() for x in data['id']])# temp sort by code hack
			if data['code'] == 'none':
				text.append('')
			else:
				text.append(data['code'])

		return text


	def clearSelection(self, blockSignals=False):
		self._debug('')
		self.grid.VIEW.clearSelection(blockSignals=blockSignals)
		self.set_box_dirty(None, None, [])


	def select_rows(self, ids, shitfuckbangbanana='debug'):
		self._debug('maintain selection: %s' % ids)

		indexes = []
		view = self.grid.VIEW
		indexes = view.getIndexes()
		select_indexes = []

		key = 'id'
		if all([isinstance(id, basestring) for id in ids]):
			key = 'code'

		for index in indexes:
			item = index.internalPointer()
			id = item.getRowCellValue('id')
			if not isinstance(id, (long, int)):
				id # brekpoint 2016-05-18
			if isinstance(id, basestring) and 'SORTHACK' in id:
				id = id.split('-')[-1]
			if id in ids:
				select_indexes.append(index)

		#if shitfuckbangbanana=='step_shot':
			#print '@sdsd', select_indexes
		#else:
			#return
		view.selectRows(select_indexes, blockSignals=CONFIG.INFINITE_TASK_LOAD_FIX)


	def set_box_dirty(self, x=None, y=None, selection=None):
		self._debug('')
		if selection is not None:
			self.dirty = len(selection)>0
		else:
			self.dirty = len(self.grid.VIEW.selectedIndexes())>0
		self._debug('%s dirty = %s' % (self.__class__.__name__, self.dirty))
		self.signal_box_is_dirty.emit(self.dirty)


	_minimumHeight = 30
	_maximumHeight = 250
	def set_height(self):
		self._debug3('')
		row_height = 22
		box_chrome = 25
		if self.what=='status2':
			box_chrome = 50
		rowCunt = len(self.records)
		grid_height = (rowCunt*row_height)
		#grid_height = self.grid.VIEW.viewport().sizeHint().height()
		self._minimumHeight = 35
		if grid_height < self._minimumHeight:
			grid_height = self._minimumHeight
		if grid_height > self._maximumHeight:
			grid_height = self._maximumHeight

		self.hide()
		extra_height = 20 if self._show_reload_button else 0
		if rowCunt == 2: extra_height += 12
		if rowCunt == 3: extra_height += 5
		if rowCunt == 4: extra_height += 10
		if rowCunt == 5: extra_height += 10
		if rowCunt == 6: extra_height += 10
		if rowCunt == 7: extra_height += 5

		self.setMinimumHeight(grid_height + box_chrome + extra_height)
		self.setMaximumHeight(grid_height + box_chrome + extra_height)
		self.show()
		self.setToolTip('TaskFilterBox (%i*%i)+%i = %i; grid_height=%s' \
			            % (row_height, len(self.records), box_chrome,
			               grid_height+box_chrome, grid_height ))


# ******************************************************************************

def __boxes():pass


class ShowWhatBoxes(QtGui.QFrame):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('taskbox.ShowWhatBoxes')

	def __init__(self, parent, accordions, boxes, FILTERS_CHANGED, SET_BOX_HEIGHT, saved_settings):
		self._debug('')
		super(ShowWhatBoxes, self).__init__(parent)
		self.DICT = self.__dict__
		self.setMaximumWidth(210)
		self.accordions = accordions
		self.boxes = boxes
		self.FILTERS_CHANGED = FILTERS_CHANGED
		self.SET_BOX_HEIGHT = SET_BOX_HEIGHT

		hbox = QtGui.QHBoxLayout()
		#self.label = QtGui.QLabel('Show:')
		#self.label.setMaximumWidth(50)
		#hbox.addWidget(self.label)

		self.buttonGroup = QtGui.QButtonGroup(self)
		for (code, label, width) in [('show_all',   'All', 30),
		                             ('show_asset', 'Assets', 190),
		                             ('show_shot',  'Shots', 60),
		                             ('show_other', 'Other', 50)]:
			rb = QtGui.QRadioButton(label)
			rb.setMinimumWidth(width)
			rb.setMaximumWidth(width)
			setattr(self, code, rb)
			rb.clicked[bool].connect(lambda *x: self.FILTERS_CHANGED(resize_boxes_after_load=True))
			rb.clicked.connect(lambda x: self.set_highlights())
			hbox.addWidget(rb)
			self.buttonGroup.addButton(rb)
		self.set_show_type(saved_settings)

		self.show_my_tasks = QtGui.QCheckBox('Show My Tasks Only')
		self.set_my_tasks_only(saved_settings)
		self.show_my_tasks.clicked[bool].connect(self.on_toggle_show_my_tasks)
		self.show_my_tasks.clicked.connect(self.set_highlights)

##		self.clear_filters_button = QtGui.QPushButton('Clear Filters')
##		self.clear_filters_button.setStyleSheet(_BLUE_BUTTON_CSS)
##		self.clear_filters_button.setEnabled(False)
##		#self.clear_filters_button.clicked.connect(self.clearFilters)
##		#self.clear_filters_button.hide()


		layout = QtGui.QVBoxLayout()
		layout.setSpacing(10)
		self.setLayout(layout)

		#layout.addWidget(self.label)
		layout.addLayout(hbox)
		layout.addWidget(self.show_my_tasks)
		#layout.addWidget(self.clear_filters_button)
		self.set_highlights()


	def set_show_type(self, gui_values, blockSignals=True):
		self._debug('')
		for x in ('all','asset','shot','other'):
			getattr(self, 'show_'+x).blockSignals(blockSignals)

		if gui_values.get('asset_only'):
			self.show_asset.setChecked(True)
		elif gui_values.get('shot_only'):
			self.show_shot.setChecked(True)
		elif gui_values.get('other_only'):
			self.show_shot.setChecked(True)
		else:
			self.show_all.setChecked(True)

		for x in ('all','asset','shot','other'):
			getattr(self, 'show_'+x).blockSignals(False)


	def set_my_tasks_only(self, gui_values, blockSignals=True):
		self._debug('')
		self.show_my_tasks.blockSignals(blockSignals)
		self.show_my_tasks.setChecked(gui_values.get('my_tasks') is not False)
		if gui_values.get('my_tasks') is False:
			self.on_toggle_show_my_tasks(False, blockSignals=True)
		self.show_my_tasks.blockSignals(False)


	def on_toggle_show_my_tasks(self, state, blockSignals=False):
		self._debug('')
		acc = self.accordions[kUSERS]
		self.accordions[kUSERS].setCollapsed(state)
		self.accordions[kUSERS].setDisabled(state)
		self.boxes[kUSERS].setDisabled(state)
		if state:
			self.boxes[kUSERS].setToolTip('This box is disabled while <i>Show My Tasks Only</i> is on')
			self.accordions[kUSERS].setToolTip('This box is disabled while <i>Show My Tasks Only</i> is on')
		else:
			self.boxes[kUSERS].setToolTip('')
			self.accordions[kUSERS].setToolTip('')
		if not blockSignals:
			self.FILTERS_CHANGED('show_my_tasks',
			                     resize_boxes_after_load=True)

	def set_highlights(self, *x):
		self._debug('')
		default_color = QtGui.QColor(200,200,200)
		highlight_color = QtGui.QColor(103,170,255)

		p = self.show_asset.palette()
		p.setColor(QtGui.QPalette.Active, QtGui.QPalette.WindowText,
	               [default_color, highlight_color][self.show_asset.isChecked()])
		self.show_asset.setPalette(p)

		p = self.show_shot.palette()
		p.setColor(QtGui.QPalette.Active, QtGui.QPalette.WindowText,
	               [default_color, highlight_color][self.show_shot.isChecked()])
		self.show_shot.setPalette(p)

		self.show_my_tasks.setStyleSheet(['','color:rgb(103,170,255)'][self.show_my_tasks.isChecked()])
		#self.show_shot.setStyleSheet(['','color:blue'][self.show_shot.isChecked()])



class StatusBox(TaskFilterBox):
	signal_show_work_steps = QtCore.pyqtSignal()
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('taskbox.StatusBox')

##	def __init__(self, *args, **kwargs):
##		self._debug('')
##		super(StatusBox, self).__init__(*args, **kwargs)

	def build(self):
		self._debug('')
		super(StatusBox, self).build()
		self.work_only = QtGui.QCheckBox('Show Work Statuses Only')
		self.work_only.setChecked(True)
		self.work_only.clicked[bool].connect(
			lambda: self.signal_show_work_steps.emit())
		self.mainLayout.addWidget(self.work_only)


	def _load_data_in_grid(self):
		# sort status by weight
		self._debug('')
		self.records = sorted(self.records, key=lambda x: x['weight'])
		for rec in self.records:
			rec['code'] = 'SORTHACK:%02d-%s' % (rec['weight'], rec['code'])

		super(StatusBox, self)._load_data_in_grid()

class UserBox(TaskFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('taskbox.UserBox')

class ProjectBox(TaskFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('taskbox.ProjectBox')

	def load(self, gui_values):
		super(ProjectBox, self).load(gui_values)


class StepBox(TaskFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('taskbox.StepBox')


class DateBox(QtGui.QWidget):
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	signal_boxfilters2_changed = QtCore.pyqtSignal()
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('taskbox.DateBox')

	def __init__(self, parent):
		super(DateBox, self).__init__(parent)
		self.build()

	def build(self):
		self.gui = sidebar_task_date_ui.Ui_Form()
		self.gui.setupUi(self)

		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)

		self.gui.verticalLayout_2.insertWidget(1, Separator(self))
		self.gui.verticalLayout_2.insertWidget(3, Separator(self))

		#SIGNAL = self.signal_boxfilters2_changed
		for k, v in self.gui.__dict__.items():
			if isinstance(v, QtGui.QRadioButton):
				v.toggled.connect(self._emit_signal)
		self.gui.comboBox.currentIndexChanged.connect(self._emit_signal)
		self.gui.calendarWidget.selectionChanged.connect(self._emit_signal)
		self.gui.enable_filters.clicked[bool].connect(self._emit_signal)
		self.gui.selectToday.clicked[bool].connect(self.select_today)

	def _emit_signal(self, *x):
		self.signal_box_is_dirty.emit(self.gui.enable_filters.isChecked())
		self.signal_boxfilters2_changed.emit()


	def get_filters(self, caller='?'):
		if not self.gui.enable_filters.isChecked():
			return {}
		start = self.gui.start.isChecked()
		end   = self.gui.end.isChecked()
		ip    = self.gui.ip.isChecked()

		combo_value = qth.getValue(self.gui.comboBox)
		if combo_value=='':
			qth.setValue(self.gui.comboBox, 'On Selected Date') # hack
			return

		on    = combo_value=='On Selected Date'
		before= combo_value=='Before Selected Date'
		after = combo_value=='After Selected Date'
		custom = ''
		if combo_value not in ('On Selected Date','Before Selected Date','After Selected Date'):
			custom = combo_value

		date   = qth.getValue(self.gui.calendarWidget)
		self.gui.calendarWidget.selectedDate().toPyDate()

		values = {}
		if start or end or ip:
			values['what'] = 'start' if start else ('end' if end else 'ip')
			if on or before or after:
				values['when'] = 'on' if on else ('before' if before else 'after')

			if custom:
				values['custom'] = custom
			else:
				values['date'] = date
		return values


	def hasFilters(self):
		# return self.gui.enable_filters.isChecked()
		return len(self.get_filters()) > 0

	def select_today(self):
		today = dt.date.today()
		self.gui.calendarWidget.setSelectedDate(
			QtCore.QDate(today.year, today.month, today.day))
		self.gui.enable_filters.setChecked(True)

	def clearSelection(self, blockSignals=True):
		self.gui.enable_filters.blockSignals(blockSignals)
		self.gui.enable_filters.setChecked(False)
		self.gui.enable_filters.blockSignals(False)
		self._emit_signal()




class DateBox2(DateBox):
	signal_box_changed_2015 = QtCore.pyqtSignal()

	def build(self):
		self.gui = sidebar_version_date_ui.Ui_Form()
		self.gui.setupUi(self)
		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)

		self.gui.w_from_date.setDate(QtCore.QDate.currentDate())
		self.gui.w_until_date.setDate(QtCore.QDate.currentDate())

		#SIGNAL = self.signal_boxfilters2_changed
		for k, v in self.gui.__dict__.items():
			if isinstance(v, (QtGui.QCheckBox, QtGui.QRadioButton)):
				v.toggled.connect(self._emit_signal)
			if isinstance(v, (QtGui.QDateEdit)):
				v.dateChanged.connect(self._emit_signal)
		self.gui.w_before_after.currentIndexChanged.connect(self._emit_signal)

	def _emit_signal(self, *x):
		self.signal_box_is_dirty.emit(self.gui.enable_filters.isChecked())
		self.signal_box_changed_2015.emit()


	def getCondition(self, caller='?'):
		return sb_scratch.get_filters(self)

# May 2016
##		combo_value = qth.getValue(self.gui.comboBox)
##		if combo_value=='':
##			qth.setValue(self.gui.comboBox, 'On Selected Date') # hack
##			return
##
##		on    = combo_value=='On Selected Date'
##		before= combo_value=='Before Selected Date'
##		after = combo_value=='After Selected Date'
##		custom = ''
##		if combo_value not in ('On Selected Date','Before Selected Date','After Selected Date'):
##			custom = combo_value
##
##		date   = qth.getValue(self.gui.calendarWidget)
##		self.gui.calendarWidget.selectedDate().toPyDate()
##
##		values = {}
##		if start or end or ip:
##			values['what'] = 'start' if start else ('end' if end else 'ip')
##			if on or before or after:
##				values['when'] = 'on' if on else ('before' if before else 'after')
##
##			if custom:
##				values['custom'] = custom
##			else:
##				values['date'] = date
##		return values




# ******************************************************************************

def __query(): pass


class BuildBoxQuery(object):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('taskbox.BuildBoxQuery')

	def __init__(self, what, parent_sidebar, parent_box, _debug_printing=False):#, projectnames):
		self._debug('')
		self.what = what.replace('2','')
		self.parent_sidebar = parent_sidebar
		self.parent_box = parent_box
		self._debug_printing = _debug_printing


	def FIND(self, taskSidebarGuiValues):
		self._debug('');
		#reload(sb_scratch)
		#return sb_scratch.BuildBoxQuery_FIND(self, taskSidebarGuiValues)
		what = self.what
		taskSidebarGuiValues = taskSidebarGuiValues.copy()
		taskSidebarGuiValues.pop(what,'')

		# 2016-12-task_sidebar
		"""TODO 2016-12-06: BuildBoxQuery should just get the filters, not guiValues and then
		calling getSidebarFilters. SideBar is already doing that. Or does it need
		to do it, in order to NOT have filters for the box that is calling. Or no
		the box simply isnt reloading, I think"""
		self.filters = getSidebarFilters(taskSidebarGuiValues,
		                                 'BuildBoxQuery (%s)' % what)

		if what=='status':
			columns = [m.func.count(m.Task.status), m.Task.status]

			qq_group_by = m.Task.status
		elif what==kUSERS:
			columns = [m.func.count(m.Task.usernames), m.Task.usernames]

			qq_group_by = m.Task.usernames

		elif what in (kPROJECTS, 'project'):
			columns = [m.func.count(m.Task.projectname), m.Task.projectname]
			qq_group_by = m.Task.projectname

		elif what.startswith('step'):
			columns = [m.func.count(m.Task.step), m.Task.step]
			qq_group_by = m.Task.step
			if what == 'step_asset':
				self.filters['conditions']['conditions'].append(
				    ['link_type', 'is', 'Asset'])
			else:
				self.filters['conditions']['conditions'].append(
				    ['link_type', 'is', 'Shot'])

		args = dict(conditions = self.filters['conditions'],
		            columns = columns,
		            qq_group_by = [qq_group_by],
		            dates = self.filters.get('dates'),
		            text_search = self.filters['text_search'],
		            query_name = ('q::task.sidebar.BuildBoxQuery (%s)' \
		                          % self.parent_box.__class__.__name__))
		# this included exclude_omitted = False
		# why would we do that?

		query_result = api.find('Task', **args)

		if self._debug_printing:
			query_result.print_query()

		self.records = query_result.execute(map_to_entity=False)
		result = self._cleanup_results(self.records)

		import os, pprint
		if qshot.USERNAME in ('jo','joju'):
			import pprint
			tip = ('qshot.entities.task.page.task_sidebar_box.BuildBoxQuery\n<pre>%s\n\n%s</pre>' \
			       % (query_result._querystring,
			          pprint.pformat(self.filters['conditions'])))
			self.parent_box.setToolTip(tip)
			self.parent_box.grid.VIEW.setToolTip(tip)

		return result


	def _cleanup_results(self, records):
		self._debug('')
		entries = []
		nada = 0
		#if not RAW_TASK_QUERY:
		for rec in records:
			if 'count_1' in rec:
				rec['count'] = int(rec.pop('count_1'))
			for k,v in rec.items():
				if k.startswith('count(Task.'):
					rec['count'] = rec.pop(k)
				elif k.startswith('Task.'):
					rec[k.split('.')[1]] = rec.pop(k)

		if self.what=='users':
			records = sorted(records, key=lambda x: x['usernames'])

		for i, r in enumerate(records):
			if self.what=='status':
				nada, entries = self._entry_status(i, r, nada, entries)
			elif self.what=='users':
				nada, entries = self._entry_user(i, r, nada, entries)
			elif self.what=='project':
				nada, entries = self._entry_project(i, r, nada, entries)
			elif self.what.startswith('step'):
				nada, entries = self._entry_step(i, r, nada, entries)

		if nada:
			self._add_none(entries, nada)

		entries = sorted(entries, key=lambda x: x['weight'])
		return entries


	def _entry_status(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self._debug('')
		if record['status'] in (None, '', '-1'):
			nada += record['count']
		else:
			if record['status'] not in config_tasks.STATUSES:
				print 'giga ERROR: Unknown Task status: %s' % record['status']
				return nada, entries
			status = config_tasks.STATUSES[record['status']]

			entries.append({
		        'id': status.code, # silly, this was probably used by some sort hack. SHou ld just be same as weight
		        'code': status.code,
		        'name': status.name,
		        'icon': status.icon,
		        'weight': status.weight,
		        'count': int(record['count'])
		    })
		return nada, entries


	def _entry_step(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self._debug('')
		if record['step'] in (None, '', '-1'):
			nada += record['count']
		else:
			step_code = record['step']
			entity_type = self.what.split('_')[1].capitalize()
			step = config_tasks.STEPS3[entity_type].get(step_code, {})

			if not step:
				entries.append({
				    'id': 0,
				    'code': step_code, # cheap sort hack
				    'name': step_code,
				    'weight': 0,
				    'count': int(record['count'])
				})
			else:
				entries.append({
					'id': step.id,
					'code': step.code, # cheap sort hack
					'name': step.name,
					'icon': step.icon,
					'weight': step.weight,
					'count': int(record['count'])
				})
		return nada, entries


	def _entry_user(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self._debug('')
		ent = record['usernames']
		if ent in (None, '', '-1'):
			nada += record['count']
		else:
			entries.append({
		        'id': ent,
		        'code': ent,
		        'name': ent,
		        'icon': qicons.qshot.User,
		        'weight': i,
		        'count': int(record['count'])
		    })
		return nada, entries


	def _entry_project(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self._debug('')
		if not record['projectname']:
			return nada, entries
		prj = PROJECTCACHE.get(record['projectname'])
		if prj:
			entries.append({
		        'id': prj['id'],
		        'code': prj['code'],
		        'name': prj['name'],
		        'icon': qicons.getProjectIcon('project_type', prj['project_type']),
		        'weight': i,
		        'count': int(record['count'])
		    })
		return nada, entries


	def _add_none(self, entries, count):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self._debug('')
		entries.append({
	        'id': 'none',
	        'code': 'none',
	        'name': '(none)',
	        'icon': None,
	        'weight': -1,
	        'count': count
	    })



def __misc(): pass


def restrict_to_active_projects():
	projects = [p['code'] for p in PROJECTCACHE.get_active_projects_with_tasks()]


def getGuiValues(self, caller=''):
	self._debug2('')
	assert isinstance(caller, str)
	#import qshot.entities.task.page.sb_scratch as scratch
	#return sb_scratch.SideBar__get_gui_values(self, caller='')

	if caller not in ('hasFilters', '_fillBoxesAfterBuild', 'taskSideBar.filtersChanged',
                      'BuildBoxQuery_get_filters', 'load/EntityPage.getPageFilters'):
		print Exception('SideBar__get_gui_values - unknown caller')

	users      = self.boxes[kUSERS].get_selected_text()
	status     = self.boxes['status2'].get_selected_text()
	status = [st.split('-')[-1] for st in status]
	step_asset = [x.sourcedata['code']
                  for x in self.boxes['step_asset'].get_selected()]
	step_shot = [x.sourcedata['code']
                  for x in self.boxes['step_shot'].get_selected()]
	projects   = [x.sourcedata['code']
                  for x in self.boxes['project2'].get_selected()]
	my_tasks_only = self.show_what.show_my_tasks.isChecked()

	default_projects = projects == []
	if not projects:
		# If no projects are selected and Show My Tasks only is set, just pass
		# whichever project are showing in the ProjectBox list, since they've been
		# filtered by value already.
		# If showing all tasks, filter by active projects
		if my_tasks_only:
			projects = [x['code'] for x in self.boxes['project2'].grid.sourceData()]
		else:
			projects = restrict_to_active_projects()
	dates = self.boxes['date'].get_filters('get_gui_values')

	result = {kPROJECTS: projects,
              'default_projects': default_projects,
              kUSERS: users,
              'status': status,
              'text_search': '',
              'step_shot': step_shot,
              'step_asset': step_asset,
              'dates': dates,
              'my_tasks': my_tasks_only,
              'work_only': self.boxes['status2'].work_only.isChecked(),
              'asset_only': self.show_what.show_asset.isChecked(),
              'other_only': self.show_what.show_other.isChecked(),
              'shot_only': self.show_what.show_shot.isChecked(),
              }
	if hasattr(self, 'SEARCH_FIELD_UGLY_HACK'):
		# initial call to this method happens BEFORE search field is added
		result['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()
	return result

def getSidebarFilters(taskSidebarGuiValues, caller):
	# 2016-12-task_sidebar
	"""TODO 2016-12-06: BuildBoxQuery should just get the filters, not guiValues and then
	calling getSidebarFilters. SideBar is already doing that. Or does it need
	to do it, in order to NOT have filters for the box that is calling. Or no
	the box simply isnt reloading, I think"""
	if not taskSidebarGuiValues:
		raise qshot.ArgumentError('taskSidebarGuiValues')
##		gui_values = SideBar__get_gui_values(self.parent_sidebar, caller='BuildBoxQuery_get_filters')
##	else:
##		gui_values = taskSidebarGuiValues#SideBar__get_gui_values(self)
	gui_values = taskSidebarGuiValues
	f = taskSidebarGuiValues.copy()

	f[kPROJECTS]     = gui_values.get(kPROJECTS)
	f['status']      = gui_values.get('status')
	f['shot_steps']  = gui_values.get('step_shot')
	f['asset_steps'] = gui_values.get('step_asset')
	f['work_only']   = gui_values.get('work_only')
	f['dates']       = gui_values.get('dates')
	f['text_search'] = gui_values.get('text_search')
	f['users']       = gui_values.get(kUSERS)
	f['my_tasks']    = gui_values.get('my_tasks')

	has_filters = False
	conditions = {'operator': 'and', 'conditions': []}

	if qshot.LOCATION=='animando':
		conditions['conditions'].append(['projectname', 'is', 'elias'])
	elif f[kPROJECTS]:
		conditions['conditions'].append(['projectname', 'is', f[kPROJECTS]])
		has_filters = True

	if f['status']:
		conditions['conditions'].append(['status', 'is', f['status']])
		has_filters = True
	elif f['work_only']: # and not status dirty?
		conditions['conditions'].append(
		    ['status', 'is_not', NOT_WORK_STATUSES])
		has_filters = True

	#------------------------------
	if f['shot_steps'] and not gui_values['asset_only']:
		conditions['conditions'].append({
		   'conditions': [['step', 'is', f['shot_steps']],
		                  ['link_type', 'is', 'Shot']],
		   'operator': 'and'})
		has_filters = True

	if f['asset_steps'] and not gui_values['shot_only']:# and len(f['asset_steps']) != len(self.steps['Asset']):#len(self.boxes['shot_steps'].listWidget.children()):
		conditions['conditions'].append({
		   'conditions': [['step', 'is', f['asset_steps']],
		                  ['link_type', 'is', 'Asset']],
		   'operator': 'and'})
		has_filters = True
	#------------------------------

	# Restrict what entity types to show.
	# Note: when radioBoxes are set to All, that currently means all Asset and
	# Shot tasks, NOT Sequence. If we were to have projects with REAL sequence tasks,
	# that won't work. Fix Fix Fix #49848
	if gui_values['asset_only']:
		conditions['conditions'].append(['link_type', 'is', 'Asset'])
	elif gui_values['shot_only']:
		conditions['conditions'].append(['link_type', 'is', 'Shot'])
	elif gui_values.get('other_only'):
		conditions['conditions'].append(['link_type', 'is_not', ['Asset', 'Shot', 'Sequence']])
	else:
		# 2016-04-19 DO NOT limit by asset/shot - we want arbitrarty tasks as well
		conditions['conditions'].append(['link_type', 'is_not', ['Sequence']])

	if f['my_tasks']:
		conditions['conditions'].append(['usernames', 'is', [qshot.LoggedInUser.name]])
		f[kUSERS] = [qshot.LoggedInUser.name]
		has_filters = True
	elif f['users']:
		conditions['conditions'].append(['usernames', 'is', f['users']])
		has_filters = True

	# solan hack
	conditions['conditions'].append(['step', 'is_not', HIDE_STEPS])

	if conditions:
		f['conditions'] = conditions

	#f['text_search'] = f['text_search']
	#DEBUG('get_filters done')
	return f