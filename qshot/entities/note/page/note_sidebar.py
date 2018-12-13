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
from qshot.qt.widgets.separator import Separator
accordion.AccordionWidget.NoDragDrop = True
import qshot.icons2 as qicons

from qshot import odict
from qshot import odict
import qshot.config as CONFIG
import qshot.configg.gui as config_gui
import qshot.config_tasks as config_tasks
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.gui.taskfilters as taskfilters
import qshot.gui.pages.sidebar as sidebar
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.loggers as loggers
import qshot.entities.note.ui.notes_sidebar_ui as ui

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
       AND Task.retired=0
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
	__debug = loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = (loggers.register_logger(_LOGNAME+'.SideBar').info \
	            if loggers.annoying_logging['SideBar'] else lambda *x: x)
	__critical = loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = loggers.register_logger(_LOGNAME+'SideBar.signals').warn

	def add_items(self):
		self.__debug2('')
		from qshot.qt.widgets.separator import Separator
		layout = QtGui.QVBoxLayout(self)
		self.mainLayout.insertLayout(0, layout)

		Form = QtGui.QWidget()
		self.gui = ui.Ui_Form()
		self.gui.setupUi(Form)
		layout.addWidget(Form)
		self.gui.pushButton_type_todo.setIcon(qicons.qshot.todo.QIcon)
		self.gui.pushButton_type_sticky.setIcon(qicons.qshot.sticky.QIcon)
		self.gui.pushButton_type_info.setIcon(qicons.qshot.info.QIcon)

		def emit(*x):
			self.sidebar_filters_changed.emit()
		for butt in (self.gui.button_inBox, self.gui.button_sentNotes, self.gui.button_allNotes,
		             self.gui.checkBox_showClosedNotes, self.gui.checkBox_activeProjectsOnly,
		             self.gui.pushButton_type_todo, self.gui.pushButton_type_sticky, self.gui.pushButton_type_info):
			butt.clicked.connect(emit)

		self.gui.projectMenuButton.changed.connect(emit)
		self.gui.clearProjectButton.clicked.connect(self.gui.projectMenuButton.clearProject)

		self.gui.checkBox_noteCreated.clicked.connect(emit)
		self.gui.combo_noteCreatedWhen.currentIndexChanged.connect(emit)
		self.gui.noteDate.dateChanged.connect(emit)
		for lineEdit in (self.gui.f_subject, self.gui.f_author,
		                 self.gui.f_link_code, self.gui.f_step):
			lineEdit.textEditDone.connect(emit)
			if CONFIG.devoptions.TEXT_SEARCH_DELAY:
				lineEdit.setDelay(1)
				lineEdit.textEditedDelayed.connect(emit)


	def get_filters(self, caller='?'):
		filters = self.get_standard_filters(caller)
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
		    'project':         self.gui.projectMenuButton.getValue(),
		    'subject':         self.gui.f_subject.text(),
		    'note_created_enable': self.gui.checkBox_noteCreated.isChecked(),
		    'note_created_when': self.gui.combo_noteCreatedWhen.currentText(),
		    'note_created':    self.gui.noteDate.date().toPyDate()
		}
		return filters


if __name__ == '__main__':
	PEKKA = True
	sidebar._demo(SideBar)