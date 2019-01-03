# -*- coding: utf-8 -*-
# 2.6
"""
SELECT projectname FROM task WHERE `status` IN ('ip','rev','apr','cmpt') AND link_type='Shot' GROUP BY projectname
SELECT COUNT(id), projectname FROM task WHERE `status` IN ('ip','rev','apr','cmpt') AND link_type='Shot' GROUP BY projectname
"""

import os, sys, time
import datetime as dt
import itertools
import pprint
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
import qshot
import qshot.config as CONFIG
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot.icons2 as qicons
from qshot.qt.widgets.separator import Separator
from qshot import odict
import qshot.config_tasks as config_tasks
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.gui.taskfilters as taskfilters
import qshot.ui.sidebar_task_date_ui as sidebar_task_date_ui
import qshot.ui.sidebar_version_date_ui as sidebar_version_date_ui


import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)
DEBUG = loggers.register_logger(_LOGNAME).debug

import os
MYTASKS_ONLY = True
kPROJECTS = 'project'
kUSERS = 'users'

# FilterBoxOLD
class TaskFilterBox(QtGui.QFrame):
	signal_boxfilters2_changed = QtCore.pyqtSignal(str)
	signal_box_is_dirty = QtCore.pyqtSignal(bool)

	__debug = loggers.register_logger(_LOGNAME+'.TaskFilterBox').debug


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


	def __init__(self, parent, what, lazy=False, height=None, _debug_printing=False,
	             values=None, show_count=False, ):
		super(TaskFilterBox, self).__init__(parent)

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

		def saveBoxSettings(self):
			print AttributeError(self.__class__.name__+" object has no attribute 'saveBoxSettings'")


