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
import datetime as dt

import qshot
from qshot.api import project as api_project
from qshot.api.project import validate
from qshot.apps.qproject.app import ProjectApp
from qshot.qt import QtCore, QtGui, QtWidgets as QtWdg, Qt # type: ignore
from qshot.qt import QtCore as qc, QtGui as qg, QtWidgets as qw, Qt # type: ignore

from qshot.gui.form import entity_form
from qshot.gui.widgets import value_widgets2
from qshot.qt.window import FunkyDialog
from qshot.qt import style
from qshot.qt.spyder import icon_manager as ima
from qshot import icons2 as qicons
from qshot.sql.schema import SCHEMA
from qshot.gui.widgets import value_widgets2
from qshot.gui.widgets import combo2
import qshot.qt.qthelpers as qth
from qshot.lib.helpers import str_safe

if qshot.TYPE_CHECKING:
	from typing import Any

class CreateProjectWidget(entity_form.FormWidget):
	"""
	GUI widget for creating projects.
	"""

	createdProject = QtCore.Signal(object)
	editedProject = QtCore.Signal(object)

	def __init__(self, parent, app, build=True, mode='',  **kwargs):
		# type: (QtGui.QWidget, ProjectApp, bool, str, Any) -> None
		qg.QFrame.__init__(self, parent)
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__

		self.app = app # type: ProjectApp
		self.createMode = mode=='create'
		self.editMode = mode=='edit'

		self.entity_type = 'Project'
		self._widgets = {}
		self._popupMessageWidget = None
		self._loadingForm = False
		self._schema = SCHEMA.get(self.entity_type)
		self._initialValues = None
		self._editedCode = False
		self._thumbnailPath = ''

		# Build the widget if specified
		if build:
			self.build()

		# Disable if unknown user
		if qshot.LoggedInUser._userdata['code'] == 'unknown_user':
			self.setDisabled(True)

	def setProject(self, data):
		# type: (dict) -> None
		self._initialValues = data
		if self.createMode:
			raise Exception('Cannot set project when in create mode')
		self.populate(data)

	def save(self):
		"""Save the form data and notify the user."""
		data = self._getFormWidgetValues(
			force = self.createMode,  # Retrieve all values, ignoring any comparisons to self._initialValues
			changed = self.editMode # Only get values that differ from self._initialValues
		)
		if self.editMode:
			data['id'] = self.ui.w_id.value()
			if not data['id']:
				QtGui.QMessageBox.critical(
					self, 'Oh no, this has wrongness', 'Qshot database id missing.'
				)
			self.app.update(data)
			self._initialValues.update(data)
			#QtGui.QMessageBox.information(self, 'Happy Happy', 'Updated Project')
			self.showPopupMessage('Updated project')
			self.editedProject.emit(data)
			self.highlightChanged(None)
		else:
			project = self.app.save(data)
			QtGui.QMessageBox.information(
				self, 'PartyTime',
				('Created Project.\nYou may need to restart Qshot before it '
				 'shows up in menus and stuff like that.')
			)

			self.ui.buttonBox.setEnabled(False)
			self.ui.w_id.setValue(project['id'])
			self.setMode('edit')
			if self.createMode:
				if 0:
					# the createdProject signal is picked up by...
					from qshot.gui.main import CreateEntityDialogs
					CreateEntityDialogs.entitiesCreated
			self.createdProject.emit(project)
			qth.setValue(self.ui.w_id, project['id'])
			self.setMode('edit')
			self._initialValues = project

	def build(self, *x):
		"""Constructs the GUI layout and initializes components."""
		from qshot.entities.project.form.ui import create_project_form_ui # avoid circular import

		# Most of the widgets used in the form are instances of widgets from
		# qshot.gui.widgets.value_widgets2. These are auto populated using lots
		# of dark voodoo., based on various custom properties that are set in
		# the ui file
		if 0:
			# ide navigation helpers
			from qshot.gui.form.form_widgets import FormLineEdit, DoubleSpinBox, FormComboBox, FormCompletionTextEdit # type: ignore
			from qshot.gui.widgets.value_widgets2 import ValueWidgetBase, SmartLineEdit # type: ignore
			ValueWidgetBase._settersAndGettersFactory
			ValueWidgetBase._getVoodooProperties

		self.mainLayout = qw.QHBoxLayout(self)
		self.widget = qw.QWidget(self)
		self.mainLayout.addWidget(self.widget)
		self.ui = create_project_form_ui.Ui_Form()
		self.gui = self.ui
		self.ui.setupUi(self.widget)
		self.widget.setLayout(self.ui.verticalLayout_3)

		self._setWidgetProperties()
		self._connectWidgets()

		self.ui.w_name.textChanged.connect(self._autoSetCode)
		self.ui.w_code.textChanged.connect(self._codeChanged)
		self.ui.w_brand.textChanged.connect(self._autoSetPaths)

		self.ui.w_year.currentIndexChanged.connect(self._autoSetPaths)
		self.ui.w_project_type.currentIndexChanged.connect(self._autoSetPaths)

		self.ui.randomButton.clicked.connect(self.fillRandom)
		self.ui.clearButton.clicked.connect(self.clear)
		self.ui.defaultsButton.clicked.connect(self.setDefaults)
		self.ui.resetButton.clicked.connect(self.revert)

		self.ui.buttonBox.accepted.connect(self.save)
		self.ui.thumbnailButton.receivedDrop.connect(self.droppedThumbnail)

		if hasattr(self.ui, 'messageBox'):
			self.gui.messageBox.hide()
		if os.name != 'nt':
			self.ui.thumbnailButton.setText("Drop thumbnail here\n(Doesn't work on Mac yet, sorry)")
			self.ui.thumbnailButton.setDisabled(True)

		self._validationIcons = {
			k.replace('valid_', ''): wdg
			for k, wdg in self.gui.__dict__.items()
			if k.startswith('valid_')
		}

		self.gui.warnCode.hide()
		self.ui.plainTextEdit.hide()

		self.ui.modeCreate.setChecked(self.createMode)
		self.ui.modeEdit.setChecked(self.editMode)
		self.ui.modeCreate.clicked.connect(lambda: self.setMode('create'))
		self.ui.modeEdit.clicked.connect(lambda: self.setMode('edit'))

		self.setMode('create' if self.createMode else 'edit')

		self.ui.w_tag_str.setCompleter(loaderArgs={
			'column': 'tag_str',
			'entity_type': 'Project',
			'project_id': None
		})

	def setMode(self, mode):
		# type: (str) -> None
		self.editMode = mode=='edit'
		self.createMode = mode=='create'

		if mode=='edit' or not qshot.DEBUGMODE:
			self.ui.randomButton.hide()

		qth.setValue(self.ui.modeEdit, mode=='edit', blockSignals=True)
		qth.setValue(self.ui.modeCreate, mode=='create', blockSignals=True)

		self.ui.defaultsButton.setVisible(mode=='create')
		self.ui.clearButton.setVisible(mode=='create')
		self.ui.resetButton.setVisible(mode=='edit')
		self.ui.randomButton.setVisible(mode=='create')
		self.ui.toolBox.setEnabled(mode=='edit')

	def _setWidgetProperties(self):
		"""Set properties for the UI widgets."""
		for w in self.ui.__dict__.values():
			if hasattr(w, '_finishBuild'):
				w._finishBuild()
				w._settersAndGettersFactory()

	@property
	def widgets(self):
		"""
		Get all the widgets in the ui file that we intend to populate with data.
		These are identified by having objectNames that start with 'w_'
		"""
		self._widgets.clear()
		for name, widget in self.ui.__dict__.items():
			if hasattr(widget, '_column'):
				self._widgets[widget._column] = widget
				if name.startswith('w_'):
					if name[2:] != widget._column:
						qshot._BREAKPOINT
			elif name.startswith('w_'):
				self._widgets[name[2:]] = widget
		return self._widgets

	@property
	def labels(self):
		labels = {}
		for name, widget in self.ui.__dict__.items():
			if name.startswith('l_'):
				labels[name[2:]] = widget
		return labels

	def _connectWidgets(self):
		"""
		* Adapted from messy ugly ``ShotDetails`` - trying to clean up this damn mess
		* Adapted from slightly messy ugly ``FormWidget._connectWidgetsToSave`` - trying to make it real nice now
		"""
		# Very similar
		#   qshot.gui.form.entity_form.FormWidget._connectWidgetsToSave

		for name, widget in self.widgets.items():
			if hasattr(widget, 'isReadOnly') and widget.isReadOnly():
				continue

			if isinstance(widget, (combo2.FunkyComboBox, value_widgets2.SmartLineEdit)):
				# The ComboBox custom widgets emits signals for changes to lineEdit as well.
				# Use this for all editable combos
				widget.formValueChanged.connect(lambda *x: self.formChanged(widget))
			elif isinstance(widget, QtGui.QComboBox):
				widget.currentIndexChanged.connect(lambda *x: self.formChanged(widget))

		self.ui.w_has_server_folder.clicked.connect(
			lambda *x: self.formChanged(self.ui.w_has_server_folder)
		)
		self.ui.w_tb.valueChanged.connect(
			lambda *x: self.formChanged(self.ui.w_has_server_folder)
		)

	def _getFormWidgetValues(self, changed=False, changedDetailed=False,
							 force=False, schemaShitOnly=False, secret=''):
		args = {k: v for k, v in locals().copy().items() if k!='self'}
		# [k for k in self.values(force=True, schemaShitOnly=False) if k not in self.values(force=True, schemaShitOnly=True)]
		return self.values(**args)

	def formChanged(self, widget):
		"""Callback when form values change. Calls `validate()`"""
		if QtGui.QApplication.instance().signalsBlocked() or widget.signalsBlocked():
			return
		values = self._getFormWidgetValues(force=True)

		if values:
			self.validate(values)
		if self.editMode:
			changedValues = self._getFormWidgetValues(changed=True)
			import pprint
			pprint.pprint(changedValues)
			self.highlightChanged(changedValues)

	def _autoSetCode(self, name): # move up
		"""
		If code hasn't been edited by user, auto-generate and set it
		based on the entered project name."""
		if not self._editedCode and self.createMode:
			import qshot.qt.qthelpers as qth

			if not self._getFormWidgetValues('code'):
				qth.setValue2(self.ui.w_code, self.app._get_code(name))
				self._autoSetPaths()

	def _codeChanged(self, code): # move up
		"""Stops code from auto updating once user edits it manually."""
		if not code:
			self._editedCode = False
		else:
			self._editedCode = True
		self._autoSetPaths()

	def _autoSetPaths(self, *x): # move up
		"""Automatically generate and set project path fields."""
		projectdir = self.app._get_projectdir(
		    unc=False, **self._getFormWidgetValues(force=True)
		)
		uncpath = self.app._get_projectdir(
		    unc=True, **self._getFormWidgetValues(force=True)
		)
		qth.setValue2(self.ui.w_path_root, projectdir)
		qth.setValue2(self.ui.w_path_unc, uncpath)

	#validate = lambda slf, *x, **xx: slf.validate(*x, **xx)
	def validate(self, values): # move up
		"""Validate the form data, normally using `qshot.api.project.validate`."""
		validated = self.app.validate(
			values, mode='edit' if self.editMode else 'create'
		)
		self._clearValidationMessages()
		for column, messages in validated.errors.items():
			self._validationIcons[column].setError('\n'.join(messages))

		if self.createMode:
			name_check_warnings = []
			names = (
				self.app.check_similar_names(name=values['name']) if values['name'] else ''
			)

			# Show warnings if there are similarly named projects
			if names:
				name_check_warnings.append(
					'Found %i project%s with similar names: %s'
					% (len(names), 's' if len(names) > 1 else '', ', '.join(names))
				)

			if values['code'] and values['code'] != values['name']:
				codes = self.app.check_similar_names(code=values['code'])
				if codes:
					# names_compare_to_codes = [self.app._get_code(name) for name in names]
					# codes = [x for x in codes if x not in names_compare_to_codes]
					if codes:
						name_check_warnings.append(
							'Found %i project%s with similar codes: %s'
							% (len(codes), 's' if len(codes) > 1 else '', ', '.join(codes))
						)
			if name_check_warnings:
				validated.text += (
					'\n\nSIMILAR NAMES:\n' if validated.text else 'SIMILAR NAMES:\n'
				)
				validated.text += '\n'.join(name_check_warnings)

		# Set text in dialog
		if validated.text:
			self.ui.plainTextEdit.show()
			self.ui.plainTextEdit.setPlainText(validated.text)
		else:
			self.ui.plainTextEdit.hide()

		if self.createMode:
			self.ui.buttonBox.setEnabled(validated.valid or False)
		else:
			# Allow saving when editing existing projects even if validation has failed
			self.ui.buttonBox.setEnabled(True)

		if self.createMode:
			if values['code'] and values['code'] != values['name']:
				codes = self.app.check_similar_names(code=values['code'])
			else:
				codes = ''
			self._setCodeWarnings(validated)

	def _setCodeWarnings(self, validated):
		if 'Code contains illegal characters.' in validated.errors.get('code', []):
			self.gui.warnCode.show()
			self.gui.warnCodeChars.show()
			self.gui.warnDupeCode.hide()
		elif 'Code is already used by another project.' in validated.errors.get('code', []):
			self.gui.warnCode.show()
			self.gui.warnCodeChars.hide()
			self.gui.warnDupeCode.show()
		else:
			self.gui.warnCode.hide()
			self.gui.warnCodeChars.hide()
			self.gui.warnDupeCode.hide()

	def _clearValidationMessages(self):
		self.gui.warnCode.hide()
		for k, v in self.gui.__dict__.items():
			if k.startswith('valid_'):
				v.clear()

	def droppedThumbnail(self, filepath):
		self._thumbnailPath = filepath
		self.ui.thumbnailButton.setImage(filepath)
		self.ui.thumbnailButton.setText('')
		self.ui.thumbnailButton.setFlat(True)

	def revert(self):
		if self.editMode:
			self.populate(self._initialValues)
			self.highlightChanged()

	def setDefaults(self):
		with qshot.qt.BlockAppSignals():
			qth.setValue(self.ui.w_department, 'Xtnd')
			qth.setValue(self.ui.w_year, str(dt.date.today().year))
			qth.setValue(self.ui.w_project_type, 'Commercial')
			qth.setValue(self.ui.w_technique, '3d')
			qth.setValue(self.ui.w_status, 'Pitch')
			qth.setValue(self.ui.w_resolution, '1920x1080')
			qth.setValue(self.ui.w_fps, '25')
		self.validate(self._getFormWidgetValues(force=True))

	def fillRandom(self):
		print('-'*100)
		from random import randint
		from qshot.lib.helpers import lorem_ipsum, str_safe
		name = lorem_ipsum(count=2)
		with qshot.qt.BlockAppSignals():
			self.ui.w_name.setValue(name)
			self.ui.w_code.setValue(str_safe(name).lower())
			self.ui.w_brand.setValue(lorem_ipsum(count=1, start='', capitalize=True))

			for w in self.ui.__dict__.values(): # type: QtGui.QComboBox
				if isinstance(w, QtGui.QComboBox):
					w = w # type: QtGui.QComboBox # type: ignore
					#idx = randint(1, w.model().rowCount())
					#print(w.objectName(), w.model().rowCount(), idx)
					w.setCurrentIndex(randint(1, w.model().rowCount()-1))
		values = self._getFormWidgetValues(force=True)
		self.validate(values)

	def highlightChanged(self, values=None):
		values = values or self._getFormWidgetValues(changed=True)
		for name, label in self.labels.items():
			if name in values:
				label.setStyleSheet('color: yellow')
			else:
				label.setStyleSheet('')



