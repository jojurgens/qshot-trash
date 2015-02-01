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

import qshot.icons2 as qicons
from qshot.qt.widgets.separator import Separator
from qshot import odict
import qshot.config as CONFIG
import qshot.configg.gui as config_gui
import qshot.config_tasks as config_tasks
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.loggers

_LOGNAME = 'qgui.pages.asset.sidebar'

import os
MYTASKS_ONLY = True
kPROJECTS = 'project'
kUSERS = 'users'
INCLUDE_BUNNY=("big_buck_XXXXbunny",'big_buck_bunny')[CONFIG.IS_DEV]
ROW_HEIGHT = 17

PEKKA = False
NEW_STYLE_BOXES = False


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


from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode

STYLESHIT = """
QPushButton {
	padding: 7px;
	font-weight: bold;
    background: rgb(100,100,100);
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

		Form = QtGui.QWidget()
		import qshot.ui.notes_sidebar_ui as ui
		self.gui = ui.Ui_Form()
		self.gui.setupUi(Form)
		layout.addWidget(Form)
		self.gui.pushButton_type_todo.setIcon(qicons.qshot.todo.getQIcon())
		self.gui.pushButton_type_sticky.setIcon(qicons.qshot.sticky.getQIcon())
		self.gui.pushButton_type_info.setIcon(qicons.qshot.info.getQIcon())

		if config_gui.SCHEME=='motif':
			for butt in (self.gui.button_inBox, self.gui.button_sentNotes, self.gui.button_allNotes,
			             self.gui.checkBox_showClosedNotes, self.gui.checkBox_activeProjectsOnly,
			             self.gui.pushButton_type_all, self.gui.pushButton_type_todo,
			             self.gui.pushButton_type_sticky, self.gui.pushButton_type_info):
				butt.setStyleSheet('')


		for butt in (self.gui.button_inBox, self.gui.button_sentNotes, self.gui.button_allNotes,
		             self.gui.checkBox_showClosedNotes, self.gui.checkBox_activeProjectsOnly,
		             self.gui.pushButton_type_todo, self.gui.pushButton_type_sticky, self.gui.pushButton_type_info):
			butt.clicked.connect(lambda: self.sidebar_filters_changed.emit())

		for lineEdit in (self.gui.f_subject, self.gui.f_author, self.gui.f_project,
		                 self.gui.f_link_code, self.gui.f_step):
			lineEdit.setDelay(0.5)
			lineEdit.pressedEnter.connect(lambda x: self.sidebar_filters_changed.emit())
			lineEdit.textEditedDelayed.connect(lambda x: self.sidebar_filters_changed.emit())


	def get_filters(self, prnt=1, called_from='?'):
		filters = self.get_standard_filters(called_from)
		if filters.pop('custom_search_filter', None):
			return filters

		type = 'all'
		if self.gui.pushButton_type_info.isChecked():
			type = 'info'
		if self.gui.pushButton_type_sticky.isChecked():
			type = 'sticky'
		if self.gui.pushButton_type_todo.isChecked():
			type = 'todo'

		#sent = self.gui.button_sentNotes.isChecked()
		filters = {
		    'text_search':     self.SEARCH_FIELD_UGLY_HACK.text(),
		    'closed':          self.gui.checkBox_showClosedNotes.isChecked(),
		    'active_projects': self.gui.checkBox_activeProjectsOnly.isChecked(),
		    'sent':            self.gui.button_sentNotes.isChecked(),
		    'tasks':           True,
		    'all':             self.gui.button_allNotes.isChecked(),
		    'type':            type,
		    'author':          self.gui.f_author.text(),
		    'link_code':       self.gui.f_link_code.text(),
		    'step':            self.gui.f_step.text(),
		    'project':         self.gui.f_project.text(),
		    'subject':         self.gui.f_subject.text(),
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