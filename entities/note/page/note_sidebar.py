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

	def add_items(self):
		self.__debug2('')

		from qshot.qt.widgets.separator import Separator
		layout = QtGui.QVBoxLayout(self)
		self.mainLayout.insertLayout(0, layout)


		layout1 = QtGui.QHBoxLayout()
		layout1.setMargin(5)
		self.f_show_all   = QtGui.QRadioButton('Show All ')
		self.f_filter     = QtGui.QRadioButton('Restrict to notes:')

		layout.addWidget(self.f_show_all)
		layout.addWidget(self.f_filter)
		#layout.addItem(QtGui.QSpacerItem(1, 5,
		#                QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))
		#layout.addLayout(layout1)

		viggy = QtGui.QWidget()
		viggy.setContentsMargins(2,0,0,0)
		gagag = QtGui.QVBoxLayout(viggy)
		layout.addWidget(viggy)

		self.f_author     = QtGui.QCheckBox('Written by me  ')
		self.f_recipient  = QtGui.QCheckBox('Adressed to me  ')
		self.f_tasks      = QtGui.QCheckBox('On my tasks     ')
		gagag.addWidget(self.f_author)
		gagag.addWidget(self.f_recipient)
		gagag.addWidget(self.f_tasks)

		self.f_show_all.clicked[bool].connect(lambda x: viggy.setEnabled(not x))
		self.f_filter.clicked[bool].connect(viggy.setEnabled)

		self.f_closed     = QtGui.QCheckBox('Show closed notes    ')
		self.f_active_projects = QtGui.QCheckBox('Active projects only  ')
		layout.addWidget(self.f_active_projects)
		layout.addWidget(self.f_closed)

		layout.addItem(QtGui.QSpacerItem(1, 10,
		                QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum))
		#self.f_replied_to = QtGui.QCheckBox('Notes I\'ve replied to  ')

		for f in (self.f_show_all, self.f_filter,
		          self.f_author, self.f_recipient, self.f_tasks,
		          self.f_closed, self.f_active_projects):
			f.clicked[bool].connect(lambda: self.sidebar_filters_changed.emit())
			f.clicked[bool].connect(self.get_filters)

		for f in (self.f_filter, self.f_author, self.f_recipient, self.f_tasks, self.f_active_projects):
			f.setChecked(True)
		self.f_recipient.setDisabled(True)


	def get_filters(self, prnt=False):
		filters = {
		    'text_search': self.SEARCH_FIELD_UGLY_HACK.text(),
		    'closed': self.f_closed.isChecked(),
		    'active_projects': self.f_active_projects.isChecked(),
		    'author': [False, self.f_author.isChecked()][self.f_filter.isChecked()],
		    'tasks':  [False, self.f_tasks.isChecked()][self.f_filter.isChecked()]
		}

		""" 'author': self.f_author.isChecked(),
			#'recipient': self.f_recipient.isChecked(),
			'tasks': self.f_tasks.isChecked(),
			'closed': self.f_closed.isChecked()}"""

		if prnt:
			print filters
		return filters


if __name__ == '__main__':
	PEKKA = True
	sidebar._demo(SideBar)