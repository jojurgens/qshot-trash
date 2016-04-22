# -*- coding: utf-8 -*-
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
import qshot.config as CONFIG
RELOAD = False#CONFIG.IS_DEV
if RELOAD:
	print 'RELOADING TASK_SIDEBAR'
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
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.pages.filterbox_old as filterbox
import qshot.entities.task.page.task_sidebar_scratch as task_sidebar_scratch
import qshot.ui.sidebar_task_date_ui as sidebar_task_date_ui


import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

import os
MYTASKS_ONLY = True
kPROJECTS = 'project'
kUSERS = 'users'


_BLUE_BUTTON_CSS = """
		QPushButton {
		    padding: 7px;
		    font-weight: bold;
		    background: #4479BA;
		    color: #FFF;
		    border: solid 1px #20538D;
		    border-radius: 4px;
		 }
		QPushButton::hover {
		    background: orange;
		    color: black;
		 }
		QPushButton::checked {
		    background: #4479BA;
		    color: white;
		 }"""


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
		#self.show_asset.blockSignals(blockSignals)
		#self.show_shot.blockSignals(blockSignals)
		#self.show_other.blockSignals(blockSignals)
		#self.show_all.blockSignals(blockSignals)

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
		#self.show_asset.blockSignals(False)
		#self.show_shot.blockSignals(False)
		#self.show_all.blockSignals(False)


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



class StatusBox2(filterbox.FilterBoxOLD):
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

class UserBox(filterbox.FilterBoxOLD):
	pass

class ProjectBox(filterbox.FilterBoxOLD):
	pass

class ProjectBox(filterbox.FilterBoxOLD):
	def __init__(self, parent, what):
		super(ProjectBox, self).__init__(parent, what)


class StepBox2(filterbox.FilterBoxOLD):
	pass


class DateBox(QtGui.QWidget):
	signal_box_is_dirty = QtCore.pyqtSignal(bool)
	signal_boxfilters2_changed = QtCore.pyqtSignal()

	def __init__(self, parent):
		super(DateBox, self).__init__(parent)
		self.gui = sidebar_task_date_ui.Ui_Form()
		self.gui.setupUi(self)

		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)

		self.gui.verticalLayout_2.insertWidget(1, Separator())
		self.gui.verticalLayout_2.insertWidget(3, Separator())

		SIGNAL = self.signal_boxfilters2_changed
		for k, v in self.gui.__dict__.items():
			if isinstance(v, QtGui.QRadioButton):
				v.toggled.connect(lambda x: SIGNAL.emit())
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


	def select_today(self):
		today = dt.date.today()
		self.gui.calendarWidget.setSelectedDate(
			QtCore.QDate(today.year, today.month, today.day))
		self.gui.enable_filters.setChecked(True)

	def clear_selection(self, blockSignals=True):
		self.gui.enable_filters.blockSignals(blockSignals)
		self.gui.enable_filters.setChecked(False)
		self.gui.enable_filters.blockSignals(False)
		self._emit_signal()




import qshot.entities.note.ui.filterbox_ui as filterbox_ui
class NoteFilters(QtGui.QWidget):
	signal_boxfilters_changed = QtCore.pyqtSignal()

	def __init__(self, parent):
		super(NoteFilters, self).__init__(parent)
		self.gui = filterbox_ui.Ui_Form()
		self.gui.setupUi(self)

		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)

	def clear_selection(self, blockSignals):
		pass