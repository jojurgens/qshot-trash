# -*- coding: utf-8 -*-
# 3.0
import datetime as dt

import qshot
qshot.NO_SPLASHSCREEN = True
from qshot.qt import QtGui, QtCore, Qt, blockAppSignals
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.config_tasks as config_tasks

import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.sql.model as m
import qshot.ui.sidebar_task_date_ui as sidebar_task_date_ui
import qshot.ui.sidebar_version_date_ui as sidebar_version_date_ui
from qshot.qt.widgets.separator import Separator
import qshot.qgrid2.delegates_base as delegates_base
from qshot.entities.task.page import HIDE_STEPS, NOT_WORK_STATUSES
from qshot.entities.task.page import BOXNAMES

if qshot.QGRID1:
	from qshot.qgrid.controller import Controller
else:
	from qshot.qgrid2.controller import Controller

import qshot.api as api
PROJECTCACHE = api.cache.ProjectCache()

import qshot.loggers as loggers
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

SHOW_DEBUG_WIDGETS = True


# Loading functions moved to separate module for the time being
import qshot.entities.task.page.task_sidebar_load as sb_load


def __box_baseClass(): pass


class TaskSidebarDelegate(delegates_base.BaseDelegate):

	def paint(self, painter, option, index):
		'''Derived from ``camelot.view.controls.delegates.imagedelegate``'''
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		super(TaskSidebarDelegate, self).paint(painter, option, index)

		#self.paintBackground(painter, option, index, colConfigX)

		rect = option.rect
		x = rect.x() + rect.width() - 27

		painter.drawText(x, rect.y()+2, 25, 20,
				         Qt.AlignRight|Qt.AlignTop, str(rowDataX['count']))


