# -*- coding: utf-8 -*-
"""
SELECT projectname FROM task WHERE `status` IN ('ip','rev','apr','cmpt') AND link_type='Shot' GROUP BY projectname
SELECT COUNT(id), projectname FROM task WHERE `status` IN ('ip','rev','apr','cmpt') AND link_type='Shot' GROUP BY projectname
"""
RELOAD = False
import os, sys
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

from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.accordion as accordion
accordion.AccordionWidget.NoDragDrop = True

import qshot.qt.icons as qicons
from qshot.qt.widgets.separator import Separator
from qshot import odict
import qshot.config_tasks as config_tasks
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.entities.task.page.task_sidebar_scratch as task_sidebar_scratch
import qshot.loggers
import qshot.gui.ui.task_date_ui as task_date_ui

_LOGNAME = 'qgui.pages.task.task_sidebar.'

import os
MYTASKS_ONLY = True
kPROJECTS = 'project'
kUSERS = 'users'


class SideBar(sidebar.SideBar):
	page_type = 'Task'
	__debug = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__critical = qshot.loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = qshot.loggers.register_logger(_LOGNAME+'SideBar.signals').warn


	def build(self):
		super(SideBar, self).build()
		self.__debug('after super')
		#filters = self.get_filters('TaskSideBar.build')
		gui_values = self.get_gui_values()
		self.__debug('got gui values')

		for k, box in self.boxes.items():
			if isinstance(box, sidebar.FilterBox2):
				self.__debug("call load on box '%s'" % k)
				box.load(gui_values)
				self.__debug("finished load on box '%s'" % k)
		self._set_box_height('build')
		self.__debug('task-SideBar.build done')

	def add_items(self):
		self.__debug2('')
		self.boxes = odict()
		self.accordion_items = {}
		self.loading = False
		add = self.accordion_widget.addItem

		self._add_box('project2', 'Projects2')
		self._add_box(kUSERS, 'Assignees', 200, False)
		self._add_box('status2', 'Status')
		self._add_box('date', 'Date')
		self._add_box('step_asset', 'Asset Steps')
		self._add_box('step_shot', 'Shot Steps')
		self._add_box('notes', 'Notes')
		self._add_checkBoxes()

		for acc in self.accordions.values():
			acc.setMinimumWidth(210)
			acc.setMaximumWidth(210)

		#self.search_lineedit_UGLY


	def _add_box(self, what, label, height=None, collapsed=False):
		if what=='project2':
			self.boxes[what] = ProjectBox(self, 'project')

		if what == kUSERS:
			self.boxes[what] = UserBox(self, kUSERS, None, height)
		elif what == 'notes':
			self.boxes[what] = NoteFilters(self)
		elif what=='date':
			self.boxes[what] = DateBox(self)
		elif what=='status2':
			self.boxes[what] = StatusBox2(self, 'status2')
		elif what.startswith('step'):
			self.boxes[what] = StepBox2(self, what)

		BOX = self.boxes[what]
		self.accordions[what] = \
			self.accordion_widget.addItem(label, BOX, collapsed)

		# signals
		if what=='date':
			BOX.signal_boxfilters_changed.connect(self.FILTERS_CHANGED)
		elif isinstance(BOX, sidebar.FilterBox2):

			BOX.signal_boxfilters2_changed.connect(self.FILTERS_CHANGED)
			BOX.signal_box_is_dirty.connect(
				lambda dirty: self.set_dirty(self.accordions[what], dirty))
			self.accordions[what].clear_selection.connect(BOX.clear_selection)
			self.accordions[what].clear_selection.connect(self._set_box_height)

			if what=='status2':
				def load_statuses2():
					gui_values = self.get_gui_values()
					BOX.load(gui_values)
					self._set_box_height()

				BOX.signal_show_work_steps.connect(load_statuses2)
				self.accordions[what].clear_selection.connect(self._set_box_height)

		elif what != 'notes':
			self.accordions[what].clear_selection.connect(BOX.listWidget.clearSelection)
			BOX.listWidget.signal_selection_changed.connect(self.FILTERS_CHANGED)

	def _add_checkBoxes(self):
		def set_debug_printing(state):
			self._debug_printing = state
			for box in self.boxes.values():
				box._debug_printing = state

		debug_printing = QtGui.QCheckBox('Debug printing')
		debug_printing.clicked[bool].connect(set_debug_printing)
		self.mainLayout.addWidget(debug_printing)

		self.show_what = ShowWhatBoxes(self, self.accordions, self.boxes,
		                               self.FILTERS_CHANGED, self._set_box_height)
		self.mainLayout.insertWidget(0, self.show_what)


	def FILTERS_CHANGED(self, called_from='', resize_boxes_after_load=False):#, changed_what):
		self.__signal('')

		# set self.loading to True, to avoid multiple loads. Use a timer to
		# reset this, in case something goes wrong
		if self.loading:
			return
		self.loading = True
		def self_loading_false():
			self.loading = False
		QtCore.QTimer.singleShot(1000, self_loading_false)

		gui_values = self.get_gui_values(True)
		filters = self.get_filters('TaskSideBar.FILTERS_CHANGED')

		if self._debug_printing:
			print '\n' + ('='*80)
			print pprint.pformat(filters)

		# Emit sidebar_filters_changed. This initiates main grid loading
		self._emit_filters_changed()

		# update the filter boxes
		# MEGA TODO: Use thread
		for k in self.boxes.keys():
			if isinstance(self.boxes[k], sidebar.FilterBox2)\
			   and not self.accordions[k].isCollapsed()\
			   and called_from != k:
				self.boxes[k].load(gui_values)

		self.loading = False
		if resize_boxes_after_load:
			self._set_box_height()


	def get_filters(self, called_from='', prnt=False, **gui_values):
		if not isinstance(called_from, basestring):
			raise TypeError('called_from')
		self.__debug('get_filters called from: %s'%called_from)
		self.__critical('get database conditions from sidebar')
		if RELOAD:
			reload(task_sidebar_scratch)
		filth = task_sidebar_scratch.get_filters(self, prnt=prnt, **gui_values)
		return filth


	def get_gui_values(self, prnt=False):
		if RELOAD:
			reload(task_sidebar_scratch)
		return task_sidebar_scratch.get_gui_values(self)

	def has_filters(self):
		self.__debug('')
		return self.get_filters('TaskSideBar.has_filters') != {}

	def set_dirty(self, accordion, state):
		if accordion.showClearButton() != state:
			accordion.setShowClearButton(state)
			accordion.repaint()




