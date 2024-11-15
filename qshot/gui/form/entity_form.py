"""
Create a form design in Qt Designer, where each form widgets is prefixed with
`w_`. Qshot automatically populates the form with values for all widget it can
find that match a key in the data being passed.
"""
from __future__ import print_function
import os
import warnings
import datetime as dt

import qshot
from qshot import loggers
from qshot import constants as c
from qshot.qt import QtCore as qc
from qshot.qt import QtGui as qg
import qshot.qt.qthelpers as qth
from qshot.gui.widgets.tagEditor import TagEditor4
from qshot.qt.widgets.auto_resizing_text_edit import AutoResizingTextEdit
from qshot.api.cache import GigaCache
from qshot.sql.schema import SCHEMA
from qshot.gui.form import form_widgets

if qshot.qt._PYQT5:
	SgTagsEditorWidget = int # whatev
else:
	from qshot.qt.tank.tk_framework_qtwidgets.tags_completer import SgTagsEditorWidget

from . import form_save

_STRFTIME = '%Y-%m-%d %H:%M'


class Form(object):
	"""
    Represents a form for user input, often associated with a database entity.

    Attributes:
        entity_type (str): The type of entity the form represents. This must be set on all sub classes.
        _uiClass (type): The class used for the user interface. This must be set on all sub classes.
        _formWidgetClass (type): Default is `FormWidget`.
        _saveClass (type): Class responsible for saving form data. Set to FormSaver by default.
        _tabRefactor (bool): Refactort poop.
        _comboColumns (list): List of columns that use a combo widget for input.
    """


	_log = loggers.getLogger(__name__ + '.Form')

	entity_type = ''
	"""The type of entity the form represents"""

	_uiClass = None
	"""The class used for the user interface. This must be set on all sub classes"""

	_formWidgetClass = None # Set at the end of this script, after FormWidget class has been declared
	"""Default is `qshot.gui.form.entity_form.FormWidget`"""

	_saveClass = form_save.FormSaver
	"""Class responsible for saving form data. May be overridden on subclasses that
	implement forms for various entity types"""

	_tabRefactor = True
	_comboColumns = []

	def __init__(self, parent, app=None, lazy=False, **swallow):
		self._parent = parent
		self.appx = app or qshot.get_app(self)
		self._schema = SCHEMA.get(self.entity_type)
		self.current_entity = None # is this used?
		self._initialValues = None
		self._columns = {}
		self.formValues = {}
		self._debug = {'loaded': 0}
		self._objectName = parent.objectName() + '/Form'

		if 'trf_parentPage' in swallow:
			# Ugly hack to register form with parent page, so that form
			# reloads when parent data is changed, by connecting
			# `_dataSavedSignalFromPageGrid` on parent page's grid
			# to `_parentGridSaved` here
			swallow['trf_parentPage'].pageGrid._dataSavedSignalFromPageGrid.connect(
			    lambda *x: self._parentGridSaved(*x)
			)

		if not lazy:
			self.buildForm(parent)

	def buildForm(self, parent):
		"""Inits `self._formWidgetClass` (normally
		`qshot.gui.form.entity_form.FormWidget`, which will build the gui."""
		self.widget = self._formWidgetClass(
		    parent, self,  self._uiClass, self.entity_type, self._schema,
		    self._objectName + '/FormWidget'
		)

		self.widget.formChanged.connect(lambda x: self.saveForm(x))

		for w in self.widget.gui.__dict__.values():
			if isinstance(w, form_widgets.ThumbnailButton):
				if os.name != 'nt':
					w.setDisabled(True)
				else:
					w.receivedDrop.connect(
						lambda fp, w=w: self.droppedThumbnail(w, fp)
					)
		self.populateWidgets()

	def loadForm(self, rows, **xx):
		# This gets called in two ways:
		# When user clicks a row in parent page's grid, EntityTabWidget.loadVisibleTabs()
		# is called, which then calls loadForm() on this widget if it is currentky visible
		#
		# When user edits data in parent grid, pageGrid emits `_dataSavedSignalFromPageGrid`,
		# which is hooked up to this method
		if not isinstance(rows, (list, tuple)):
			rows = [rows]
		if rows:
			try:
				self._log.debug('Load form: %s' % qshot._entity_hash(rows[0]))
			except:
				self._log.debug('Load form')

		if len(rows) == 1:
			self.widget.populate(rows[0])
			self.current_entity = rows[0]
			self.widget.setEnabled(True)
		else:
			self.widget._clearFormWidget()
			self.current_entity = None
			self.widget.setEnabled(False)
		self._debug['loaded'] += 1
		if hasattr(self.widget.gui, 'debugLabel'):
			text = 'loaded: {} - id: {}'.format(
			    self._debug['loaded'], rows[0]['id'] if rows else 'na'
			)
			self.widget.gui.debugLabel.setText(text)

	def clearForm(self):
		self._log.debug('')
		self.loadForm([])

	def _parentGridSaved(self, grid, data):
		# Sooooo hacky. Gonna refactor grid saving completely, but this will
		# have to do for now.
		#
		# Note that batch updates, custom column changes, task changes and maybe
		# a few things more on several rows won't get picked up here, but that
		# doesn't matter as long as we only support single entities and don't
		# care about tasks etc
		self.loadForm(data['entities'])

	@qshot.catch_errors
	def columns(self, refresh=False):
		if not self._columns or refresh:
			self.appx.page().pageGrid.COLUMNS
			self._columns = self.appx.page().pageGrid.COLUMNS
		return self._columns

	def saveForm(self, values):
		# Signalled by self.widget.formChanged() when any widget is changed.
		# Usually receives all form values as aargument, but can collect them
		# itself as well.
		if not self.current_entity:
			return
		self._log.info('saveForm %s' % values)

		values = values or self.widget._getFormWidgetValues() # kind'a redundant, but anyway

		changed_values = {}
		changes = {} # debug
		ignore = {} # debug
		for k, v in values.items():
			if k not in self._schema:
				qshot.PRINT('Column %s not in schema (value: %s)' % (k, v))
				continue
			if k in ('id', 'ID', '_thumbnail', 'thumbnail', 'created_at', 'updated_at'):
				continue

			current_value = self.current_entity[k]

			if current_value != v:
				if v in ('', None) and current_value in ('', None):
					ignore[k] = (self.current_entity[k], v)
				elif isinstance(v, dt.date) and v in (
					dt.date(1900, 1, 1), dt.date(1940, 4, 9), dt.date(1940, 5, 8)
				):
					ignore[k] = (self.current_entity[k], v)
				elif isinstance(v, dt.datetime) and v in (
					dt.datetime(1900, 1, 1, 0, 0), dt.datetime(1940, 4, 9, 0, 0), dt.datetime(1940, 5, 8, 0, 0)
				):
					ignore[k] = (self.current_entity[k], v)
				else:
					changes[k] = (self.current_entity[k], v)
					changed_values[k] = v

		if changed_values:
			from qshot import api
			changed_values.update({
				'entity_type': self.entity_type,
				'id': self.current_entity['id']
			})
			result = api.batch_update2(
				[changed_values],
				recycle=True
			) # todo: return whole record

			try:
				import pprint
				print(u'saveForm result: %s' % pprint.pformat(result))
			except UnicodeEncodeError:
				pass
			changed_columns = [x['code'] for x in result['changed']]

			if result['changed']:
				for column, data in result['changed'][0]['columns'].items():
					self.current_entity[column] = data['new_value']
					change_entry = {
					    'column': column,
					    'rows': [self.current_entity],
					    'value': data['new_value'],
					    'highlight': True
					}
				self.loadForm(self.current_entity)
			self.widget.showPopupMessage('Saved %s' % ', '.join(sorted(changed_columns)))

	def parent(self):
		return self._parent

	def objectName(self):
		#return self._objectName
		return self.widget.objectName()

	def show(self):
		import qshot.qt.darkscheme
		qshot.qt.darkscheme.applyScheme(self.widget)
		self.widget.show()

	# A few QWidget type methods, to save ourself some hassle, since certain
	# other parts of QShot expects this to be a widget class
	def isVisible(self):
		return self.widget.isVisible()

	def width(self):
		return self.widget.width()

	def height(self):
		return self.widget.height()

	@property
	def content(self):
		return self.widget

	def populateWidgets(self):
		for k in self._comboColumns:
			self.formValues[k] = GigaCache.get_columnvalues(self.entity_type, k)

		# Populate combos with values for corresponding columns in database
		self.widget.fillCombos(self.formValues)

		if hasattr(self.widget.gui, 'w_tagstr'):
			# fix this to support multiple tag columns
			# Should populate only on first focus
			## self.formValues['tagstr'] = GigaCache.get_columnvalues(self.entity_type, 'tagstr')
			## completer = qt.QCompleter(self.formValues['tagstr'], self.widget.gui.w_tagstr)
			## self.widget.gui.w_tagstr.setCompleter(None, self.formValues['tagstr'])
			## self._setupCompleters()

			# Arguments that are passed to the QCompleter and used by the loader
			# need to deal w project id and other column names here
			loaderArgs = {
			    'column': 'tagstr',
			    'entity_type': self.entity_type,
			    'project_id': None
			}
			try:
				self.widget.gui.w_tagstr.setCompleter(loaderArgs=loaderArgs)
			except:
				pass

	def droppedThumbnail(self, widget, filepath):
		widget.setImage(filepath)
		widget.setText('')
		from qshot.thumbnail.create_thumbnail import create
		create(self.current_entity, source=filepath)
		self.widget.showPopupMessage('Saved thumbnail')

