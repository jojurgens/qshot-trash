# -*- coding: utf-8 -*-
"""
SELECT projectname FROM task WHERE `status` IN ('ip','rev','apr','cmpt') AND link_type='Shot' GROUP BY projectname
SELECT COUNT(id), projectname FROM task WHERE `status` IN ('ip','rev','apr','cmpt') AND link_type='Shot' GROUP BY projectname
"""

import os, sys
import itertools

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
#from qshot.entities.project.page.project_sidebar import PROJECT_TYPE_ICONS_also_used_elsewhere as TYPES
import qshot.config_tasks as config_tasks
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.loggers
import qshot.gui.ui.task_date_ui as task_date_ui

_LOGNAME = 'qgui.pages.asset.sidebar'
#from qshot.entities.task.page import kPROJECTS, kUSERS, USERNAME, INCLUDE_BUNNY, MYTASKS_ONLY, ROW_HEIGHT

import os
MYTASKS_ONLY = True
kPROJECTS = 'project'
kUSERS = 'users'
INCLUDE_BUNNY=("big_buck_XXXXbunny",'big_buck_bunny')['jj' in __file__]
ROW_HEIGHT = 17

PEKKA = False
NEW_STYLE_BOXES = False

# keys oh my

_projects = sqh.execute(
    """SELECT project.id, project.code, project.project_type
    FROM project
    INNER JOIN Task
    ON Task.status NOT IN ('omt', 'fin')
       AND Task.retired!=1
       AND  Task.project_id=Project.id
       AND (Project.status='active' OR Project.code='%s')
    GROUP BY Project.id
    ORDER BY Project.name"""% INCLUDE_BUNNY)

PROJECTS = []
import qshot.gui.datatypes.project as pp
pp.get_icon('project_type', 'commetrcial')

for p in _projects:
	PROJECTS.append([ p['code'], pp.get_icon('project_type', p['project_type'])])


class SideBar(sidebar.SideBar):
	page_type = 'Task'
	__debug = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__critical = qshot.loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = qshot.loggers.register_logger(_LOGNAME+'SideBar.signals').warn

	def build(self):
		super(SideBar, self).build()
		filters = self.get_filters()
		filters = self.get_filters()
		self.boxes['status'].load(filters)
		self.boxes['shot_steps'].load(filters)
		self.boxes['asset_steps'].load(filters)

		# preselect work steps in Status box
		#self.boxes['status'].listWidget.selectByValue(0, 'rdy ip rev apr rej'.split(' '))
		#if not NEW_STYLE_BOXES:
		#	self.accordions['status2'].hide()


	def add_items(self):
		self.__debug2('')
		self.boxes = odict()
		self.accordion_items = {}
		self.loading = False
		add = self.accordion_widget.addItem

		shot_or_asset_or_what = 'Shot'

		# BOXES
		self._add_box(kPROJECTS, 'Projects')
		self._add_box(kUSERS, 'Assignees', 200, False)
		#self._add_box__status(shot_or_asset_or_what)
		self._add_box('status', 'Status')
		self._add_box('status2', 'Status2')
		self._add_box('date', 'Date')
		self._add_box__steps()
		self._add_box('notes', 'Notes')
		self._add_checkBoxes()

		for acc in self.accordions.values():
			acc.setMinimumWidth(210)
			acc.setMaximumWidth(210)


	def _add_box(self, what, label, height=None, collapsed=False):
		if what == kPROJECTS:
			height = (len(PROJECTS)*ROW_HEIGHT) + 20
			self.boxes[what] = sidebar.FilterBox(self, kPROJECTS, PROJECTS, height)

		if what == kUSERS:
			self.boxes[what] = UserBox(self, kUSERS, None, height)
		elif what == 'notes':
			self.boxes[what] = NoteFilters(self)
		elif what=='date':
			self.boxes[what] = DateBox(self)
		elif what=='status':
			self.boxes[what] = StatusBox(self)
		elif what=='status2':
			self.boxes[what] = StatusBox2(self, 'status2')
		#elif what=='status':
		#	self.boxes[what] = StatusBox(self, 'status', 111)



		self.accordions[what] = \
		    self.accordion_widget.addItem(label, self.boxes[what], collapsed)

		# signals
		if what not in ('date', 'notes', 'status2'):
			# todo: refactor so all boxes have same signals and same get_filters method
			box = self.boxes[what]
			self.accordions[what].clear_selection.connect(box.listWidget.clearSelection)
			box.listWidget.signal_selection_changed.connect(self.FILTERS_CHANGED)

		elif what=='date':
			self.boxes['date'].signal_filters_changed.connect(self.FILTERS_CHANGED)
			#self.accordions['date'].setCollapsed(True)

		if what=='status':
			def load_statuses():
				filters = self.get_filters(True)
				self.boxes['status'].load(filters)
			box.signal_show_work_steps.connect(load_statuses)


	def _add_box__steps(self):
		self.steps = {}
		for type, Type, height in [('shot','Shot', 140), ('asset','Asset', 170)]:
			what = type+'_steps'
