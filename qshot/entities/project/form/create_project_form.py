from qshot.qsix import reload

import re
import qshot
from qshot import api
from qshot.api import project as api_project
from qshot.qt import QtCore, QtGui, QtWidgets as QtWdg, Qt # type: ignore
from qshot.qt import QtCore as qc, QtGui as qg, QtWidgets as qw, Qt # type: ignore

from qshot.gui.form import entity_form
from qshot.gui.form import form_widgets
from qshot.gui.widgets import value_widgets2
from qshot.entities.project.form.ui import create_project_form_ui
from qshot.qt.window import FunkyDialog
from qshot.apps.qclock import app_core
from qshot.qt import style
from qshot import icons2 as qicons
from qshot.sql.schema import SCHEMA
from qshot.gui.form import form_widgets
from qshot.gui.widgets import value_widgets2
from qshot.gui.widgets import combo2
import qshot.qt.widgets.auto_resizing_text_edit as auto_resizing_text_edit
from qshot.qt.widgets.lineEdit2 import FunkyLineEdit
import qshot.qt.qthelpers as qth

from qshot.lib.helpers import str_safe


class CreateProjectApp(app_core.App):
	"""
	Handles the core functionalities for creating a project.
	"""

	def validate(self, values):
		"""Validates the project values using `qshot.api.project.validate`"""
		return api_project._validate_project(values)

	def _get_code(self, name):
		"""Generates a code for the project based on the name."""
		return str_safe(name).lower()

	def _get_projectdir(self, project_type='', brand='', year=None, code='', unc=False, **swallow):
		"""
		Generates the directory path for the project based on various criteria.
		"""

		# Define the directory template based on project type
		if project_type in ('Feature Film', 'Short Film'):
			template = (
			    '//storage.qvisten.no/film/{code}/feature'
			    if unc
			    else 'N:/{code}/feature'
			)
		else:
			template = (
			    '//storage.qvisten.no/reklamefilm/{brand}/{year}_{code}'
			    if unc
			    else 'Q:/{brand}/{year}_{code}'
			)

		# Return the formatted directory path
		return template.format(
		    project_type=project_type or '{project_type}',
		    brand=str_safe(brand).lower() if brand else '{brand}',
		    year=year or '{year}',
		    code=code or '{code}',
		)

	def save(self, data):
		"""Creates a new project."""
		from qshot.api.project import create_project
		if self.window:
			try:
				project = create_project(**data)
			except Exception as err:

				from qshot.lib.qdebug.widgets import showTracebackDialog
				dlg = showTracebackDialog(self.window, err, exec_=True)
		else:
			project = create_project(**data)

		return project


class CreateProjectWidget(entity_form.FormWidget):
	"""
	GUI widget for creating projects.
	"""

	createdProject = QtCore.Signal(object)

	def __init__(self, parent, app, build=True, **kwargs):
		qg.QFrame.__init__(self, parent)
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__

		self.app = app # type: CreateProjectApp

		self._widgets = {}
		self._popupMessageWidget = None
		self._loadingForm = False
		self.entity_type = 'Project'
		self.schema = SCHEMA.get(self.entity_type)
		self._initialValues = None
		self._editedCode = False

		# Build the widget if specified
		if build:
			self.build()

		# Disable if unknown user
		if qshot.LoggedInUser._userdata['code'] == 'unknown_user':
			self.setDisabled(True)

	def build(self, *x):
		"""Constructs the GUI layout and initializes components."""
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
		self.ui.buttonBox.accepted.connect(self.save)

		if hasattr(self.ui, 'messageBox'):
			self.gui.messageBox.hide()
