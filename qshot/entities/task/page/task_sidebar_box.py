# -*- coding: utf-8 -*-
# 3.0
import datetime as dt
import warnings

import qshot
from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.config as CONFIG
import qshot.config.tasks as config_tasks

import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.sql.model as m
from qshot.qt.widgets.separator import Separator
from qshot.qgrid2.delegates import delegates_base
from qshot.entities.task.page import HIDE_STEPS, NOT_WORK_STATUSES
from qshot.entities.task.page import BOXNAMES
from qshot.qgrid2.controller import Controller
import qshot.entities.task.page.task_sidebar_debug as tsb_debug
import task_sidebar_thread_load	as thrd

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)

# Loading functions moved to separate module for the time being
import qshot.entities.task.page.task_sidebar_load as sb_load

class TaskSidebarDelegate(delegates_base.BaseDelegate):

	def paint(self, painter, option, index):
		itemX, colConfigX, rowDataX, cellDataX = self.getCellDataX(index)
		super(TaskSidebarDelegate, self).paint(painter, option, index)

		rect = option.rect
		painter.drawText(rect.x() + rect.width() - 27,
		                 rect.y()+2, 25, 20,
				         Qt.AlignRight|Qt.AlignTop, str(rowDataX['count']))


class TaskFilterBox(QtGui.QFrame):
	signal_boxfilters2_changed = QtCore.Signal(str)
	signal_box_is_dirty = QtCore.Signal(bool)
	signal_reloadBox = QtCore.Signal(str) # Reload individual box. Debug only

	_log = _loggers.register_logger('qshot.SIDEBAR.taskbox.TaskFilterBox')

	_colorOverrides2019 = {'rowLight': (50,50,50),
		                   'rowDark':  (45,45,45),}

	_columns = [{'code': 'id',
	             'name': 'id',
	             'datatype': 'int',
	             'hidden': True
	            },{'code': 'icon',
	               'datatype': 'icon',
	               'width': 20,
	               'colorOverrides2019': _colorOverrides2019,
	            },{'code': 'code',
	               'hidden': True
	            },{'code': 'name',
	               'width': 120,
	               'colorOverrides2019': _colorOverrides2019,
	               'cellDelegateClass': TaskSidebarDelegate,
	            },{'code': 'weight',
	               'datatype': 'int',
	               'hidden': True
	            }]

	def __init__(self, parent, what, lazy=False, height=None,
		         values=None, show_count=False, APPX=None,
		         _debug_printing=False):
		super(TaskFilterBox, self).__init__(parent)
		self._log.nag('')

		#assert isinstance(parent, QtGui.QWidget)
		assert isinstance(lazy, bool)
		assert isinstance(what, basestring)
		assert APPX is not None
		self.appx = qshot.core.connect_to_app2(self, APPX, 'TaskFilterBox')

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
			self.buildBox()

	def buildBox(self):
		self._log.debug('TaskFilterBox.build - %s' % self.what)
		self.mainLayout = QtGui.QVBoxLayout(self)
		#self.mainLayout.setSpacing(0)
		self.mainLayout.setContentsMargins(5,10,5,10) # ltrb

		self.grid = Controller(parent = self,
		                       APPX = self.appx,
				               objectName2018 = self.objectName()+'/grid-75b',
				               columnConfig = self._columns,
				               showGridLines = False,
				               alternatingRowColors = True)
		self.boxGridController = self.grid # use silly name while refactoring
		self.grid.VIEW.header().hide()
		self.grid.VIEW.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

		self.grid.signal_afterGridSelectionChanged.connect(
	        lambda *x: self.signal_boxfilters2_changed.emit(self.what))
		self.grid.signal_afterGridSelectionChanged.connect(self.set_box_dirty)

		self.mainLayout.addWidget(self.grid.VIEW)
		self.mainLayout.setContentsMargins(5,15,5,5)
		CONFIG._set_tooltip(self, '1736a - sidebar.TaskFilterBox')
		CONFIG._set_tooltip(self.grid.VIEW, '1736b - sidebar.TaskFilterBox.grid')

		if tsb_debug.SHOW_BOX_DEBUG_WIDGETS:
			import task_sidebar_debug
			task_sidebar_debug.boxDebugWidget(self)

	def __LOAD(): pass

	def loadTaskBox(self, taskSidebarGuiValues, blockSignals=False,
	                restoringSettings=False, resizeBox=False, caller=''):
		"""
		Usually called by SideBar._loadFilterBoxes.

		Creates a BoxLoader instance, which then fetches data in a QThread and
		cleans it. When done, BoxLoader emits `gotData`. This is picked up by
		Box.loadCallback, which populates the box with the fetched data.

		Can also be called by SideBar.reloadBox, but that's for debug
		use only at this point
		"""
		# FIXME: If any rows are currently selected, make sure that they're still shown
		#        after applying filters, even if no matches
		self._log.debug('[%s] TaskFilterBox.loadTaskBox' % self.what)
		assert blockSignals is False

		self.loader = thrd.BoxLoader(self, self.what, taskSidebarGuiValues,
		                             restoringSettings, self._debug_printing)

		if tsb_debug.THREADED_LOAD and not restoringSettings:
			self.grid.VIEW.setDisabled(True)
			self.loader.gotData.connect(
			    lambda result: self.loadCallback(result, restoringSettings, taskSidebarGuiValues,
			                                     resizeBox=resizeBox))
			self.loader.start()
		else:
			data = self.loader.execute()
			self.loadCallback(data, restoringSettings, taskSidebarGuiValues,
			                  resizeBox=resizeBox)

	def loadCallback(self, data, restoringSettings, taskSidebarGuiValues,
	                 resizeBox=False):
		"""
		Called when ``task_sidebar_thread_load.QueryThread`` emits ``gotResult``.
		The data is usually formatted similar to this: ::

		   [{'count': 1182, 'code': 'rdy', 'name': 'Ready', 'weight': 3, 'entity_type': 'Status',   'id': 'rdy', 'icon': Icon('---icon_rdy.png')},
		    {'count': 518, 'code': 'ip', 'name': 'In Progress', 'weight': 8, 'entity_type': 'Status',  'id': 'ip', 'icon': Icon('---sg_ip.png')},
		    ...

		Stores currents selection, then calls ``_loadGrid()``
		"""
		self.taskBoxData = data
		boxValues = taskSidebarGuiValues.get(self.what)
		valuesAreDict = all([isinstance(x, dict) for x in boxValues])
		if restoringSettings:
			if valuesAreDict:
				self.previous_selection_by_id = \
					dict((x['id'],x) for x in boxValues)
			else:
				self.previous_selection_by_id = \
				    dict((x,x) for x in boxValues)
		else:
			records_by_id = dict((x['id'], x) for x in data)
			self.previous_selection_by_id = dict((x.sourcedata['id'], x.sourcedata) \
				                                 for x in self.getBoxSelected())

			for x in self.previous_selection_by_id:
				if x not in records_by_id:
					x = self.previous_selection_by_id[x]
					if self.what==c.t_status:
						x['code'] = x['code'].split('-')[1]
					x['count'] = 0
					data.append(x)

		self._loadGrid(restoreSelection=not restoringSettings)
		if resizeBox:
			# Don't call setHeightFromContent by default - sidebar contents will jump all
			# over the place. Only do this on initial load, when loading bookmarks
			# or clearing sidebar - and on SideBar leaveEvent. Perhaps we should
			# call it when leaving each box?
			self.setHeightFromContent()

	def _loadGrid(self, restoreSelection=True):
		self._log.debug('[%s] TaskFilterBox._loadGrid' % self.what)
		self.grid.vm.blockSignals(True)
		self.grid.VIEW.setDisabled(False)

		self.grid.load(self.taskBoxData)

		# Do NOT restore grid selection on initial load, as that will be done by
		# QGrid by default. We only want to restore selection after reloading a box
		# where user has already selected something.
		if restoreSelection and self.previous_selection_by_id:
			ids = self.previous_selection_by_id.keys()
			self.boxGridController.viewManager.selectRowsById(ids, False)

		self.grid.vm.blockSignals(False)

	def hasFilters(self):
		#self._log.nag2('')
		return len(self.getBoxSelected()) > 0

	if tsb_debug.BOX_HASHES:
		def getBoxSelectedHASH(self): # move to daddy
			#self._log.nag2('')
			things = []
			for row in self.grid.VIEW.getSelected():
				data = row.sourcedata
				things.append({c.HASH_TYPE: data[c.HASH_TYPE],
				               'id': data['id'],
				               'hello': '02j29',
				               'code': data['code']})
			return things

	def getBoxSelected(self): # move to daddy
		#self._log.nag2('')
		return self.grid.VIEW.getSelected()

	def getBoxSelected_text(self): # move to daddy
		"""Return list of ``code`` value for each selected item. If code is 'none', returns ''"""
		#self._log.nag2('')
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
		self._log.nag('')
		if blockSignals:
			qshot.RAISE_HELL('caller should do the blocking')
			self.grid.VIEW.blockSignals(True)
		self.grid.VIEW.clearSelection()
		self.set_box_dirty(None, None, [])
		self.grid.VIEW.blockSignals(False)