##			self.steps[Type] = qshot.config_tasks.STEPS2.get(Type)
##			self.steps[Type] = [(st.code, st.icon) for st in self.steps[Type]]
##			height = (len(self.steps[Type])*ROW_HEIGHT) + 10

			self.boxes[what] = StepBox(self, Type)#, height)
			self.accordions[what] = \
			    self.accordion_widget.addItem(Type+' Steps',
			                                  self.boxes[what], False)

			box, acc = self.boxes[what], self.accordions[what]
			acc.clear_selection.connect(box.listWidget.clearSelection)
			box.listWidget.signal_selection_changed.connect(self.FILTERS_CHANGED)
			self.steps[Type] = self.boxes[what].steps
			#box.listWidget.signal_selection_changed.connect(
			#    self._on_change_project_filters)


		#self.boxes['asset_steps'].setDisabled(True)
		#self.accordions['asset_steps'].setCollapsed(True)
		#self.accordions['shot_steps'].setCollapsed(True)


##	def _add_box__status(self, shot_or_asset_or_what):
##		statuses = qshot.config_tasks.get_statuses(shot_or_asset_or_what, self._projectname, '')
##		statuses = [(st.code, st.icon) for st in statuses]
##		height =  (len(statuses)*ROW_HEIGHT) + 10
##
##		box = self.boxes['status'] = sidebar.FilterBox(self, 'status', statuses, height)
##		acc = self.accordions['status'] =  \
##			    self.accordion_widget.addItem('Status', self.boxes['status'], False)
##
##		acc.clear_selection.connect(box.listWidget.clearSelection)
##		#box.listWidget.signal_selection_changed.connect(lambda x:self.FILTERS_CHANGED('status'))
##		box.listWidget.signal_selection_changed.connect(self.FILTERS_CHANGED)
##		box.listWidget.selectByValue(0, 'rdy ip rev apr rej'.split(' '))


	def _add_checkBoxes(self):
		self.show_my_tasks_only = QtGui.QCheckBox('Show My Tasks Only')
		self.show_my_tasks_only.clicked.connect(self.on_toggle_show_my_tasks)

		self.show_my_tasks_only.setChecked(MYTASKS_ONLY)
		self.on_toggle_show_my_tasks(MYTASKS_ONLY, blockSignals=True)

		self.mainLayout.insertWidget(0, self.show_my_tasks_only)
		self.mainLayout.insertWidget(1, QtGui.QLabel(''))
		#self.mainLayout.insertItem(1, qth.addSpacer(None, 1, 5, False))
		self.mainLayout.insertWidget(2, Separator(self))
		self.mainLayout.insertWidget(3, QtGui.QLabel(''))


	def on_toggle_show_my_tasks(self, state, blockSignals=False):
		#state = not state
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
			#self.boxes[kUSERS].load(self.get_filters())
		if not blockSignals:
			self.FILTERS_CHANGED('show_my_tasks')

##	def _on_change_project_filters(self, filters=None):
##		print '_on_change_project_filters'
##		filters = filters or self.get_filters()
##		if not self.accordions[kUSERS].isCollapsed():
##			self.boxes[kUSERS].load(filters)


	def FILTERS_CHANGED(self, called_from=''):#, changed_what):
		self.__signal('')
		if self.loading:
			# todo: thread to restore this in case of error
			# or just try except below
			return
		self.loading = True
		#if PEKKA:
		filters = self.get_filters(True)
		print 'EMIT FILTERS CHANGED'
		self._emit_filters_changed()

		if not self.accordions[kUSERS].isCollapsed()\
		   and called_from != kUSERS:# and not self.boxes[kUSERS].dirty:
			self.boxes[kUSERS].load(filters)

		if not self.accordions['status'].isCollapsed()\
		   and called_from != 'status':
			self.boxes['status'].load(filters)

		if not self.accordions['status2'].isCollapsed()\
		   and called_from != 'status2' and NEW_STYLE_BOXES:
			self.boxes['status2'].load(filters)

		if not self.accordions['shot_steps'].isCollapsed()\
		   and called_from != 'shot_steps':
			self.boxes['shot_steps'].load(filters)

		if not self.accordions['asset_steps'].isCollapsed()\
		   and called_from != 'asset_steps':
			self.boxes['asset_steps'].load(filters)

		self.loading = False