class TaskFilterBox(QtGui.QFrame):
	#signal_filterBoxNEW_changed = QtCore.pyqtSignal(str)
	#signal_filterBoxNEW__isDirty = QtCore.pyqtSignal(bool)
	signal_boxfilters2_changed = QtCore.Signal(str)
	signal_box_is_dirty = QtCore.Signal(bool)
	signal_reloadBox = QtCore.Signal(str)

	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.taskbox.TaskFilterBox')

	_SHOW_DEBUG_WIDGETS = True
	_colorOverrides2019 = {'rowLight': (50,50,50),
		                   'rowDark':  (45,45,45),}

	_columns = [{
		'code': 'id',
		'name': 'id',
		'datatype': 'int',
		'hidden': True
		},{
		    'code': 'icon',
		    'datatype': 'icon',
		    'width': 20,
		    'colorOverrides2019': _colorOverrides2019,
		    },{
		        'code': 'code',
		        'hidden': True
		        },{
		            'code': 'name',
		            'width': 120,
		            'colorOverrides2019': _colorOverrides2019,
		            'cellDelegateClass': TaskSidebarDelegate,
		            },{
		                'code': 'weight',
		                'datatype': 'int',
		                'hidden': True
		            }]


	def __init__(self, parent, what, lazy=False, height=None,
		         values=None, show_count=False, appSb2019=None,
		         _debug_printing=False):
		super(TaskFilterBox, self).__init__(parent)
		self._debug2('')

		assert isinstance(parent, QtGui.QWidget)
		assert isinstance(lazy, bool)
		assert isinstance(what, basestring)
		assert appSb2019 is not None
		self.appSb2019 = appSb2019

		assert parent.objectName()
		self.setObjectName(parent.objectName()+'/gridFilterBox:'+what)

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
		self._debug('TaskFilterBox.build - %s' % self.what)
		self.mainLayout = QtGui.QVBoxLayout(self)
		#self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(5,10,5,10) # ltrb

		self.grid = Controller(self,
				               name = 'asdfasf',
				               app_id_REFACTOR_2015 = ['asdas', 'asd'],
				               columnConfig = self._columns,
				               showGridLines = False,
				               prettyBlue = True,
				               alternatingRowColors = True)
		self.boxGridController = self.grid # use silly name while refactoring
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

		if self._SHOW_DEBUG_WIDGETS:
			self._buildDebugWidget()


	def _buildDebugWidget(self):
		x = self._debugButtons = {}

		lay = QtGui.QHBoxLayout()
		lay.setContentsMargins(1,1,1,1) # ltrb
		self.mainLayout.addLayout(lay)

		x['debugPrinting'] = QtGui.QCheckBox('Debug')
		x['debugPrinting'].clicked[bool].connect(
			lambda state: setattr(self,'_debug_printing',state))
		lay.addWidget(x['debugPrinting'])

		for name, icon, callback in (
			['Reload Grid', qicons.actions.refresh.QIcon,  lambda x: self.signal_reloadBox.emit(self.what)],
			['Save Settings', qicons.actions.save_grey.QIcon, lambda x: self.saveBoxSettings2019('debugButton')],
			['Restore Settings', qicons.actions.undo_grey_16.QIcon, lambda x: self.restoreBoxSettings2019('debugButton')]):
			x[name] = qtw.PushButton(self, '', tip = name, icon = icon,
						             clicked=callback,
						             parentLayout=lay)

	#@blockAppSignals
	def loadTaskBox(self, taskSidebarGuiValues, blockSignals=False,
	                restoringSettings=False):
		"""
		If any rows are currently selected, make sure that they're still shown
		after applying filters, even if no matches"""
		self._debug('TaskFilterBox.loadTaskBox - %s' % self.what)
		assert blockSignals is False

		current_selection = self.getBoxSelected()
		self.gui_values = taskSidebarGuiValues.copy()

		##if len(current_selection)>2:
		##	self.getBoxSelected_text()

		self.querybuilder = BuildBoxQuery(self.what,
				                          parent_sidebar = self.parent(),
				                          parent_box = self,
				                          _debug_printing = self._debug_printing)
		self.records = self.querybuilder.FIND(taskSidebarGuiValues)

		if restoringSettings:
			self.previous_selection_by_id = \
			    dict((x,x) for x in taskSidebarGuiValues.get(self.what))
		else:
			records_by_id = dict((x['id'], x) for x in self.records)
			self.previous_selection_by_id = dict((x.sourcedata['id'], x.sourcedata) \
				                                 for x in current_selection)

			for x in self.previous_selection_by_id:
				if x not in records_by_id:
					x = self.previous_selection_by_id[x]
					if self.what==BOXNAMES.status:
						x['code'] = x['code'].split('-')[1]
					x['count'] = 0
					self.records.append(x)

		self._loadGrid(blockSignals, processEvents=not restoringSettings)

		##q = self.querybuilder.query_new
		##if CONFIG.debug['show_request_as_tooltip']:
		##	self.setToolTip(u'%s\n%s' % (q.time,q.print_(print_=False)))


	#@blockAppSignals
	def _loadGrid(self, blockSignals, processEvents):
		self._debug('TaskFilterBox._loadGrid - %s' % self.what)
		assert blockSignals is False
		##[x['code'] for x in self.records]
		if blockSignals:
			self.grid.vm.blockSignals(True)

		self.grid.updateView(self.records)
		if self.previous_selection_by_id:
			ids = self.previous_selection_by_id.keys()
			self.boxGridController.viewManager.selectRowsById(ids)
			if processEvents:
				QtGui.QApplication.processEvents()

		if blockSignals:
			self.grid.vm.blockSignals(False)
##			self.select_rows(self.previous_selection_by_id) # infinite task loop here?


	def getBoxSelected(self): # move to daddy
		#self._debug3('')
		return self.grid.VIEW.getSelected()


	def hasFilters(self):
		#self._debug3('')
		return len(self.getBoxSelected()) > 0


	def getBoxSelected_text(self): # move to daddy
		"""Return list of ``code`` value for each selected item. If code is 'none', returns ''"""
		#self._debug3('')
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
		self._debug2('')
		self.grid.VIEW.clearSelection(blockSignals=blockSignals)
		self.set_box_dirty(None, None, [])