##	def build(self):
##		#super(FilterBox, self).build()
##		#self.grid = FAEN_I_HELVETE(self.values)
##		self.listWidget = ListWidget(self, self.what, self.values, show_count=self.show_count)
##		self.listWidget.signal_selection_changed.connect(
##		    lambda: self.signal_boxfilters_changed.emit())
##
##		self.mainLayout.addWidget(self.listWidget)
##		self.mainLayout.setContentsMargins(5,15,5,5)



	def build(self):
		self.mainLayout = QtGui.QVBoxLayout(self)
		#self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(5,10,5,10) # ltrb

		from qshot.qgrid.controller import Controller
		self.grid = Controller(self,
		                       name = 'asdfasf',
		                       app_id = ['asdas', 'asd'],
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

		CONFIG._set_tooltip(self, '1736a - sidebar.TaskFilterBox')
		CONFIG._set_tooltip(self.grid.VIEW, '1736b - sidebar.TaskFilterBox.grid')


	def load(self, gui_values):
		"""If any rows are currently selected, make sure that theyre still shown
		after applying filters, even if no matches"""
		self.__debug('')
		current_selection = self.get_selected()
		if len(current_selection)>2:
			self.get_selected_text()

		self.querybuilder = BuildBoxQuery(self.what,
		                                  parent_sidebar = self.parent(),
		                                  parent_box = self,
		                                  _debug_printing = self._debug_printing)
		self.records = self.querybuilder.FIND(gui_values)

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
		self.__debug('')
		[x['code'] for x in self.records]
		self.grid.updateView(self.records)
		if self.previous_selection_by_id:
			self.select_rows(self.previous_selection_by_id) # infinite task loop here?


	def get_selected(self): # move to daddy
		self.__debug('')
		return self.grid.VIEW.getSelected()


	def get_selected_text(self): # move to daddy
		"""Return list of ``code`` value for each selected item. If code is 'none', returns ''"""
		self.__debug('')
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


	def clear_selection(self, blockSignals=False):
		self.__debug('')
		self.grid.VIEW.clearSelection(blockSignals=blockSignals)
		self.set_box_dirty(None, None, [])


	def select_rows(self, ids, shitfuckbangbanana='debug'):
		self.__debug('maintain selection: %s' % ids)

		indexes = []
		view = self.grid.VIEW
		indexes = view.getIndexes()
##		if all([isinstance(id, (int,long)) for id in ids]):
##			codes = [x.internalPointer().get('id')['value'] for x in indexes]
##		else:
##			codes = [x.internalPointer().get('id')['value'] for x in indexes]
		select_indexes = []

		key = 'id'
		if all([isinstance(id, basestring) for id in ids]):
			key = 'code'

		for index in indexes:
			item = index.internalPointer()
			id = item.get(key)['value']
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
		self.__debug('')
		if selection is not None:
			self.dirty = len(selection)>0
		else:
			self.dirty = len(self.grid.VIEW.selectedIndexes())>0
		self.__debug('%s dirty = %s' % (self.__class__.__name__, self.dirty))
		self.signal_box_is_dirty.emit(self.dirty)


	def set_height(self):
		self.__debug('')
		row_height = 21
		box_chrome = 25
		if self.what=='status2':
			box_chrome = 50
		grid_height = (len(self.records)*row_height)
		if grid_height < 20:
			grid_height = 20
		if grid_height > 220:
			grid_height = 220

		self.hide()
		self.setMinimumHeight(grid_height+box_chrome)
		self.setMaximumHeight(grid_height+box_chrome)
		self.show()
		self.setToolTip('TaskFilterBox (%i*%i)+%i = %i' \
		                % (row_height, len(self.records), box_chrome, grid_height+box_chrome))


# ******************************************************************************

def __boxes():pass


class ShowWhatBoxes(QtGui.QFrame):
	__debug = loggers.register_logger(_LOGNAME+'.ShowWhatBoxes').debug

	def __init__(self, parent, accordions, boxes, FILTERS_CHANGED, SET_BOX_HEIGHT, saved_settings):
		self.__debug('')
		super(ShowWhatBoxes, self).__init__(parent)
		self.DICT = self.__dict__
		self.setMaximumWidth(210)
		self.accordions = accordions
		self.boxes = boxes
		self.FILTERS_CHANGED = FILTERS_CHANGED
		self.SET_BOX_HEIGHT = SET_BOX_HEIGHT

		#self.label = QtGui.QLabel('Show:')
		#self.label.setMaximumWidth(50)

		hbox = QtGui.QHBoxLayout()
		hbox.setSpacing(10)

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
##		#self.clear_filters_button.clicked.connect(self.clear_filters)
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
		self.__debug('')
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
		self.__debug('')
		self.show_my_tasks.blockSignals(blockSignals)
		self.show_my_tasks.setChecked(gui_values.get('my_tasks') is not False)
		if gui_values.get('my_tasks') is False:
			self.on_toggle_show_my_tasks(False, blockSignals=True)
		self.show_my_tasks.blockSignals(False)


	def on_toggle_show_my_tasks(self, state, blockSignals=False):
		self.__debug('')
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

	def set_highlights(self):
		self.__debug('')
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



class StatusBox2(TaskFilterBox):
	signal_show_work_steps = QtCore.pyqtSignal()
	__debug = loggers.register_logger(_LOGNAME+'.StatusBox2').debug

##	def __init__(self, *args, **kwargs):
##		self.__debug('')
##		super(StatusBox2, self).__init__(*args, **kwargs)

	def build(self):
		self.__debug('')
		super(StatusBox2, self).build()
		self.work_only = QtGui.QCheckBox('Show Work Statuses Only')
		self.work_only.setChecked(True)
		self.work_only.clicked[bool].connect(
			lambda: self.signal_show_work_steps.emit())
		self.mainLayout.addWidget(self.work_only)


	def _load_data_in_grid(self):
		# sort status by weight
		self.__debug('')
		self.records = sorted(self.records, key=lambda x: x['weight'])
		for rec in self.records:
			rec['code'] = 'SORTHACK:%02d-%s' % (rec['weight'], rec['code'])

		super(StatusBox2, self)._load_data_in_grid()

class UserBox(TaskFilterBox):
	pass

class ProjectBox(TaskFilterBox):
	pass

class ProjectBox(TaskFilterBox):
	def __init__(self, parent, what):
		super(ProjectBox, self).__init__(parent, what)


class StepBox2(TaskFilterBox):
	pass


class DateBox(QtGui.QWidget):
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	signal_boxfilters2_changed = QtCore.pyqtSignal()

	def __init__(self, parent):
		super(DateBox, self).__init__(parent)
		self.build()

	def build(self):
		self.gui = sidebar_task_date_ui.Ui_Form()
		self.gui.setupUi(self)

		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)

		self.gui.verticalLayout_2.insertWidget(1, Separator())
		self.gui.verticalLayout_2.insertWidget(3, Separator())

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
		self.signal_box_changed_2015.emit()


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

	def has_filters(self):
		return self.gui.enable_filters.isChecked()

	def select_today(self):
		today = dt.date.today()
		self.gui.calendarWidget.setSelectedDate(
			QtCore.QDate(today.year, today.month, today.day))
		self.gui.enable_filters.setChecked(True)

	def clear_selection(self, blockSignals=True):
		self.gui.enable_filters.blockSignals(blockSignals)
		self.gui.enable_filters.setChecked(False)
		self.gui.enable_filters.blockSignals(False)
		if not blockSignals:
			self._emit_signal()


