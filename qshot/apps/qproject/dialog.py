# ------------------------------------------------------------------------------
if __name__ == '__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import os, imp

	startdir = os.path.dirname(__file__)
	if not startdir or ('/' not in startdir and '\\' not in startdir):
		startdir = os.path.abspath('.')
	else:
		startdir = os.path.dirname(startdir)

	while os.path.basename(startdir) != 'qshot':
		startdir = os.path.dirname(startdir)
	imp.load_module('startup', *imp.find_module('startup', [startdir])).startup()
	del startdir, imp

	import sys
	sys.argv.append('-testdb')

import os

import qshot
from qshot.apps.qproject.app import ProjectApp
from qshot.qt import QtCore, QtGui, QtWidgets as QtWdg, Qt # type: ignore
from qshot.qt import QtCore as qc, QtGui as qg, QtWidgets as qw, Qt # type: ignore
from qshot.qt.window import FunkyDialog
from qshot.qt import style
from qshot.qt.spyder import icon_manager as ima
from qshot import icons2 as qicons
import qshot.qt.qtwidgets2 as qtw
from qshot.entities.project.form.create_project_form import CreateProjectWidget

if qshot.TYPE_CHECKING:
	from typing import Any


class MegaProjectDialog(FunkyDialog):
	createdProject = QtCore.Signal(object)
	editedProject = QtCore.Signal(object)

	def __init__(self, parent, app, mode):
		super(MegaProjectDialog, self).__init__(parent, app)
		if not mode:
			raise qshot.ArgumentError('Must specify mode - create or edit')
		self.createMode = mode in ('create', 'duplicate')
		self.editMode = mode=='edit'
		app._connect_child(self)

		self.projectForm = CreateProjectWidget(
			self.parent(), self.app, mode=mode
		)
		self.projectForm.createdProject.connect(self.createdProject)
		self.projectForm.editedProject.connect(self.editedProject)

		#self.projectForm.createdProject.connect(
		#    lambda prj: self._createdProject(prj)
		#)
##		self.positions = Positions(self, self.app)
		self.createTaskGroups = CreateTaskGroups(self, self.app)
		self.editTaskGroups = EditTaskGroups(self, self.app)

		self.mainLayout = QtGui.QHBoxLayout(self)
		self.widget = QtGui.QTabWidget(self)

		self.widget.addTab(self.projectForm, ' Create Project ')
##		self.widget.addTab(self.positions.widget, ' Assign Users ')
		self.widget.addTab(self.createTaskGroups, ' Add Activities ')
		self.widget.addTab(self.editTaskGroups.widget, ' Edit Activities ')
		self.mainLayout.addWidget(self.widget)

		self.setLayout(self.mainLayout)
		self.projectForm.ui.buttonBox.rejected.connect(self.close)

		#from qshot.gui.pages.tabs.tabwidget import LazyWidget
		#self.createTaskGroups = LazyWidget( self, self._addCreateTaskGroupForm, ' Add Activities ')

	def contextChanged(self, context):
		self.editMode = True
		self.createMode = False
		self.setProject(context.project, setEditMode=True)

	def setProject(self, project, updateForm=False, setEditMode=False):
		if self.createMode and not setEditMode:
			# need this when duplicating project, deal with later:
			if 0:
				raise Exception('Cannot set project when in create mode')
		if updateForm:
			self.projectForm.populate(project)

		self.createTaskGroups.setProject(project)
		self.editTaskGroups.setProject(project)
		self.editTaskGroups.refresh() # force correct load, fix later

		if setEditMode:
			self.editMode = True
			self.createMode = False

	def _createdProject(self, project):
		self.editMode = True
		self.createMode = False
		self.setProject(project, updateForm=False)

	def _addProjectForm(self):
		return CreateProjectWidget(
			self.parent(),
			self.app,
			mode = 'create' if self.createMode else 'edit'
		)