##	def select_rows(self, ids, wut='debug'):
##		self._log.debug('maintain selection: %s' % ids)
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
####			id = item.getRow-CellValue('id')
####			if not isinstance(id, (long, int)):
####				id # brekpoint 2016-05-18
####			if isinstance(id, basestring) and 'SORTHACK' in id:
####				id = id.split('-')[-1]
####			if id in ids:
####				select_indexes.append(index)
####
####		#if wut==c.t_steps_shot:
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
		#self._log.nag2('%s dirty = %s' % (self.__class__.__name__, self.dirty))
		self.signal_box_is_dirty.emit(self.dirty)

	_minimumHeight = 50
	_maximumHeight = 250
	def setHeightFromContent(self):
		#self._log.nag2('')
		row_height = 22
		box_chrome = 25
		if self.what==c.t_status:
			box_chrome = 50
		if not hasattr(self, 'taskBoxData'):
			# new bug 2018-01-07
			warnings.warn("TaskFilterBox has no attribute 'taskBoxData'")
			return
		rowCount = len(self.taskBoxData)
		grid_height = (rowCount*row_height)
		#grid_height = self.grid.VIEW.viewport().sizeHint().height()

		if grid_height < self._minimumHeight:
			grid_height = self._minimumHeight
		if grid_height > self._maximumHeight:
			grid_height = self._maximumHeight

		self.hide()
		extra_height = 20 if tsb_debug.SHOW_BOX_DEBUG_WIDGETS else 0
		if rowCount == 2: extra_height += 12
		if rowCount == 3: extra_height += 10
		if rowCount == 4: extra_height += 10
		if rowCount == 5: extra_height += 10
		if rowCount == 6: extra_height += 10
		if rowCount == 7: extra_height += 5

		self.setMinimumHeight(grid_height + box_chrome + extra_height)
		self.setMaximumHeight(grid_height + box_chrome + extra_height)
		self.show()
		self.setToolTip('TaskFilterBox (%i*%i)+%i = %i; grid_height=%s' \
				        % (row_height, len(self.taskBoxData), box_chrome,
				           grid_height+box_chrome, grid_height ))

	def getGuiValues2019(self):
		selected = [x.sourcedata for x in self.grid.VIEW.getSelected()]
		guiValues = {'selected': self.getBoxSelected_text(),
				     'items': self.grid.DATA.gridRows18}
		return guiValues