class DateBox2(DateBox):
	signal_box_changed_2015 = QtCore.pyqtSignal()

	def build(self):
		self.config_page = self.parent().config_page
		self.gui = sidebar_version_date_ui.Ui_Form()
		self.gui.setupUi(self)

		if self.config_page['page_type']=='Shot':
			combo = self.addStepCombo()

		self.gui.w_from_date.setDate(QtCore.QDate.currentDate())
		self.gui.w_until_date.setDate(QtCore.QDate.currentDate())

		#SIGNAL = self.signal_boxfilters2_changed
		for k, v in self.gui.__dict__.items():
			if isinstance(v, (QtGui.QCheckBox, QtGui.QRadioButton)):
				v.toggled.connect(self._emit_signal)
			if isinstance(v, (QtGui.QDateEdit)):
				v.dateChanged.connect(self._emit_signal)
		self.gui.w_before_after.currentIndexChanged.connect(self._emit_signal)
		self.gui.enable_filters.clicked.connect(self.setActive)

	def addStepCombo(self):
		steps = config_tasks.get_steps3('Shot', self.config_page['projectname'],
		                                playable=True)
		combo = qshot.gui.widgets.statusCombo.IconCheckBoxCombo(self, steps)
		combo.finishedEditing.connect(self._emit_signal)
		combo.setFixedWidth(120)
		combo.view().setMinimumWidth(140)
		self.gui.stepCombo = combo
		# Ugly shit code, I know
		self.gui.stepComboLayout = QtGui.QHBoxLayout()

		stepLabel = QtGui.QLabel('Step')
##		stepLabel.setMinimumSize(QtCore.QSize(89, 0))
##		stepLabel.setMaximumSize(QtCore.QSize(89, 16777215))
		stepLabel.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.gui.stepComboLayout.addWidget(stepLabel)

		self.gui.stepComboLayout.addWidget(combo)
		self.gui.verticalLayout_2.addLayout(self.gui.stepComboLayout)

##		combo.view().setMinimumHeight(len(statuses)*16)
##		combo.setEnabled(len(statuses)>0)

