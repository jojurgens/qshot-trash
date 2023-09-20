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

import os
import datetime as dt
import qshot
from qshot.api import project as api_project
from qshot.api.project import validate
from qshot.core import app_2022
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

##import qshot.qt.widgets.auto_resizing_text_edit as auto_resizing_text_edit
##from qshot.qt.widgets.lineEdit2 import FunkyLineEdit
import qshot.qt.qthelpers as qth

from qshot.lib.helpers import str_safe


class EditProjectApp(app_2022.CoreApp):
	"""
	Handles the core functionalities for creating a project.
	"""

	def validate(self, values, check_unique_code=False, check_similar_codes=False):
		"""Returns list of existing projects with similar name or code"""
		val = validate.ValidateProject(values, lazy=True)
		val.validate(check_name=False, check_code=False)
		return val

	def check_similar_names(self, name='', code=''):
		"""Validates the project values using `qshot.api.project.validate`"""
		return validate.check_similar_names(name, code)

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
		    project_type = project_type or '{project_type}',
		    brand = str_safe(brand).lower() if brand else '{brand}',
		    year = year or '{year}',
		    code = code or '{code}',
		)

	def save(self, data):
		"""Edits a new project."""
		data = data.copy()
		thumbnail = data.pop('thumbnail_path', '')
		if self.window:
			try:
				project = api_project.create_project(**data)
			except Exception as err:
				from qshot.lib.qdebug.widgets import showTracebackDialog
				showTracebackDialog(self.window, err, exec_=True)
		else:
			project = api_project.create_project(**data)
		if thumbnail:
			from qshot.thumbnail.create_thumbnail import create_thumbnail
			create_thumbnail(project, source=thumbnail)
		return project


class EditProjectWidget(entity_form.FormWidget):
	"""
	GUI widget for creating projects.
	"""

	createdProject = QtCore.Signal(object)

	def __init__(self, parent, app, build=True, **kwargs):
		qg.QFrame.__init__(self, parent)
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__

		self.app = app # type: EditProjectApp

		self._widgets = {}
		self._popupMessageWidget = None
		self._loadingForm = False
		self.entity_type = 'Project'
		self.schema = SCHEMA.get(self.entity_type)
		self._initialValues = None
		self._editedCode = False
		self._thumbnailPath = ''

		# Build the widget if specified
		if build:
			self.build()

		# Disable if unknown user
		if qshot.LoggedInUser._userdata['code'] == 'unknown_user':
			self.setDisabled(True)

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
		self.gui.hasServerFolderCheckBox.hide()
		if not qshot.DEBUGMODE:
			self.ui.randomButton.hide()
			self.ui.defaultsButton.hide()
			self.ui.clearButton.hide()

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
				widget.formValueChanged.connect(lambda *x: self.formChanged(widget))
			elif isinstance(widget, QtGui.QComboBox):
				widget.currentIndexChanged.connect(lambda *x: self.formChanged(widget))

	def formChanged(self, widget):
		"""Callback when form values change. Calls `validate()`"""
		if not QtGui.QApplication.instance().signalsBlocked() or widget.signalsBlocked():
			values = self._getFormWidgetValues(force=True)
			if values:
				self.validate(values)

	def _autoSetCode(self, name):
		"""If code hasn't been edited by user, auto-generate and set it
		based on the entered project name."""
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
		validated = self.app.validate(
			values, check_unique_code=False, check_similar_codes=False
		)
		self._clearValidationMessages()
		for column, messages in validated.errors.items():
			self._validationIcons[column].setError('\n'.join(messages))
		"""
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
		"""

		# Set text in dialog
		if validated.text:
			self.ui.plainTextEdit.setPlainText(validated.text)
		self.ui.buttonBox.setEnabled(validated.valid or False)
		"""
		if values['code'] and values['code'] != values['name']:
			codes = self.app.check_similar_names(code=values['code'])
		else:
			codes = ''
		self._setCodeWarnings(validated)
		"""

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

	def save(self):
		"""Save the form data and notify the user."""
		data = self._getFormWidgetValues(force=True)
		project = self.app.save(data)
		"""
		QtGui.QMessageBox.information(
		    self, 'Happy',
		    ('Edited Project.\nYou may need to restart Qshot before it '
		     'shows up in menus and stuff like that.')
		)
		"""
		self.ui.buttonBox.setEnabled(False)
		self.createdProject.emit(project)

	def droppedThumbnail(self, filepath):
		self._thumbnailPath = filepath
		self.ui.thumbnailButton.setImage(filepath)
		self.ui.thumbnailButton.setText('')
		self.ui.thumbnailButton.setFlat(True)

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
		from random import randint
		from qshot.lib.helpers import lorem_ipsum, str_safe
		name = lorem_ipsum(count=2)
		with qshot.qt.BlockAppSignals():
			qth.setValue(self.ui.w_name, name)
			qth.setValue(self.ui.w_code, str_safe(name))
			qth.setValue(self.ui.w_brand, lorem_ipsum(count=1, start='', capitalize=True))

			for w in self.ui.__dict__.values(): # type: QtGui.QComboBox
				if isinstance(w, QtGui.QComboBox):
					w.setCurrentIndex(randint(1, w.model().rowCount()+1))
		self.validate(self._getFormWidgetValues(force=True))