class CreateProjectDialog(FunkyDialog):
	def __init__(self, parent, app, mode):
		super(CreateProjectDialog, self).__init__(parent, app)
		if not mode:
			raise qshot.ArgumentError('Must specify mode - create or edit')
		self.createMode = mode=='create'
		self.editMode = mode=='edit'

		self.buildWindow()
		self.setMinimumHeight(750)

	def buildWindow(self):
		self.widget = CreateProjectWidget(
			self.parent(),
			self.app,
			mode = 'create' if self.createMode else 'edit'
		)
		# self.widget.resize(750, 750)
		self.mainLayout = QtGui.QHBoxLayout(self)
		self.mainLayout.addWidget(self.widget)
		self.setLayout(self.mainLayout)
		self.widget.ui.buttonBox.rejected.connect(self.close)

	def setProject(self, data):
		if self.createMode:
			raise Exception('Cannot set project when in create mode')
		self.widget.populate(data)


class MegaProjectDialog(FunkyDialog):
	def __init__(self, parent, app, mode):
		super(MegaProjectDialog, self).__init__(parent, app)
		if not mode:
			raise qshot.ArgumentError('Must specify mode - create or edit')
		self.createMode = mode=='create'
		self.editMode = mode=='edit'

		self.projectForm = CreateProjectWidget(
			self.parent(),
			self.app,
			mode = 'create' if self.createMode else 'edit'
		)
		self.projectForm.createdProject.connect(
		    lambda prj: self._createdProject(prj)
		)
		self.mainLayout = QtGui.QHBoxLayout(self)

		self.widget = QtGui.QTabWidget(self)
		self.widget.addTab(self.projectForm, ' Create Project ')
		self.widget.addTab(QtGui.QPushButton(), ' Assign Users ')

		#from qshot.gui.pages.tabs.tabwidget import LazyWidget
		#self.createTaskGroupsTab = LazyWidget(
		#    self, self._addCreateTaskGroupForm, ' Add Activities '
		#)
		#self.editTaskGroupsTab = LazyWidget(
		#    self, self._addTaskGroupPage, ' Edit Activities '
		#)

		self.createTaskGroupsTab = self._addCreateTaskGroupForm()
		self.editTaskGroupsTab = self._addTaskGroupPage()

		self.widget.addTab(self.createTaskGroupsTab, ' Add Activities ')
		self.widget.addTab(self.editTaskGroupsTab.widget, ' Edit Activities ')
		self.mainLayout.addWidget(self.widget)

		self.setLayout(self.mainLayout)
		self.projectForm.ui.buttonBox.rejected.connect(self.close)

	def setProject(self, project, updateForm=True):
		if self.createMode:
			raise Exception('Cannot set project when in create mode')
		if updateForm:
			self.projectForm.populate(project)

		#if self.createTaskGroupsTab.content:
		self.updateCreateTaskGroupForm(project)
		self.updateTaskGroupPage(project)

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

	def _addCreateTaskGroupForm(self, *x):
		from qshot.apps.qclock.gui.create_activity_panel.create_activity_panel import CreateActivityApp
		from qshot.apps.qclock.gui.create_activity_panel.gui import ActivityDialog

		app = CreateActivityApp(parent_app=self.app, running_gui=True)
		dialog = ActivityDialog(self, app)
		#dialog.resize(1000, 900)
		app.window = dialog # type: ActivityDialog # type: ignore

		app.set_context()
		dialog._restoreListSelections()


		return dialog

	def updateCreateTaskGroupForm(self, project):
		self.createTaskGroupsTab.projectButton.setProject(project)

	def _addTaskGroupPage(self):
		from qshot.apps.qproject.gui.pages.taskgroup import taskgroup_page
		from qshot.config.projects import default_projects

		self.taskgroupPage = taskgroup_page.ProjectPage_TaskGroupTab(
			self,
			self.app,
			default_projects['NO_PROJECT'],
			objectName2018 = 'ProjectForm/TaskGroup',
			has_sidebar = False,
			has_subtabs = False,
			has_right_sidebar = False
		)
		self.taskgroupPage.buildPage()

		#icon = QtGui.QIcon()
		#icon.addPixmap(QtGui.QPixmap(":/entities/Project"))
		#self.widget.addTab(self.taskgroupPage.widget, icon, ' Activities ')
		return self.taskgroupPage

	def updateTaskGroupPage(self, project):
		conditionHack = {
			'conditions': {
				'conditions': [{
						'_hello': u'dfwpfouwhfeu',
						'conditions': [['project_id', 'is', project['id']]],
						'operator': 'all',
					}]
			}
		}
		self.taskgroupPage.project = project
		self.taskgroupPage._on_sidebar_filters_changed(
			caller='ProjectForm.loadForm', filters=conditionHack
		)


