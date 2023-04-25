import qshot
from qshot import api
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
	def validate(self, values):
		import pprint
		pprint.pprint(values)
		result = []
		messages = []
		not_so_important = [k for k, v in values.items()
							if k not in ('code', 'name', 'year', 'project_type')]
		#if not values['code'] and values['name']:
		#	validated['code'] = str_safe(values['name']).lower()
		feature_film = values['project_type'] in ('Feature Film', 'Short Film')

		if not values['name']:
			result.append({'column': 'name', 'level': 'error'})
			messages.append("Missing required value 'Name'.")

		if not values['code']:
			result.append({'column': 'code', 'level': 'error'})
			messages.append("Missing required value 'Code'.")

		if not values.get('year'):
			result.append({'column': 'year', 'level': 'error'})
			messages.append("Missing required value 'Year'.")

		if not feature_film: # values['project_type'] not in ('Commercial', 'Design', 'Illustration'):
			if not values['brand']:
				result.append({'column': 'brand', 'level': 'error'})
				messages.append("Missing required value 'Brand'.")
				not_so_important.pop(not_so_important.index('brand'))

		missing = [k for k in not_so_important if values[k] in (None, '')]
		if missing:
			messages.append('Missing values for %s.\nThese can be set later, but you will'
							' not be allowed to start the project until this has been done'
							% ', '.join(missing))
		return result, messages

	def _get_code(self, name):
		return str_safe(name).lower()

	def _get_projectdir(self, project_type='', brand='', year=None, code='', unc=False, **swallow):
		if project_type in ('Feature Film', 'Short Film'):
			template = ('//storage.qvisten.no/film/{code}/feature'
						if unc else 'N:/{code}/feature')
		else:
			template = ('//storage.qvisten.no/reklamefilm/{brand}/{year}_{code}'
						if unc else 'Q:/{brand}/{year}_{code}')
		return template.format(project_type = project_type or '{project_type}',
							   brand = str_safe(brand).lower() if brand else '{brand}',
							   year = year or '{year}',
							   code = code or '{code}')

	def save(self, data):
		from qshot.api.project import create_project
		project = create_project(**data)
		return project



class CreateProjectWidget(entity_form.FormWidget):
	createdProject = QtCore.Signal(object)

	def __init__(self, parent, app, build=True, **kwargs):
		qg.QFrame.__init__(self, parent)
		self._widgets = {}
		self.app = app # type: CreateProjectApp

		qg.QFrame.__init__(self, parent)
		if qshot.DEBUGMODE:
			self.DICT = self.__dict__

		self._widgets = {}
		self._popupMessageWidget = None
		self._loadingForm = False
		self.entity_type = 'Project'
		self.schema = SCHEMA.get(self.entity_type)
		self._initialValues = None
		self._editedCode = False

		if build:
			self.build()

	def build(self, *x):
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
		self.ui.w_code2.textChanged.connect(self._codeChanged)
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
		for w in self.ui.__dict__.values():
			if hasattr(w, '_finishBuild'):
				w._finishBuild()
				w._settersAndGettersFactory()

	@property
	def widgets(self):
		# All widgets in the ui file that we intend to populate with data
		# are prefixed with 'w_'
		#if not self._widgets:
		for w in self.ui.__dict__.values():
			if hasattr(w, '_column'):
				self._widgets[w._column] = w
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

			if isinstance(widget, (combo2.FunkyComboBox,
								   value_widgets2.SmartLineEdit)):
				# The ComboBox custom widgets emits signals for changes to lineEdit as well.
				# Use this for all editable combos
				widget.formValueChanged.connect(lambda *x: self.formChanged(*x))

	def formChanged(self, *x):
		values = self._getFormWidgetValues(force=True)
		if values:
			self.validate(values)

	def validate(self, values=None):
		validated, messages = self.app.validate(values)
		self.ui.plainTextEdit.setPlainText('\n\n'.join(messages))
		if validated:
			validated

	def _autoSetCode(self, name):
		if not self._editedCode:
			import qshot.qt.qthelpers as qth
			if not self.values('code'):
				qth.setValue2(self.ui.w_code2, self.app._get_code(name))
				self._autoSetPaths()

	def _codeChanged(self, code):
		if not code:
			self._editedCode = False
		else:
			self._editedCode = True
		self._autoSetPaths()

	def _autoSetPaths(self, *x):
		projectdir = self.app._get_projectdir(unc=False, **self.values(force=True))
		uncpath    = self.app._get_projectdir(unc=True, **self.values(force=True))
		qth.setValue2(self.ui.w_path_root, projectdir)
		qth.setValue2(self.ui.w_path_unc, uncpath)

	def save(self):
		data = self._getFormWidgetValues(force=True)
		project = self.app.save(data)
		QtGui.QMessageBox.information(self, 'Happy', 'Created Project')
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

	app = CreateProjectApp(report_exceptions=report_exceptions,
						   attach_errorlogger=attach_errorlogger,
						   running_gui=True)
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