##	def select_rows(self, ids, shitfuckbangbanana='debug'):
##		self._debug('maintain selection: %s' % ids)
##
####		indexes = []
####		view = self.grid.VIEW
####		indexes = view.getIndexes()
####		select_indexes = []
##
####		key = 'id'
####		if all([isinstance(id, basestring) for id in ids]):
####			key = 'code'
####
####		for index in self.grid.VIEW.getIndexes():
####			item = index.internalPointer()
####			id = item.getRowCellValue('id')
####			if not isinstance(id, (long, int)):
####				id # brekpoint 2016-05-18
####			if isinstance(id, basestring) and 'SORTHACK' in id:
####				id = id.split('-')[-1]
####			if id in ids:
####				select_indexes.append(index)
####
####		#if shitfuckbangbanana==BOXNAMES.steps_shot:
####			#print '@sdsd', select_indexes
####		#else:
####			#return
##		self.grid.VIEW.selectRows(select_indexes,
##		                          blockSignals=CONFIG.INFINITE_TASK_LOAD_FIX)
##		if self.what=='project':
##			self
##			QtGui.QApplication.processEvents()
##			self # breakpoint 2017-02-08


	def set_box_dirty(self, x=None, y=None, selection=None):
		if selection is not None:
			self.dirty = len(selection)>0
		else:
			self.dirty = len(self.grid.VIEW.selectedIndexes())>0
		#self._debug3('%s dirty = %s' % (self.__class__.__name__, self.dirty))
		self.signal_box_is_dirty.emit(self.dirty)


	_minimumHeight = 50
	_maximumHeight = 250
	def _setHeightFromContent(self):
		#self._debug3('')
		row_height = 22
		box_chrome = 25
		if self.what==BOXNAMES.status:
			box_chrome = 50
		rowCunt = len(self.records)
		grid_height = (rowCunt*row_height)
		#grid_height = self.grid.VIEW.viewport().sizeHint().height()

		if grid_height < self._minimumHeight:
			grid_height = self._minimumHeight
		if grid_height > self._maximumHeight:
			grid_height = self._maximumHeight

		self.hide()
		extra_height = 20 if self._SHOW_DEBUG_WIDGETS else 0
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

	def __settings(self): pass

	def qsettings(self, values=False):
		return QtCore.QSettings(*qshot.__id__)

	def boxSettings(self): # rename
		try:
			return self.qsettings().value('filterBox:'+self.objectName(), {})
		except TypeError:
			# Probably QVariant or PyQt/PySide error
			return {}

	def getGuiValues2019(self):
		selected = [x.sourcedata for x in self.grid.VIEW.getSelected()]
		guiValues = {'selected': self.getBoxSelected_text(),
				     'items': self.grid.DATA.sourceData}
		return guiValues


# ******************************************************************************

def __boxes():pass


class ShowWhatBoxes(QtGui.QFrame):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.taskbox.ShowWhatBoxes')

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
			rb.clicked.connect(lambda x: self.setHighlights())
			hbox.addWidget(rb)
			self.buttonGroup.addButton(rb)
		self.setShowType(saved_settings)

		self.show_my_tasks = QtGui.QCheckBox('Show My Tasks Only')
		self.setUserTasksOnly(saved_settings)
		self.show_my_tasks.clicked[bool].connect(self.showMyTasksToggled)
		self.show_my_tasks.clicked.connect(self.setHighlights)

		layout = QtGui.QVBoxLayout()
		layout.setSpacing(10)
		self.setLayout(layout)

		layout.addLayout(hbox)
		layout.addWidget(self.show_my_tasks)
		self.setHighlights()


	@blockAppSignals
	def setShowType(self, gui_values, blockSignals=False):
		self._debug('')
		##for x in ('all','asset','shot','other'):
		##	getattr(self, 'show_'+x).blockSignals(blockSignals)
		#if blockSignals:
		#	QtGui.QApplication.instance().blockSignals(True)

		if gui_values.get(BOXNAMES.asset_only):
			self.show_asset.setChecked(True)
		elif gui_values.get(BOXNAMES.shot_only):
			self.show_shot.setChecked(True)
		elif gui_values.get(BOXNAMES.other_only):
			self.show_shot.setChecked(True)
		else:
			self.show_all.setChecked(True)

		##for x in ('all','asset','shot','other'):
		##	getattr(self, 'show_'+x).blockSignals(False)
		#if blockSignals:
		#	QtGui.QApplication.instance().blockSignals(False)


	#@blockAppSignals
	def setUserTasksOnly(self, gui_values, blockSignals=False):
		self._debug('')
		self.show_my_tasks.blockSignals(blockSignals)
		self.show_my_tasks.setChecked(gui_values.get(BOXNAMES.user_tasks_only) is not False)
		if gui_values.get(BOXNAMES.user_tasks_only) is False:
			self.showMyTasksToggled(False, blockSignals=blockSignals)
		self.show_my_tasks.blockSignals(False)


	def showMyTasksToggled(self, state, blockSignals=False):
		self._debug('')
		acc = self.accordions[BOXNAMES.users]
		self.accordions[BOXNAMES.users].setCollapsed(state)
		self.accordions[BOXNAMES.users].setDisabled(state)
		self.boxes[BOXNAMES.users].setDisabled(state)
		if state:
			self.boxes[BOXNAMES.users].setToolTip('This box is disabled while <i>Show My Tasks Only</i> is on')
			self.accordions[BOXNAMES.users].setToolTip('This box is disabled while <i>Show My Tasks Only</i> is on')
		else:
			self.boxes[BOXNAMES.users].setToolTip('')
			self.accordions[BOXNAMES.users].setToolTip('')
		if not blockSignals:
			self.FILTERS_CHANGED('show_my_tasks',
						         resize_boxes_after_load=True)


	def setHighlights(self, *x):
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
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.taskbox.StatusBox')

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


	def _loadGrid(self, blockSignals, processEvents):
		# sort status by weight
		self._debug('StatusBox._loadGrid')
		self.records = sorted(self.records, key=lambda x: x['weight'])
		for rec in self.records:
			rec['code'] = 'SORTHACK:%02d-%s' % (rec['weight'], rec['code'])

		super(StatusBox, self)._loadGrid(blockSignals, processEvents)


	def getGuiValues2019(self):
		guiValues = super(StatusBox, self).getGuiValues2019()
		guiValues[BOXNAMES.work_only] = self.work_only.isChecked()
		return guiValues

