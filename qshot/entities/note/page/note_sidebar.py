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

from qshot import constants as c
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.accordion as accordion
from qshot.qt.widgets.separator import Separator
accordion.AccordionWidget.NoDragDrop = True
import qshot.icons2 as qicons

from qshot import odict
import qshot.loggers as loggers
import qshot.config as CONFIG
import qshot.configg.gui as config_gui
import qshot.config2.color as colorconf
import qshot.config_tasks as config_tasks
import qshot.sql.model as m
import qshot.api.db as db
import qshot.gui.sidebar.sidebar_taskfilters as taskfilters
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.widgets.projectmenu as projectmenu
import qshot.loggers
import qshot.entities.note.ui.notes_sidebar_ui as ui

_LOGNAME = 'qgui.pages.asset.sidebar'

import os
MYTASKS_ONLY = True
kPROJECTS = 'project'
kUSERS = 'users'
INCLUDE_BUNNY=("no_bunny_for_you",'big_buck_bunny')[CONFIG.debug2.show_big_buck_bunny]
ROW_HEIGHT = 17

PEKKA = False
NEW_STYLE_BOXES = False


_projects = db.execute(
    """SELECT project.id, project.code, project.project_type
    FROM project
    INNER JOIN Task
    ON Task.status NOT IN ('omt', 'fin')
       AND Task.retired=0
       AND  Task.project_id=Project.id
       AND (Project.status='active' OR Project.code='%s')
    GROUP BY Project.id
    ORDER BY Project.name"""% INCLUDE_BUNNY,
    query_name = 'q::note_sidebar._projects'
)

PROJECTS = []

for p in _projects:
	PROJECTS.append([p['code'],
	                 qicons.getProjectIcon('project_type', p['project_type'])])


from qshot.qt import QtCore, QtGui
def tr(x, text, *xxx):
	return text
utf8 = unicode
utf = unicode
_fromUtf8 = unicode


class SideBarUi(sidebar.SideBarGui, ui.Ui_Form):

##	def __init__(self, parent):
##		self._parent = parent
##		self.boxes = {}

	def parent(self):
		return self.DADDY

	def buildSidebar(self):
		self.setupUi(self)
		self.DADDY.setObjectName(self.DADDY._WIDGETNAMEX) # hack

		from qshot.qt.widgets.separator import Separator
##		layout = QtGui.QVBoxLayout(self)
##		self = self
##		self.mainLayout.insertLayout(0, layout)

		self.pushButton_type_todo.setIcon(qicons.qshot.todo.getQIcon())
		self.pushButton_type_sticky.setIcon(qicons.qshot.sticky.getQIcon())
		self.pushButton_type_info.setIcon(qicons.qshot.info.getQIcon())

		def emit(*x):
			self.sidebar_filters_changed.emit()
		for butt in (self.button_inBox, self.button_sentNotes, self.button_allNotes,
		             self.checkBox_showClosedNotes, self.checkBox_activeProjectsOnly,
		             self.pushButton_type_todo, self.pushButton_type_sticky, self.pushButton_type_info):
			butt.clicked.connect(lambda: self.DADDY.sidebar_filters_changed.emit())

		self.projectMenuButton.changed.connect(emit)
		self.clearProjectButton.clicked.connect(self.projectMenuButton.clearProject)

		for lineEdit in (self.f_subject, self.f_author,
		                 self.f_link_code, self.f_step):
			lineEdit.funkyTextEditDone.connect(
			    lambda x: self.DADDY.sidebar_filters_changed.emit())
			##if CONFIG.debug2.text_search_delay:
			##	lineEdit.setDelay(1)
			##	lineEdit.textEditedDelayed.connect(
			##	    lambda x: self.DADDY.sidebar_filters_changed.emit())


class SideBar(sidebar.SideBar):
	_guiClass = SideBarUi
	page_type = 'Task'
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.SideBar(Shot)')

	def _boxConfig2018(self):
		return {}

	def getSidebarFilters(self, caller='?'):
		filters = self.get_standard_filters(caller)
		if filters.get('custom_search_filter', None):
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
		    c.sidebar_textSearch:     self.SEARCH_FIELD_UGLY_HACK.text(),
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
		}
		return filters

	def appPrefs_sidebarGetState(self, *args, **kwargs): # SideBar
		return


if __name__ == '__main__':
	PEKKA = True
	sidebar._demo(SideBar, qshot.sdict(**{'projectname': 'kutoppen',
	                                      'project': {'code':'kutoppen','id':999,
	                                                  'technique':'3d'},
	                                      'name':'kutoppen',
	                                      'page_type':'Note'}))