##		previously_selected_steps = self.get_saved_settings()
##		if previously_selected_steps:
##			combo.setValues3(previously_selected_steps, blockSignals=True)
##		return combo

	def _emit_signal(self, *x):
		self.signal_box_is_dirty.emit(self.gui.enable_filters.isChecked())
		self.signal_box_changed_2015.emit()

	def get_filters(self, project_id=None, caller='?'):
		import task_sidebar_scratch
		reload(task_sidebar_scratch)
		return task_sidebar_scratch.get_filters(self, project_id)

	def save_settings(self):
		gui = self.gui
		data = {
		    'guiValues': {
		        'enabled':      qth.getValue(gui.enable_filters),
		        'from_date':    qth.getValue(gui.w_from_date),
		        'until_date':   qth.getValue(gui.w_until_date),
		        'started':      qth.getValue(gui.w_started),
		        'finished':     qth.getValue(gui.w_finished),
		        'until':        qth.getValue(gui.w_until),
		        'before_after': qth.getValue(gui.w_before_after),
		        'started_or_finished': qth.getValue(gui.w_started_or_finished)},
		    'conditions': self.get_filters()
		}
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self.objectName(), data)
		return qsettings, data

	def applySettings(self, settings=None):
		if not settings:
			qsettings = QtCore.QSettings(*qshot.__id__)
			settings = qsettings.value('widgets///'+self.objectName(), {})

		for k, v in settings.get('guiValues', {}).items():
			if k == 'enabled':
				self.gui.enable_filters.setChecked(v)
				self.setActive(v)
			else:
				widget = getattr(self.gui, 'w_'+k)
				qth.setValue2(widget, v)

	def setActive(self, state):
		self.gui.widget.setEnabled(state)
		self.gui.w_before_after.setEnabled(state and not self.gui.w_until.isChecked())
		self.gui.w_until.setEnabled(state)
		self.gui.w_until_date.setEnabled(state and self.gui.w_until.isChecked())
		qth.setValue2(self.gui.enable_filters, state)

	def setInactive(self, state):
		self.setActive(not state)

	def clear_selection(self, blockSignals=True):
		self.blockSignals(blockSignals)
		self.setInactive(True)
		if blockSignals:
			self.blockSignals(False)


# ******************************************************************************

def __query(): pass


import qshot.api.project as api_project

HIDE_STEPS = ['breakdown', 'shoot', 'xsheet', 'editorial']
NOT_WORK_STATUSES = ['omt', 'hld', 'fin', 'cmpt', '', '-1', 'none', 'wtg']
RAW_TASK_QUERY = True