class UserBox(TaskFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.taskbox.UserBox')

class ProjectBox(TaskFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.taskbox.ProjectBox')

	def loadBox(self, taskSidebarGuiValues, blockSignals):
		self._debug('')
		super(ProjectBox, self).loadBox(taskSidebarGuiValues, blockSignals)


class StepBox(TaskFilterBox):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.taskbox.StepBox')


class DateBox(QtGui.QWidget):
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	signal_boxfilters2_changed = QtCore.pyqtSignal()
	signal_reloadBox = QtCore.Signal(str) # not in use

	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.taskbox.DateBox')

	def __init__(self, parent, what, appSb2019):
		super(DateBox, self).__init__(parent)
		self.appSb2019 = appSb2019
		self.what = what
		self.build()

	def build(self):
		self._debug('')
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

	def getGuiValues2019(self):
		return {}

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
		if not blockSignals:
			self._emit_signal()

	def saveBoxSettings2019(self, caller=''):
		pass




class DateBox2(DateBox):
	signal_box_changed_2015 = QtCore.pyqtSignal()

	def build(self):
		self._debug('')
		self.gui = sidebar_version_date_ui.Ui_Form()
		self.gui.setupUi(self)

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
		return sb_load.dateBox_get_filters(self)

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
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.taskbox.BuildBoxQuery')

	def __init__(self, what, parent_sidebar, parent_box, _debug_printing=True):#, projectnames):
		self.what = what.replace('2','')
		#self._debug3('BuildBoxQuery %s __init__' % self.what)
		self.parent_sidebar = parent_sidebar
		self.parent_box = parent_box
		self._debug_printing = _debug_printing


	def FIND(self, taskSidebarGuiValues):
		self._debug('BuildBoxQuery %s FIND' % self.what)
		reload(sb_load)
		return sb_load.BuildBoxQuery__FIND(self, taskSidebarGuiValues)


	def _cleanup_results(self, records):
		#self._debug3('')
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

		if self.what==BOXNAMES.users:
			records = sorted(records, key=lambda x: x['usernames'])

		for i, r in enumerate(records):
			if self.what==BOXNAMES.status:
				nada, entries = self._entry_status(i, r, nada, entries)
			elif self.what==BOXNAMES.users:
				nada, entries = self._entry_user(i, r, nada, entries)
			elif self.what==BOXNAMES.projects:
				nada, entries = self._entry_project(i, r, nada, entries)
			elif self.what.startswith('step'):
				nada, entries = self._entry_step(i, r, nada, entries)

		if nada:
			self._add_none(entries, nada)

		entries = sorted(entries, key=lambda x: x['weight'])
		return entries


	def _entry_status(self, i, record, nada, entries):
		"""Return grid data entry, with weight (for sorting) and icon"""
		#self._debug3('')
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
		#self._debug3('')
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
		#self._debug3('')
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
		#self._debug3('')
		if not record['projectname']:
			return nada, entries
		prj = PROJECTCACHE.get(record['projectname'])
		if prj:
			entries.append({
				'id': prj['code'],
				'code': prj['code'],
				'name': prj['name'],
				'icon': qicons.getProjectIcon('project_type', prj['project_type']),
				'weight': i,
				'count': int(record['count'])
			})
		return nada, entries


	def _add_none(self, entries, count):
		"""Return grid data entry, with weight (for sorting) and icon"""
		#self._debug3('')
		entries.append({
			'id': 'none',
			'code': 'none',
			'name': '(none)',
			'icon': None,
			'weight': -1,
			'count': count
		})


if __name__=='__main__':
	import qshot.entities.task.page.task_sidebar as sb
	sb._demo()