##		#if changed_what in (kPROJECTS, 'status', 'show_my_tasks'):
##		self._on_change_project_filters(filters)
##			#self.boxes[changed_what].listWidget.signal_selection_changed.connect(
##			#   lambda: self._on_change_project_filters(filters))


	def get_filters(self, prnt=False):
		import qshot.entities.task.page.task_sidebar_scratch as scratch
		self.__critical('get database conditions from sidebar')
		print 'reload(qshot.entities.task.page.task_sidebar_scratch)'
		reload(scratch)
		return scratch.get_filters(self, prnt=prnt)

	def has_filters(self):
		self.__debug('')
		return self.get_filters() != {}



class DateBox(QtGui.QWidget):
	signal_filters_changed = QtCore.pyqtSignal()

	def __init__(self, parent):
		super(DateBox, self).__init__(parent)
		self.gui = task_date_ui.Ui_Form()
		self.gui.setupUi(self)

		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)

		self.gui.verticalLayout_2.insertWidget(1, Separator())
		self.gui.verticalLayout_2.insertWidget(3, Separator())
		#layout.addWidget(self.gui)
		#self.gui.start.setChecked(True)
		#self.gui.on.setChecked(True)

		SIGNAL = self.signal_filters_changed
		for k, v in self.gui.__dict__.items():
			if isinstance(v, QtGui.QRadioButton):
				v.toggled.connect(lambda x: SIGNAL.emit())
		self.gui.comboBox.currentIndexChanged.connect(lambda x: SIGNAL.emit())
		self.gui.calendarWidget.selectionChanged.connect(lambda: SIGNAL.emit())
		self.gui.enable_filters.clicked.connect(lambda *x: SIGNAL.emit())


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

		#custom = qth.getValue(self.gui.comboBox)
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


import qshot.entities.note.ui.filterbox_ui as filterbox_ui
class NoteFilters(QtGui.QWidget):
	signal_filters_changed = QtCore.pyqtSignal()

	def __init__(self, parent):
		super(NoteFilters, self).__init__(parent)
		self.gui = filterbox_ui.Ui_Form()
		self.gui.setupUi(self)

		layout = QtGui.QHBoxLayout(self)
		self.setLayout(layout)



class UserBox(sidebar.FilterBox):
	def load(self, filters):
		import qshot.entities.task.page.task_sidebar_scratch as scratch
		reload(scratch)
		current_selection, records = \
		    scratch.load_shittybang_banana(self, self.what, filters, PROJECTS)
		super(UserBox, self).load(records)

		if current_selection:
			self.listWidget.selectByValue(0, current_selection)


class StatusBox(sidebar.FilterBox):
	signal_show_work_steps = QtCore.pyqtSignal()

	def __init__(self, parent):
		super(StatusBox, self).__init__(parent, 'status')
		#self.load()

	#def __init__(self, *args, **kwargs):
	#	#statuses = qshot.config_tasks.get_statuses(shot_or_asset_or_what, self._projectname, '')
	#	#statuses = [(st.code, st.icon) for st in statuses]

	def build(self):
		super(StatusBox, self).build()
		self.work_only = QtGui.QCheckBox('Show Work Steps Only')
		self.work_only.setChecked(True)
		self.work_only.clicked.connect(
		    lambda: self.signal_show_work_steps.emit())
		self.mainLayout.addWidget(self.work_only)


	def load(self, filters=None):
		import qshot.entities.task.page.task_sidebar_scratch as scratch
		reload(scratch)
		current_selection, records = \
		    scratch.load_shittybang_banana(self, 'status', filters, PROJECTS)

		super(StatusBox, self).load(records)

		if current_selection:
			self.listWidget.selectByValue(0, current_selection)

class StatusBox2(sidebar.FilterBox2):

	def load(self, filters=None):
		import qshot.entities.task.page.task_sidebar_scratch as scratch
		reload(scratch)
		current_selection, records = \
		    scratch.load_shittybang_banana(self, 'status2', filters, PROJECTS)

		#super(StatusBox2, self).load(records)
		self.grid.VIEW.header().hide()

		#if current_selection:
		#	self.listWidget.selectByValue(0, current_selection)
		self.grid.updateView(records)

class StepBox(sidebar.FilterBox):
	def __init__(self, parent, entity_type):
		super(StepBox, self).__init__(parent, entity_type+'_steps')
		self.entity_type = entity_type
		steps = qshot.config_tasks.STEPS2.get(entity_type)
		self.steps = dict((st.code, st) for st in steps)
		#self.load()

	def load(self, filters=None):
		import qshot.entities.task.page.task_sidebar_scratch as scratch
		reload(scratch)
		current_selection, records = \
		    scratch.load_shittybang_banana(self, self.entity_type.lower()+'_steps',
		                                   filters, PROJECTS)

		super(StepBox, self).load(records)

		if current_selection:
			self.listWidget.selectByValue(0, current_selection)



if __name__ == '__main__':
	PEKKA = True
	sidebar._demo(SideBar)