##		for w in self.ui.__dict__.values():
##			if isinstance(w, AutoResizingTextEdit):
##				w.setMaximumHeight(100)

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
				widget.formValueChanged.connect(lambda *x: self.formChanged())
			elif isinstance(widget, QtGui.QComboBox):
				widget.currentIndexChanged.connect(lambda *x: self.formChanged())

	def formChanged(self, *x):
		"""Callback when form values change. Calls `validate()`"""
		values = self._getFormWidgetValues(force=True)
		if values:
			self.validate(values)

	def _autoSetCode(self, name):
		"""If code hasn't been edited by user, auto-generate and set it based on the entered project name."""
		if not self._editedCode:
			import qshot.qt.qthelpers as qth
			if not self._getFormWidgetValues('code'):
				qth.setValue2(self.ui.w_code, self.app._get_code(name))
				self._autoSetPaths()

	def _codeChanged(self, code):
		"""Stops code from auto updating once user edits it manually."""
		if not code:
			self._editedCode = False
		else:
			self._editedCode = True
		self._autoSetPaths()

	def _autoSetPaths(self, *x):
		"""Automatically generate and set project path fields."""
		projectdir = self.app._get_projectdir(
		    unc=False, **self._getFormWidgetValues(force=True)
		)
		uncpath = self.app._get_projectdir(
		    unc=True, **self._getFormWidgetValues(force=True)
		)
		qth.setValue2(self.ui.w_path_root, projectdir)
		qth.setValue2(self.ui.w_path_unc, uncpath)

	def validate(self, values):
		"""Validate the form data, normally using `qshot.api.project.validate`."""
		validated = self.app.validate(values)
		if validated['text']:
			self.ui.plainTextEdit.setPlainText(validated['text'])
		self.ui.buttonBox.setEnabled(validated['valid'])

	def save(self):
		"""Save the form data and notify the user."""
		data = self._getFormWidgetValues(force=True)
		project = self.app.save(data)
		QtGui.QMessageBox.information(
			self, 'Happy',
			('Created Project.\nYou may need to restart Qshot before it '
			 'shows up in menus and stuff like that.')
		)
		self.ui.buttonBox.setEnabled(False)
		self.createdProject.emit(project)


class CreateProjectDialog(FunkyDialog):

	def __init__(self, parent, app):
		super(CreateProjectDialog, self).__init__(parent, app)
		self.buildWindow()
		self.setMinimumHeight(750)

	def buildWindow(self):
		self.widget = CreateProjectWidget(self.parent(), self.app)
		#self.widget.resize(750, 750)
		self.mainLayout = QtGui.QHBoxLayout(self)
		self.mainLayout.addWidget(self.widget)
		self.setLayout(self.mainLayout)
		self.widget.ui.buttonBox.rejected.connect(self.close)

def dialog_factory(parent = None,
				   user  = None, # type: qshot.api.UserEntity | dict | int | str | None
				   date  = None, # type: dt.datetime | None
				   week  = None, # type: int | None
				   filters = None,
				   splashscreen = True,
				   attach_errorlogger = False, #'dev' not in __file__.lower(),
				   report_exceptions = False, #'dev' not in __file__.lower(),
				   exec_ = True,
				   show = True
				   ):
	if not parent:
		qapp = qw.QApplication.instance() or qw.QApplication([])

	#args = _argparser().parse_args().__dict__ # experimental
	#args.update({'user': user, 'date': date, 'week': week})

	app = CreateProjectApp(
		report_exceptions=report_exceptions,
		attach_errorlogger=attach_errorlogger,
		running_gui=True
	)
	if not parent:
		style.applyQshotStyle()

	window = CreateProjectDialog(parent, app)
	window.app = app
	app.window = window
	window.setWindowTitle('Create Project')
	window.setWindowIcon(qicons.shotgun.Project.QIcon)
	window.resize(750, 600)

	from qshot.lib.qdebug import widgets
	widgets.make_debug_hotkeys(window)

	if show:
		window.show()

	if not parent and exec_:
		qapp.exec_() # type: ignore
	return app, window

if __name__=='__main__':
	app, dialog = dialog_factory()