class ShowWhatBoxes(QtGui.QFrame):
	def __init__(self, parent, accordions, boxes, FILTERS_CHANGED, SET_BOX_HEIGHT):
		super(ShowWhatBoxes, self).__init__(parent)
		self.setMaximumWidth(210)
		self.accordions = accordions
		self.boxes = boxes
		self.FILTERS_CHANGED = FILTERS_CHANGED
		self.SET_BOX_HEIGHT = SET_BOX_HEIGHT

		hbox = QtGui.QHBoxLayout()
		self.label = QtGui.QLabel('Show:')
		self.label.setMaximumWidth(50)
		hbox.addWidget(self.label)

		self.buttonGroup = QtGui.QButtonGroup(self)
		for (code, label, width) in [
	        ('show_all', 'All', 40),
	        ('show_asset', 'Assets', 60),
	        ('show_shot', 'Shots', 50)]:
			rb = QtGui.QRadioButton(label)
			rb.setMaximumWidth(width)
			setattr(self, code, rb)
			rb.clicked[bool].connect(lambda *x: self.FILTERS_CHANGED(resize_boxes_after_load=True))

			hbox.addWidget(rb)
			self.buttonGroup.addButton(rb)
		self.show_all.setChecked(True)

		self.show_my_tasks = QtGui.QCheckBox('Show My Tasks Only')
		self.show_my_tasks.clicked[bool].connect(self.on_toggle_show_my_tasks)

		self.show_my_tasks.setChecked(MYTASKS_ONLY)
		self.on_toggle_show_my_tasks(MYTASKS_ONLY, blockSignals=True)

		layout = QtGui.QVBoxLayout()
		self.setLayout(layout)

		layout.addLayout(hbox)
		layout.addWidget(self.show_my_tasks)


	def on_toggle_show_my_tasks(self, state, blockSignals=False):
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


class StatusBox2(sidebar.FilterBox2):
	signal_show_work_steps = QtCore.pyqtSignal()

	def build(self):
		super(StatusBox2, self).build()
		self.work_only = QtGui.QCheckBox('Show Work Steps Only')
		self.work_only.setChecked(True)
		self.work_only.clicked[bool].connect(
			lambda: self.signal_show_work_steps.emit())
		self.mainLayout.addWidget(self.work_only)


	def _load_data_in_grid(self):
		# sort status by weight
		self.records = sorted(self.records, key=lambda x: x['weight'])
		for rec in self.records:
			rec['code'] = 'SORTHACK:%02d-%s' % (rec['weight'], rec['code'])

		super(StatusBox2, self)._load_data_in_grid()

class UserBox(sidebar.FilterBox2):
	pass

class ProjectBox(sidebar.FilterBox2):
	pass

class ProjectBox(sidebar.FilterBox2):
	pass


class StepBox2(sidebar.FilterBox2):
	pass


class DateBox(QtGui.QWidget):
	signal_boxfilters_changed = QtCore.pyqtSignal()

	def __init__(self, parent):
		super(DateBox, self).__init__(parent)
		self.gui = task_date_ui.Ui_Form()
		self.gui.setupUi(self)

		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)

		self.gui.verticalLayout_2.insertWidget(1, Separator())
		self.gui.verticalLayout_2.insertWidget(3, Separator())

		SIGNAL = self.signal_boxfilters_changed
		for k, v in self.gui.__dict__.items():
			if isinstance(v, QtGui.QRadioButton):
				v.toggled.connect(lambda x: SIGNAL.emit())
		self.gui.comboBox.currentIndexChanged.connect(lambda x: SIGNAL.emit())
		self.gui.calendarWidget.selectionChanged.connect(lambda: SIGNAL.emit())
		self.gui.enable_filters.clicked[bool].connect(lambda *x: SIGNAL.emit())

		self.gui.selectToday.clicked[bool].connect(self.select_today)


	def get_filters(self):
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


	def select_today(self):
		today = dt.date.today()
		self.gui.calendarWidget.setSelectedDate(
			QtCore.QDate(today.year, today.month, today.day))
		self.gui.enable_filters.setChecked(True)



import qshot.entities.note.ui.filterbox_ui as filterbox_ui
class NoteFilters(QtGui.QWidget):
	signal_boxfilters_changed = QtCore.pyqtSignal()

	def __init__(self, parent):
		super(NoteFilters, self).__init__(parent)
		self.gui = filterbox_ui.Ui_Form()
		self.gui.setupUi(self)

		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)

if __name__ == '__main__':
	sidebar._demo(SideBar)