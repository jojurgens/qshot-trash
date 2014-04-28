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
import qshot.config_tasks as config_tasks
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.loggers
_LOGNAME = 'qgui.pages.asset.sidebar'

USERNAME = os.getenv('USERNAME', os.getenv('USER'))
if USERNAME == 'joju':
	USERNAME = 'jo'
MYTASKS_ONLY = True


ICONS = 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/gui/resources/'

##projectnames = sqh.execute(("SELECT projectname FROM task "
##                             "WHERE `status` IN ('ip','rev','apr','cmpt') "
##                             "AND link_type='Shot' GROUP BY projectname"), as_dict=False)
##projectnames = [_pr[0] for _pr in _projectnames]


PROJECTS = [
    #('hydro_seeds',    'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_0/qshot/entities/project/page/project_type/commercial.png'),
    ('fjordland_alver', 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_0/qshot/entities/project/page/project_type/commercial.png'),
    ('kongsberg',      'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_0/qshot/entities/project/page/project_type/commercial.png'),
    ('knutsen',        'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_0/qshot/entities/project/page/project_type/feature_film.png'),
    #('pelle2',         'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_0/qshot/entities/project/page/project_type/feature_film.png'),
    ('rulletrappen',   'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_0/qshot/entities/project/page/project_type/short_film.png'),
    #('solan',          'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_0/qshot/entities/project/page/project_type/feature_film.png'),
    ('big_buck_bunny', 'S:/pipeline/qscripts/qscripts_jj2/qscripts/packages/qshot/qshot_2_0/qshot/entities/project/page/status/test.png')
]
"""
SELECT Project.project_type, Project.name, Project.code, Project.id, COUNT(Task.id) AS task_count, Project.status
FROM Task
INNER JOIN Project ON Task.project_id = Project.id
WHERE Task.status NOT IN ('fin', 'omt')
AND Task.link_type='Shot'
AND Project.status='Active' OR Project.code IN ('big_buck_bunny','knutsen')
GROUP BY Project.name ORDER BY Project.name
"""

PEKKA = False


class SideBar(sidebar.SideBar):
	page_type = 'Task'
	__debug = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__critical = qshot.loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = qshot.loggers.register_logger(_LOGNAME+'SideBar.signals').warn


	def add_items(self):
		self.__debug2('')
		self.boxes = {}
		self.accordion_items = {}
		add = self.accordion_widget.addItem

		shot_or_asset_or_what = 'Shot'

		# PROJECT
		self.boxes['project'] = sidebar.FilterBox(self, PROJECTS, 130)
		self.accordions['project'] = add('Projects', self.boxes['project'], False)
		self.boxes['project'].listWidget.selectAll()

		# STEP
		steps = qshot.config_tasks.get_steps2('Shot', '', '')
		steps = [(st.code, st.icon) for st in steps]

		self.boxes['steps'] = sidebar.FilterBox(self, steps, 80)
		self.accordions['steps'] = add('Steps', self.boxes['steps'], False)
		self.boxes['steps'].listWidget.selectAll()

		#self.boxes['steps'].listWidget.selectAll()


		# STATUS
		statuses = qshot.config_tasks.get_statuses(shot_or_asset_or_what, self._projectname, '')
		statuses = [(st.code, st.icon) for st in statuses]

		self.boxes['status'] = sidebar.FilterBox(self, statuses, 180)
		self.accordions['status'] = add('Status', self.boxes['status'], False)
		self.boxes['status'].listWidget.selectByValue(0, 'rdy ip rev apr rej'.split(' '))


		# USERS
		usernames = sqh.execute(('SELECT usernames FROM task '
		                'WHERE project_id=324 AND usernames!="" '
		                'AND usernames IS NOT NULL GROUP BY usernames'), as_dict=False)
		usernames = [usr[0].split(', ') for usr in usernames.fetchall()]
		usernames = sorted(set([(usr, None) for usr in itertools.chain(*usernames)]))

		self.boxes['users'] = sidebar.FilterBox(self, usernames, 250)
		self.accordions['users'] = add('Assignees', self.boxes['users'], False)

		# DATE
		self.boxes['date'] = TaskDateFilters(self)
		self.accordions['date'] = add('Date', self.boxes['date'], False)


		# NOTE
		self.boxes['notes'] = NoteFilters(self)
		self.accordions['notes'] = add('Notes beta', self.boxes['notes'], False)

		self.show_my_tasks_only = QtGui.QCheckBox('Show My Tasks Only')
		self.show_my_tasks_only.clicked.connect(self.on_toggle_show_my_tasks)

		self.show_my_tasks_only.setChecked(MYTASKS_ONLY)
		self.on_toggle_show_my_tasks(MYTASKS_ONLY, blockSignals=True)

		self.mainLayout.insertWidget(0, self.show_my_tasks_only)
		self.mainLayout.insertWidget(1, QtGui.QLabel(''))
		#self.mainLayout.insertItem(1, qth.addSpacer(None, 1, 5, False))
		self.mainLayout.insertWidget(2, Separator(self))
		self.mainLayout.insertWidget(3, QtGui.QLabel(''))

		# signals
		for name in self.boxes.keys():
			if name not in ('date', 'notes'):
				# todo: refactor so all boxes have same signals and same get_filters method
				box = self.boxes[name]
				accordion = self.accordions[name]
				accordion.clear_selection.connect(box.listWidget.clearSelection)
				box.listWidget.signal_selection_changed.connect(self.FILTERS_CHANGED)

		self.boxes['date'].signal_filters_changed.connect(self.FILTERS_CHANGED)


	def on_toggle_show_my_tasks(self, state, blockSignals=False):
		#state = not state
		print 'MY TASKS', state
		acc = self.accordions['users']
		self.accordions['users'].setCollapsed(state)
		self.accordions['users'].setDisabled(state)
		self.boxes['users'].setDisabled(state)
		if state:
			self.boxes['users'].setToolTip('boxes This box is disabled while <i>Show My Tasks Only</i> is on')
			self.accordions['users'].setToolTip('accordions This box is disabled while <i>Show My Tasks Only</i> is on')
		else:
			self.boxes['users'].setToolTip('boxes')
			self.accordions['users'].setToolTip('accordions')
		if not blockSignals:
			self.FILTERS_CHANGED()


	def FILTERS_CHANGED(self):
		self.__signal('')
		if PEKKA:
			self.get_filters()
		self._emit_filters_changed()


	def get_filters(self):
		self.__critical('get database conditions from sidebar')
		projects = [x.text() for x in self.boxes['project'].listWidget.selectedItems()]
		users    = [x.text() for x in self.boxes['users'].listWidget.selectedItems()]
		status   = [x.text() for x in self.boxes['status'].listWidget.selectedItems()]
		steps    = [x.text() for x in self.boxes['steps'].listWidget.selectedItems()]
		dates    = self.boxes['date'].get_filters()

		#text_search = self.SEARCH_FIELD_UGLY_HACK.text()

		has_filters = False
		filters = {}
		conditions = {'operator': 'and', 'conditions': []}

		if projects:
			conditions['conditions'].append(['projectname', 'is', projects])
		if status:
			conditions['conditions'].append(['status', 'is', status])
			has_filters = True

		if steps:
			conditions['conditions'].append(['step', 'is', steps])
			has_filters = True

		if dates:
			filters['dates'] = dates

		if self.show_my_tasks_only.checkState():
			conditions['conditions'].append(['usernames', 'is', [USERNAME]])
			has_filters = True

		elif users:
			conditions['conditions'].append(['usernames', 'is', users])
			has_filters = True

##		if not has_filters:
##			print "At least one filter, in addition to Projects, must be enabled"
##			return {}

		#conditions['conditions'].append(['link_type', 'is', ['Shot']])

		if conditions:
			filters['conditions'] = conditions


		import pprint
		print pprint.pformat(filters)

		return filters

	def has_filters(self):
		self.__debug('')
		return self.get_filters() != {}



import qshot.gui.ui.task_date_ui as task_date_ui
class TaskDateFilters(QtGui.QWidget):
	signal_filters_changed = QtCore.pyqtSignal()

	def __init__(self, parent):
		super(TaskDateFilters, self).__init__(parent)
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

if __name__ == '__main__':
	PEKKA = True
	sidebar._demo(SideBar)