# ******************************************************************************

def __boxes():pass


class ShowWhatBoxes(QtGui.QFrame):
	_log = _loggers.register_logger('qshot.SIDEBAR.taskbox.ShowWhatBoxes')

	def __init__(self, parent, accordions, boxes, FILTERS_CHANGED, saved_settings):
		self._log.debug('')
		super(ShowWhatBoxes, self).__init__(parent)
		self.DICT = self.__dict__
		self.setMaximumWidth(210)
		self.accordions = accordions
		self.boxes = boxes
		self.FILTERS_CHANGED = FILTERS_CHANGED

		self.layout1 = QtGui.QVBoxLayout()
		self.layout1.setSpacing(10)
		self.setLayout(self.layout1)

		self.layout2 = QtGui.QHBoxLayout()
		self.layout1.addLayout(self.layout2)

		self.buttonGroup = QtGui.QButtonGroup(self)
		for (code, label, width) in [('show_all',   'All', 30),
				                     ('show_asset', 'Assets', 190),
				                     ('show_shot',  'Shots', 60),
				                     ('show_other', 'Other', 50)]:
			rb = QtGui.QRadioButton(label)
			rb.setObjectName('ShowWhatBoxes/'+code)
			rb.setMinimumWidth(width)
			rb.setMaximumWidth(width)
			setattr(self, code, rb)

			callback = lambda *x: FILTERS_CHANGED(resize_boxes_after_load=True,
			                                      caller='ShowWhatBoxes')
			rb.clicked.connect(lambda: callback())
			rb.clicked.connect(lambda: self.setHighlights())

			self.layout2.addWidget(rb)
			self.buttonGroup.addButton(rb)
		self.setShowType(saved_settings)

		self.show_my_tasks = QtGui.QCheckBox('Show My Tasks Only')
		self.setUserTasksOnly(saved_settings)
		self.show_my_tasks.clicked.connect(lambda state: self.showMyTasksToggled(state))
		self.show_my_tasks.clicked.connect(lambda: self.setHighlights())
		self.layout1.addWidget(self.show_my_tasks)

		self.setHighlights()

	def setShowType(self, gui_values, blockSignals=False):
		self._log.debug('')

		if gui_values.get(c.t_showType_asset):
			self.show_asset.setChecked(True)
		elif gui_values.get(c.t_showType_shot):
			self.show_shot.setChecked(True)
		elif gui_values.get(c.t_showType_other):
			self.show_other.setChecked(True)
		else:
			self.show_all.setChecked(True)

	def setUserTasksOnly(self, gui_values, blockSignals=False):
		self._log.debug('')
		self.show_my_tasks.blockSignals(blockSignals)
		user_tasks_only = gui_values.get(c.t_user_tasks_only)
		import __init__
		if tsb_debug.MY_TASKS_ONLY:
			self.show_my_tasks.setChecked(user_tasks_only is not False) # disable when debugging

		if user_tasks_only is False:
			self.showMyTasksToggled(False, blockSignals=blockSignals)
		self.show_my_tasks.blockSignals(False)

	def showMyTasksToggled(self, state, blockSignals=False):
		self._log.debug('')
		acc = self.accordions[c.t_users]
		self.accordions[c.t_users].setCollapsed(state)
		self.accordions[c.t_users].setDisabled(state)
		self.boxes[c.t_users].setDisabled(state)
		if state:
			self.boxes[c.t_users].setToolTip('This box is disabled while <i>Show My Tasks Only</i> is on')
			self.accordions[c.t_users].setToolTip('This box is disabled while <i>Show My Tasks Only</i> is on')
		else:
			self.boxes[c.t_users].setToolTip('')
			self.accordions[c.t_users].setToolTip('')
		if not blockSignals:
			self.FILTERS_CHANGED('show_my_tasks',
						         resize_boxes_after_load=True)

	def setHighlights(self):
		self._log.debug('')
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
		##self.show_shot.setStyleSheet(['','color:blue'][self.show_shot.isChecked()])