class BuildBoxQuery(object):
	_PROJECTS = None
	_STEPS = {}
	__debug = loggers.register_logger(_LOGNAME+'.SideBar').debug

	def __init__(self, what, parent_sidebar, parent_box, _debug_printing=False):#, projectnames):
		self.__debug('')
		self._PROJECTS = dict((p['code'], p) \
		                      for p in api_project.ProjectCache().get_active_projects())

		self.what = what.replace('2','')
		self.parent_sidebar = parent_sidebar
		self.parent_box = parent_box
		self._debug_printing = _debug_printing


	def FIND(self, gui_values):
		self.__debug('')
		_WHAT = self.what
		gui_values = gui_values.copy()
		gui_values.pop(self.what,'')

		self.filters = get_filters('BuildBoxQuery (%s)'%self.what,
		                           self.parent_box, **gui_values)

		if self.what=='status':
			columns = [m.func.count(m.Task.status), m.Task.status]
			group_by = m.Task.status
		elif self.what==kUSERS:
			columns = [m.func.count(m.Task.usernames), m.Task.usernames]
			group_by = m.Task.usernames
		elif self.what in (kPROJECTS, 'project'):
			columns = [m.func.count(m.Task.projectname), m.Task.projectname]
			group_by = m.Task.projectname
		elif self.what.startswith('step'):
			columns = [m.func.count(m.Task.step), m.Task.step]
			group_by = m.Task.step
			if self.what == 'step_asset':
				self.filters['conditions']['conditions'].append(
				    ['link_type', 'is', 'Asset'])
			else:
				self.filters['conditions']['conditions'].append(
				    ['link_type', 'is', 'Shot'])

		import qshot.api.task as api_task

		args = dict(conditions = self.filters['conditions'],
		            columns = columns,
		            group_by = group_by,
		            dates = self.filters.get('dates'),
		            text_search = self.filters['text_search'],
		            exclude_omitted = False)

		# Goddamn wrong query
		"""
		SELECT count(`Task`.projectname) AS count_1, `Task`.projectname
		FROM `Task`
		WHERE `Task`.retired = 0
			AND `Task`.status NOT IN ('omt', 'hld', 'fin', 'cmpt', '', '-1', `Task`.status != ''
!				AND `Task`.status IS NOT NULL)
			AND `Task`.link_type IN ('Asset', 'Shot')
			AND `Task`.step NOT IN ('breakdown', 'editorial', 'shoot', 'xsheet')
			GROUP BY `Task`.projectname
			ORDER BY `Task`.code
		"""
		query_result = api_task.find(api_version=1, **args)

		if self._debug_printing:# or self.what == 'users':
			query_result.print_(separator=None)

		if RAW_TASK_QUERY:
			self.records = query_result.EXECUTE_QUERY_LATENIGHT_HACK()
		else:
			if isinstance(query_result, dict) and query_result.get('api_version'):
				self.records = query_result['data']
			else:
				self.records = query_result.extract()

		result = self._cleanup_results(self.records)

		import os, pprint
		if os.getenv('USERNAME') in ('jo','joju'):
			import pprint
			import qshot.sql.helpers as sqh
			tip = ('<pre>%s\n\n%s</pre>' \
			       % (sqh.format_query(query_result.query),
			          pprint.pformat(self.filters['conditions'])))
			self.parent_box.setToolTip(tip)
			self.parent_box.grid.VIEW.setToolTip(tip)

		return result


	def _cleanup_results(self, records):
		self.__debug('')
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
		# #self.__debug('')
		if record['status'] in (None, '', '-1'):
			nada += record['count']
		else:
			if record['status'] not in config_tasks.STATUSES:
				print 'MEGA ERROR: Unknown Task status: %s' % record['status']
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
		# #self.__debug('')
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
		# #self.__debug('')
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
		# #self.__debug('')
		PROJECTS = []
		import qshot.gui.datatypes.project as pp
		prj = self._PROJECTS.get(record['projectname'])
		if prj:
			entries.append({
		        'id': prj['id'],
		        'code': prj['code'],
		        'name': prj['name'],
		        'icon': pp.get_icon('project_type', prj['project_type']),
		        'weight': i,
		        'count': int(record['count'])
		    })
		return nada, entries


	def _add_none(self, entries, count):
		"""Return grid data entry, with weight (for sorting) and icon"""
		# #self.__debug('')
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
	projects = [p['code'] for p in api_project.ProjectCache().get_active_projects_with_tasks()]
	return projects

def get_gui_values(self):
	DEBUG('')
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
	dates      = self.boxes['date'].get_filters('get_gui_values')

	result = {kPROJECTS: projects,
	          'default_projects': default_projects,
	          kUSERS:       users,
	          'status':     status,
	          'text_search': '',
	          'step_shot':  step_shot,
	          'step_asset': step_asset,
	          'dates':      dates,
	          'my_tasks':   my_tasks_only,
	          'work_only':  self.boxes['status2'].work_only.isChecked(),
	          'asset_only': self.show_what.show_asset.isChecked(),
	          'other_only': self.show_what.show_other.isChecked(),
	          'shot_only':  self.show_what.show_shot.isChecked(),
	          }
	if hasattr(self, 'SEARCH_FIELD_UGLY_HACK'):
		# initial call to this method happens BEFORE search field is added
		result['text_search'] = self.SEARCH_FIELD_UGLY_HACK.text()
	return result


def get_filters(self, caller, **gui_values):
	DEBUG('')
	import qshot.entities.task.page.task_sidebar as task_sidebar

	if not gui_values:
		gui_values = get_gui_values(self)
	f = gui_values.copy()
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
	DEBUG('get_filters done')
	return f