class CreateTaskGroups(QtGui.QWidget):
	def __init__(self, parent, app):
		super(CreateTaskGroups, self).__init__(parent)
		from qshot.apps.qclock.gui.create_activity_panel.create_activity_panel import CreateActivityApp
		from qshot.apps.qclock.gui.create_activity_panel.gui import CreateActivityDialog

		self.app = CreateActivityApp(parent_app=app, running_gui=True)
		self.widget = CreateActivityDialog(parent, self.app)
		self.app.window = self.widget

		with qtw.VBoxLayout(self) as lay:
			self.setLayout(lay)
			self.projectNotSavedWarning = QtGui.QLabel('Project must be saved before you can add activities')
			lay.addWidget(self.projectNotSavedWarning)
			lay.addWidget(self.widget)

		self.app.set_context()
		self.widget._restoreListSelections()
		self.widget.setDisabled(True)

	def setProject(self, project):
		if 0:
			from qshot.apps.qclock.gui.create_activity_panel.create_activity_panel import CreateActivityApp
			CreateActivityApp.refresh_context
			self.app.refresh_context
		self.projectNotSavedWarning.hide()
		self.widget.setEnabled(True)
		self.widget.projectButton.setProject(project)


class EditTaskGroups(QtGui.QWidget):
	def __init__(self, parent, app):
		super(EditTaskGroups, self).__init__(parent)
		from qshot.apps.qproject.gui.pages.taskgroup import taskgroup_page
		from qshot.config.projects import default_projects

		self.page = taskgroup_page.ProjectPage_TaskGroupTab(
			parent, app,
			default_projects['NO_PROJECT'],
			objectName2018 = 'ProjectForm/TaskGroup',
			has_sidebar = False,
			has_subtabs = False,
			has_right_sidebar = False
		)
		self.page.buildPage()
		self.widget = self.page.widget
		self.widget.setDisabled(True)
		self.page.toolBar.addActivityButton.hide()

	def setProject(self, project):
		self.widget.setEnabled(True)
		conditionHack = {
			'conditions': {
				'conditions': [{
					'_hello': u'dfwpfouwhfeu',
					'conditions': [['project_id', 'is', project['id']]],
					'operator': 'all',
				}]
			}
		}
		self.page.project = project
		self.page._on_sidebar_filters_changed(
			caller='ProjectForm.loadForm', filters=conditionHack
		)

	def refresh(self):
		self.page.reloadGridFromPage()


class Positions(QtGui.QWidget):
	def __init__(self, parent, app):
		super(Positions, self).__init__(parent)
		from qshot.apps.qproject.gui.pages.position import position_page
		from qshot.config.projects import default_projects

		self.page = position_page.Page(
			parent, app,
			default_projects['NO_PROJECT'],
			objectName2018 = 'ProjectForm/Position',
			has_sidebar = False,
			has_subtabs = False,
			has_right_sidebar = False,
			side_tabs = []
		)
		self.page.buildPage()
		self.page.reloadGridFromPage()
		self.widget = self.page.widget


def dialog_factory(parent = None,
				   mode = '',
				   project = None, # type: qshot.api.ProjectEntity | dict | int | str | None
				   splashscreen = True,
				   attach_errorlogger = False, #'dev' not in __file__.lower(),
				   report_exceptions = False, #'dev' not in __file__.lower(),
				   exec_ = True,
				   show = True,
				   add_debug_hotkeys = False,
				   copy_from_project = None
				   ):
	# type: (...) -> tuple[ProjectApp, MegaProjectDialog]
	if not mode:
		raise qshot.ArgumentError('Must specify mode - create or edit')
	if not parent:
		qapp = qw.QApplication.instance() or qw.QApplication([])

	app = ProjectApp(
		report_exceptions = report_exceptions,
		attach_errorlogger = attach_errorlogger,
		running_gui = True
	)
	if not parent:
		style.applyQshotStyle()

	window = MegaProjectDialog(parent, app, mode=mode)
	window.app = app
	app.window = window
	window.setWindowTitle('Create Project')
	window.setWindowIcon(qicons.shotgun.Project.QIcon)
	#window.resize(750, 800)

	if add_debug_hotkeys:
		from qshot.lib.qdebug.widgets import make_debug_hotkeys
		make_debug_hotkeys(window)

	if project:
		window.widget.setProject(project)
	if show:
		window.show()

	if not parent and exec_:
		qapp.exec_() # type: ignore

	return app, window


if __name__=='__main__':
	app, dialog = dialog_factory(mode='create', add_debug_hotkeys='dev' in __file__.lower())