class StatusBox(TaskFilterBox):
	signal_show_work_steps = QtCore.pyqtSignal()
	_log = _loggers.register_logger('qshot.SIDEBAR.taskbox.StatusBox')

	def buildBox(self):
		self._log.debug('')
		super(StatusBox, self).buildBox()
		self.workStatusesOnly = QtGui.QCheckBox('Show Work Statuses Only')
		self.workStatusesOnly.setChecked(True)
		self.workStatusesOnly.clicked[bool].connect(
			lambda: self.signal_show_work_steps.emit())
		self.mainLayout.addWidget(self.workStatusesOnly)

	def _loadGrid(self, restoreSelection):
		"""Sort statuses by weight first"""
		self._log.debug('[status] StatusBox._loadGrid')
		self.taskBoxData = sorted(self.taskBoxData, key=lambda x: x['weight'])
		for rec in self.taskBoxData:
			rec['code'] = 'SORTHACK:%02d-%s' % (rec['weight'], rec['code'])
		super(StatusBox, self)._loadGrid(restoreSelection)

	def getGuiValues2019(self):
		guiValues = super(StatusBox, self).getGuiValues2019()
		guiValues[c.t_workStatusesOnly] = self.workStatusesOnly.isChecked()
		return guiValues


class UserBox(TaskFilterBox):
	_log = _loggers.register_logger('qshot.SIDEBAR.taskbox.UserBox')

class ProjectBox(TaskFilterBox):
	_log = _loggers.register_logger('qshot.SIDEBAR.taskbox.ProjectBox')

	def loadBox(self, taskSidebarGuiValues, blockSignals):
		self._log.debug('')
		super(ProjectBox, self).loadBox(taskSidebarGuiValues, blockSignals)

class StepBox(TaskFilterBox):
	_log = _loggers.register_logger('qshot.SIDEBAR.taskbox.StepBox')