class FormWidget(qg.QFrame):
	_log = loggers.getLogger(__name__ + '.FormWidget')

	formChanged = qc.Signal(dict)
	_titleColumn = 'name'

	def __init__(self, parent, daddy, _uiClass, entity_type, schema, objectName):
		qg.QFrame.__init__(self, parent)
		self.DICT = self.__dict__
		self.DADDY = daddy
		isinstance(daddy, Form)
		self.setObjectName(objectName)

		self.entity_type = entity_type
		self._popupMessageWidget = None
		self._loadingForm = False
		self._schema = schema or SCHEMA.get(self.entity_type)
		self._initialValues = None
		self._thumbnailPath = ''

		self.build(_uiClass)

		if hasattr(self.gui, 'messageBox'):
			self.gui.messageBox.hide()
		for w in self.gui.__dict__.values():
			if isinstance(w, AutoResizingTextEdit):
				w.setMaximumHeight(100)
		if self.entity_type=='Candidate':
			self.gui.w_comment.setMaximumHeight(200)
			self.gui.w_main_text.setMaximumHeight(200)

		self._widgets = {}

		self._connectWidgetsToSave()
		self._adjustWidgets()

		if qshot.LoggedInUser._userdata['code']=='unknown_user':
			self.setDisabled(True)

	def build(self, _uiClass):
		self.gui = _uiClass()
		self.gui.setupUi(self)

	@property
	def widgets(self):
		# All widgets in the ui file that we intend to populate with data
		# are prefixed with 'w_'
		if not self._widgets:
			for name, widget in self.gui.__dict__.items():
				if name.startswith('w_'):
					name = name[2:]
					if '__' in name:
						name = name.replace('__', '.')
					self._widgets[name] = widget
		return self._widgets

	# --------------------------------------------------------------------------
	# LOAD FORM

	def populate(self, values):
		self._log.debug('Populate form widget')
		self.current_entity = values
		self._initialValues = values
		self._loadingForm = True
		qc.QTimer.singleShot(1000, lambda: setattr(self, '_loadingForm', False))

		if not values:
			self._clearFormWidget(self)
			return

		for name, widget in self.widgets.items():
			name, value = self._getValue(name, values)
			self.setWidgetValue(widget, name, value)
			if isinstance(widget, qg.QLineEdit):
				widget.setCursorPosition(0)

		if hasattr(self.gui, 'titleLabel'):
			self.gui.titleLabel.setText(values[self._titleColumn])

		if ('thumbnail' in values
		    and values['thumbnail'] != 'not_extracted'
		    and hasattr(self.gui, 'thumbnailButton')):
			self.gui.thumbnailButton.setThumbnail(values['thumbnail'])

		self._loadingForm = False

	def clear(self):
		self._loadingForm = True
		qc.QTimer.singleShot(1000, lambda: setattr(self, '_loadingForm', False))
		for name, widget in self.widgets.items():
			self.setWidgetValue(widget, name, None)
		if hasattr(self.gui, 'titleLabel'):
			self.gui.titleLabel.setText('')
		self._loadingForm = False

	_clearFormWidget = lambda slf: slf.clear()

	def fillCombos(self, values):
		self._loadingForm = True
		qc.QTimer.singleShot(1000, lambda: setattr(self, '_loadingForm', False))
		for k, columnValues in values.items():
			widget = getattr(self.gui, 'w_' + k, None)
			if widget is None:
				print('fillCombo ERROR: w_' + k)
			elif isinstance(widget, qg.QComboBox):
				widget.addItem('')
				for entry in columnValues:
					widget.addItem(entry)
		self._loadingForm = False

	def setWidgetValue(self, widget, name, value):#, setAsDefaultValue=True):
		if isinstance(widget, (qg.QDateEdit, qg.QDateTimeEdit)):
			self.setDate(widget, name, value, blockSignals=True)
			return

		if value is None:
			if hasattr(widget, 'setValue2023'):
				# Project>department combo only for now
				widget.setValue2023(value)
			elif isinstance(widget, (qg.QLabel, qg.QLineEdit)): #, qg.QTextBrowser)):
				widget.setText('')
			elif isinstance(widget, qg.QComboBox):
				if widget.lineEdit():
					widget.lineEdit().setText('')
				else:
					widget.setCurrentIndex(0)
			elif isinstance(widget, (qg.QSpinBox, qg.QDoubleSpinBox)):
				widget.lineEdit().setText('')
			elif isinstance(widget, qg.QPlainTextEdit):
				widget.setPlainText('')
			return

		elif isinstance(widget, qg.QTextBrowser) or (
			isinstance(widget, qg.QTextEdit) and widget.acceptRichText()
			):
			widget.setHtml(value)
		elif isinstance(widget, qg.QComboBox):
			if value in (None, '', ' ', '  ', '   '):
				widget.setCurrentIndex(0)
			else:
				if self._schema[name]['type'] in ('Integer', 'TinyInt', 'Float'):
					value = str(value)
				if hasattr(widget, 'setValue2023'):
					# Project>department combo only for now
					widget.setValue2023(value)
				else:
					qth.setComboValue(widget, value, blockSignals=None, addMissing=True)
		else:
			qth.setValue2(widget, value)

		widget._defaultValue = value

	def clearValue(self, name, widget):
		if name in ('due_date', 'start_date', 'render_start'):
			# Doing this manually for now. Too much hassle
			widget.setDate(dt.datetime.now())
			widget.lineEdit().setText('')
			onOffCheckBox = getattr(self.gui, 'cb_' + name)
			if onOffCheckBox.isChecked():
				onOffCheckBox.setChecked(False)
				onOffCheckBox.clicked[bool].emit(False)
				# formValues = self._getFormWidgetValues(changed=True)
				self.emitChanged({
					'id': self.current_entity['id'],
					name: None
				})
			else:
				# Do nothing, or get stuck in infite callnback loop
				pass
		else:
			raise NotImplementedError(name)

	def setDate(self, widget, name, value, blockSignals=True):
		widget._defaultValue = value
		onOffCheckBox = getattr(self.gui, 'cb_' + name, None)
		if value in (None, '', dt.date(1900, 1, 1), dt.date(1940, 4, 9), dt.date(1945, 5, 8)):
			if onOffCheckBox:
				onOffCheckBox.setChecked(False)
				onOffCheckBox.clicked[bool].emit(False)
				widget.setDate(dt.datetime.now())
			widget.lineEdit().setText('')
		else:
			if isinstance(value, str):
				value = dt.datetime.strptime(value, '%Y-%m-%d')
			widget.setDate(value)
			if onOffCheckBox:
				onOffCheckBox.setChecked(True)
				onOffCheckBox.clicked[bool].emit(True)

	def _getValue(self, name, values):
		return name, values.get(name)

	# --------------------------------------------------------------------------
	# SAVE FORM

	_getFormWidgetValues = lambda slf, *x, **xx: slf.values(*x, **xx)

	def values(self, changed=False, changedDetailed=False, force=False, schemaShitOnly=True, secret=''):
		"""
        Get a dict of values from the form's widgets.

        Parameters:
        - `changed`: Only get changed values.
        - `changedDetailed`: Get both old and new values for changed items.
        - `force`: Retrieve all values, ignoring any comparisons.
        - `schemaShitOnly`: Skip widgets without corresponding schema definitions.
        - `secret`: Debug hack

        Returns:
        - If `changed`, returns a dict of changed values.
        - If `changedDetailed`, returns a dict with both old and new values for changed items.
        - Otherwise, returns a dict of all values from the form's widgets.
		"""
		values = {}
		changedValues = {}
		changedValuesDetailed = {}
		for name, widget in self.widgets.items():
			if not self._isValidColumn(name) and schemaShitOnly:
				# print('Unknown column: ' + name)
				continue

			onOffCheckBox = getattr(self.gui, 'cb_' + name, None)
			if onOffCheckBox:
				if onOffCheckBox.isChecked():
					values[name] = qth.getValue(widget)
			elif (
				isinstance(widget, qg.QComboBox)
				  and self._schema[name]['type'] in ('Integer', 'Float')
				  ):
				if hasattr(widget, 'getValue'):
					comboValue = widget.getValue()
				elif hasattr(widget, '_comboSelectedData'): # funkyCombo
					# qshot.RAISE_HELL('funky combo')
					comboValue = widget._comboSelectedData().get('value')
				else:
					qshot.RAISE_HELL('some other combo')
					comboValue = qth.getComboValue(widget)

				if comboValue is None:
					values[name] = None
				elif self._schema[name]['type']=='Float':
					values[name] = float(comboValue)
				else:
					if comboValue=='':
						values[name] = None
					else:
						values[name] = int(comboValue)

			elif isinstance(widget, SgTagsEditorWidget):
				values[name] = c.TAG_SEPARATOR.join(widget.get_value())

			elif isinstance(widget, TagEditor4):
				values[name] = c.TAG_SEPARATOR.join(widget.tags())

			elif hasattr(widget, 'getValue'):
				values[name] = widget.getValue()
			else:
				try:
					values[name] = qth.getValue(widget)
				except Exception as err:
					print('Error on widget w_%s: %s' % (name, repr(err)))

		if not self._initialValues and not force:
			warnings.warn('_initialValues is None? Has anything been loaded in the form yet?')
			return {}

		if self._thumbnailPath:
			values['thumbnail_path'] = self._thumbnailPath

		for k, v in values.items():
			if force:
				# qshot.RAISE_HELL('force')
				changedValues[k] = v
				changedValuesDetailed[k] = [None, v]
			else:
				if k not in self._initialValues:
					warnings.warn('key not found in _initialValues: %s' % k)
					continue
				if v != self._initialValues[k] or force:
					if not (self._initialValues[k] is None and v==''):
						changedValues[k] = v
						changedValuesDetailed[k] = [self._initialValues[k], v]
		if changed:
			return changedValues
		elif changedDetailed:
			return changedValuesDetailed
		else:
			return values

	def _isValidColumn(self, name):
		if self.entity_type in qshot.sql.model._HAS_CUSTOM_COLUMNS:
			try:
				if name in self.current_entity['_custom_columns'].keys():
					return True
			except:
				qshot.report_exception()

		return name in self._schema

	def emitChanged(self, values=None):
		if self._loadingForm:
			return

		if hasattr(self, '_DISABLE_SAVE_HACK_BOING'): # huh?
			app = qshot.get_app(self)
			app.window.showPopup('Save no workie', timeout=1000)
			return

		if values:
			qshot.RAISE_HELL('Ah, so this does get values passed some times. I see...')
			assert isinstance(values, dict), TypeError
			if 'id' not in values:
				values['id'] = self.current_entity['id']
		else:
			values = self._getFormWidgetValues(changed=True)
		if values:
			self.formChanged.emit(values)

	def showPopupMessage(self, text, timeout=2000, force=False):
		from qshot.qt.gpl.message import PopupMessageWidget

		if self._popupMessageWidget:
			self._popupMessageWidget.hide()
			self._popupMessageWidget.deleteLater()
		if isinstance(text, (list, tuple)):
			text = '<br>'.join(text)
		self._popupMessageWidget = PopupMessageWidget(self)
		self._popupMessageWidget.showMessage(text, timeout=timeout)
		pos = self.x() + self.width() - 20 - self._popupMessageWidget.width()
		self._popupMessageWidget.updatePosition(qc.QPoint(pos, 0))

	def _connectWidgetsToSave(self):
		"""Adapted from messy ugly ``ShotDetails`` - trying to clean up this damn mess"""
		# Very similar
		#   qshot.gui.form.entity_form.FormWidget._connectWidgetsToSave
		from qshot.gui.form import form_widgets
		from qshot.gui.widgets import combo2
		from qshot.gui.widgets import value_widgets2
		import qshot.qt.widgets.auto_resizing_text_edit as auto_resizing_text_edit
		from qshot.qt.widgets.lineEdit2 import FunkyLineEdit

		with qshot.qt.BlockAppSignals():
			for name, widget in self.widgets.items():
				if hasattr(widget, 'isReadOnly') and widget.isReadOnly():
					continue
				if isinstance(widget, qg.QLabel):
					continue

				onOffCheckBox = getattr(self.gui, 'cb_' + name, None) # type: qg.QCheckBox
				if onOffCheckBox:
					def clearWhenOff(widget, name, value):
						if value is False and not self._loadingForm:
							self.clearValue(name, widget)
					onOffCheckBox.clicked[bool].connect(
						lambda state, n=name, w=widget: clearWhenOff(w, n, state)
					)
				if name in ('step', 'description'):
					name

				# combos ...............................................................
				if isinstance(widget, (
					form_widgets.FormComboBox,
					form_widgets.FormLineEdit,
					combo2.FunkyComboBox,
					value_widgets2.SmartLineEdit,
				)):
					# The ComboBox custom widgets emits signals for changes to lineEdit as well.
					# Use this for all editable combos
					widget.formValueChanged.connect(lambda *x: self.emitChanged())

				elif isinstance(widget, qg.QComboBox):
					widget.currentIndexChanged[str].connect(lambda *x: self.emitChanged())

				# text widgets .........................................................

				elif isinstance(widget, qg.QLineEdit):
					# editingFinished is emitted when the user presses Enter/Return
					# or the widget loses focus, while textChanged is triggered during
					# every keystroke or text update
					widget.editingFinished.connect(lambda: self.emitChanged())

				elif isinstance(widget, FunkyLineEdit):
					widget.funkyTextDone_notTested.connect(lambda: self.emitChanged())

				elif isinstance(widget, auto_resizing_text_edit.AutoResizingTextEdit):
					widget.looseFocus.connect(lambda *x: self.emitChanged())

				elif isinstance(widget, qg.QTextBrowser):
					#def detectTextChange():
					#	if not self._loadingForm and widget.toPlainText() != self.getCurrentValue(name):
					#		self.emitChanged()
					widget.textChanged.connect(lambda *x: self.emitChanged())

				elif isinstance(widget, qg.QTextEdit):
					widget.looseFocus.connect(lambda: self.emitChanged())

				# other widgets ........................................................

				elif isinstance(widget, (qg.QSpinBox, qg.QDoubleSpinBox)):
					# The ComboBox custom widgets emits signals for changes to lineEdit as well.
					# Use this for all editable combos
					# do we need editFinished or does it emit currentIndexChanged
					widget.valueChanged.connect(lambda *x: self.emitChanged())

				elif isinstance(widget, (qg.QDateEdit, qg.QDateTimeEdit)):
					widget.dateChanged.connect(lambda: self.emitChanged())

				elif isinstance(widget, (qg.QCheckBox)):
					widget.toggled[bool].connect(lambda *x: self.emitChanged())

				elif isinstance(widget, (TagEditor4)):
					widget.valueChanged.connect(lambda *x: self.emitChanged())

				else:
					# FixMe: Need to implement something custom using focusOutEvent
					# or similar for QPlainTextEdit and QTextEdit
					qshot.RAISE_HELL("Unsupported widget type: '%s' (%s)" % (name, widget))

	def _adjustWidgets(self):
		for widget in self.widgets.values():
			if isinstance(widget, (
				qg.QLabel,
				qg.QLineEdit,
				qg.QComboBox,
				qg.QSpinBox,
				qg.QDateEdit,
				qg.QDateTimeEdit,
				qg.QDoubleSpinBox,
				qg.QTextEdit,
			)):
				widget.setMinimumHeight(23)
				font = widget.font()
				font.setPointSize(9)
				widget.setFont(font)
			if isinstance(widget, qg.QTextEdit):
				widget.setTabChangesFocus(True)

	def resizeEvent(self, event):
		if hasattr(self.gui, 'debugLabel'):
			text = self.gui.debugLabel.text().split(', width')
			text = '%s, width: %i' % (text[0], self.width())
			self.gui.debugLabel.setText(text)

		if hasattr(self.gui, 'hideThisIfNoRoom'):
			self.gui.thumbnailButton.setVisible(self.width() > 450)

		super(FormWidget, self).resizeEvent(event)

Form._formWidgetClass = FormWidget