class EditProjectDialog(FunkyDialog):
	def __init__(self, parent, app):
		super(EditProjectDialog, self).__init__(parent, app)
		self.buildWindow()
		self.setMinimumHeight(750)

	def buildWindow(self):
		self.widget = EditProjectWidget(self.parent(), self.app)
		# self.widget.resize(750, 750)
		self.mainLayout = QtGui.QHBoxLayout(self)
		self.mainLayout.addWidget(self.widget)
		self.setLayout(self.mainLayout)
		self.widget.ui.buttonBox.rejected.connect(self.close)

	def setProject(self, data):
		self.widget.populate(data)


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
				   project = None, # type: qshot.api.ProjectEntity | dict | int | str | None
				   attach_errorlogger = False, #'dev' not in __file__.lower(),
				   report_exceptions = False, #'dev' not in __file__.lower(),
				   exec_ = True,
				   show = True,
				   add_debug_hotkeys = False
				   ):
	if not parent:
		qapp = qw.QApplication.instance() or qw.QApplication([])

	app = EditProjectApp(
		report_exceptions = report_exceptions,
		attach_errorlogger = attach_errorlogger,
		running_gui = True
	)
	if not parent:
		style.applyQshotStyle()

	window = EditProjectDialog(parent, app)
	window.app = app
	app.window = window
	window.setWindowTitle('Edit Project')
	window.setWindowIcon(qicons.shotgun.Project.QIcon)
	window.resize(750, 800)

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
	import datetime
	project = {
		'anim_sec_per_day': 30,
		'brand': u'odd',
		'campaign': u'KAMPANAJE',
		'category': u'Short Film',
		'code': u'odd_feature',
		'created_at': datetime.datetime(2023, 9, 6, 10, 24, 18),
		'department': 2,
		'description': u'',
		'due_date': None,
		'entity_type': 'Project',
		'fm': 0,
		'fps': 60,
		'name': u'Odd er et egg (Feature pitch)\n',
		'path_movie': u'',
		'path_offline': u'',
		'path_online': u'',
		'path_root': u'Q:/odd/2023_odd_feature',
		'path_template': 2023.0,
		'path_unc': u'//storage.qvisten.no/reklamefilm/odd/2023_odd_feature',
		'pitch': 0,
		'project_type': u'Feature Film',
		'qshot': 1,
		'resolution': u'1920x1080',
		'retired': 0,
		'start_date': None,
		'status': u'Pitch',
		'submenu': u'',
		'tag_str': u'',
		'tb': 9042,
		'technique': u'3d',
		'thumbnail': 'not_extracted',
		'year': 2023
	}
	app, dialog = dialog_factory(
		project = project,
		add_debug_hotkeys = 'dev' in __file__.lower()
	)