class ValidationMessage(QtGui.QPushButton):
	def setError(self, message):
		self.setIcon(ima.icon2('fa.warning', color=QtGui.QColor('yellow')))
		self.setToolTip(message)
		self.setStatusTip(message)

	def setWarning(self, message):
		self.setIcon(ima.icon2('fa.warning', color=QtGui.QColor('yellow')))
		self.setToolTip(message)
		self.setStatusTip(message)

	def clear(self):
		self.setIcon(qicons.gui.transparent.QIcon)
		self.setToolTip('')
		self.setStatusTip('')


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


##class Ui_Form(Ui_Form):
##	def setupUi(self, Form):
##		super(Ui_Form, self).setupUi(Form)
##
##		# trying something out:
##		from qshot.qt.qthelpers import reprWidget
##		for name, widget in self.__dict__.items():
##			if hasattr(widget, 'objectName'):
##				# this doesnt seem to work:
##				widget.__repr__ = reprWidget #lambda w=widget: reprWidget(w)
##				widget.__str__ = lambda w=widget: reprWidget(w)





"""
class _ProjectForm(entity_form.Form):

	def buildForm(self, parent):
		pass
	def parent(self):
		pass
	def objectName(self):
		pass
	def loadForm(self, rows, **xx):
		pass
	def clearForm(self):
		pass
	def saveForm(self, values=None):
		pass
	# show isVisible width height objectName content
	def populateWidgets(self):
		pass
	def droppedThumbnail(self, widget, filepath):
		pass
"""
