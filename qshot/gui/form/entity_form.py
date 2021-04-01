"""
Create a form design in Qt Designer, where each form widgets is prefixed with
`w_`. Qshot automatically populates the form with values for all widget it can
find that match a key in the data being passed.

To save the form, call Form.get_values(), which collects all input data in any
`w_*` widgets. Then do your own magic with the collected data.
"""
from __future__ import print_function
import os
from functools import partial
import warnings
import datetime as dt

import qshot
from qshot import constants as c
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
from qshot.gui.widgets.tagEditor import TagEditor3
from qshot.qt.tank.tk_framework_qtwidgets.tags_completer import SgTagsEditorWidget
from qshot.qt.widgets.auto_resizing_text_edit import AutoResizingTextEdit
import qshot.qt.widgets.lineEdit2 as lineEdit2
from qshot.api.cache import GigaCache

_STRFTIME='%Y-%m-%d %H:%M'

class Form(object):
	entity_type = None
	uiClass = None
	_formWidgetClass = None # set at the end of this script, after FormWidget class has been declared
	_tabRefactor = True
	_comboColumns = []

	def __init__(self, parent, app, **swallow):
		self.appx = app
		self.widget = self._formWidgetClass(parent, self, self.uiClass)
		self.widget.formChanged.connect(lambda x: self.saveForm(x))
		self.widget.launchWebPage.connect(self.launch_webpage)
		self.current_entity = None # is this used?
		self._initialValues = None
		self._columns = {}
		self.formValues = {}
		self.populateWidgets()

	def loadForm(self, rows, **xx):
		if len(rows) == 1:
			self.widget.populate(rows[0])
			self.current_entity = rows[0]
			self.widget.setEnabled(True)
		else:
			self.widget.clearFormWidget()
			self.current_entity = None
			self.widget.setEnabled(False)

	def clearForm(self):
		self.loadForm([])

	@qshot.catch_errors
	def columns(self, refresh=False):
		if not self._columns or refresh:
			self.appx.page().pageGrid.COLUMNS
			self._columns = self.appx.page().pageGrid.COLUMNS
		return self._columns

	def saveForm(self, values=None):
		if not self.current_entity:
			return

		values = values or self.widget.values()
		changed_values=	{}
		for k, v in values.items():
			if k not in self.current_entity:
				qshot.PRINT('BADABOOM - %s: %s' % (k, v))
				continue
			if k in ('id','ID', '_thumbnail', 'thumbnail', 'code'):
				continue
			if self.current_entity[k] != v\
               and not (self.current_entity[k] in ('',None) and v in ('',None)):
				changed_values[k] = v

		if changed_values:
			columns = self.columns() or {}
			names = [columns.get(k,{}).get('nicename','1') for k in changed_values]
			self.widget.showPopupMessage('Saved %s' % ', '.join(sorted(names)))

			saved_changes = {}
			from qshot.sql.model import TABLES
			table = TABLES[self.entity_type]
			record = table.find_one(table.id==self.current_entity['id'])
			for k, v in changed_values.items():
				if v != record[k]:
					record[k] = v
					self.current_entity[k] = v
					saved_changes[k] = v
			record.commit()
			saved_changes['id'] = self.current_entity['id']

			for k, v in saved_changes.items():
				if k!= 'id':
					args = {'column': k,
							'rows': [self.current_entity],
							'value': v,
							'highlight': True}
					self.widget.formSaved.emit(args)

	def show(self):
		import qshot.qt.darkscheme
		qshot.qt.darkscheme.applyScheme(self.widget)
		self.widget.show()

	def launch_webpage(self, column):
		url = self.current_entity[column]
		password = self.current_entity['showreel_password']
		if column=='url_showreel':
			if password:
				clipboard = QtGui.QApplication.clipboard()
				clipboard.setText(password)

		if not url:
			QtGui.QMessageBox.information(self.widget, 'Eh...', 'I need a url to do that, you know',
			                              QtGui.QMessageBox.Ok)
			return

		print(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" "%s"' % url)
		os.system(r'"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" %s' % url)

	# A few QWidget type methods, to save ourself some hassle, since certain
	# other parts of QShot expects this to be a widget class
	def isVisible(self):
		return self.widget.isVisible()
	def width(self):
		return self.widget.width()
	def height(self):
		return self.widget.height()
	def objectName(self):
		return self.widget.objectName()
	@property
	def content(self):
		return self.widget

	def populateWidgets(self):
		for k in self._comboColumns:
			self.formValues[k] = GigaCache.get_columnvalues(self.entity_type, k)

		# Populate combos with values for corresponding columns in database
		self.widget.fillCombos(self.formValues)

		if hasattr(self.widget.gui, 'w_tagstr'):
			# TagWidget completer is populated separately. Note that this can also be
			# done lazily, so that we only fetch the --
			#det ers to show in the completer
			# once the user enters the tag editor
			self.formValues['tagstr'] = GigaCache.get_columnvalues(self.entity_type, 'tagstr')
			self.widget.gui.w_tagstr.setWords(self.formValues['tagstr'])
			#self._setupCompleters()

##	def _setupCompleters(self, refresh=False, which=None,
##	                     caller='Details._setupCompleters'):
##		from qshot.entities.x.candidate_controller import fetch_tags
##		for col, tags in fetch_tags().items():
##			# Set the completer and its arguments explicitely
##			# Todo: Pass callable that fetches tags when first accessed
##			widget = getattr(self.widget.gui, 'w_'+col)
##			widget.setWords(tags)


class FormWidget(QtGui.QFrame):
	formChanged = QtCore.Signal(dict)
	formSaved = QtCore.Signal(dict)
	launchWebPage = QtCore.Signal(str)

	def __init__(self, parent, daddy, uiClass):
		QtGui.QFrame.__init__(self, parent)
		self.DICT = self.__dict__
		self.daddy = daddy
		isinstance(daddy, Form)
		self._popupMessageWidget = None
		self._loadingForm = False
		self.entity_type = daddy.entity_type

		self.gui = uiClass()
		self.gui.setupUi(self)
		self.gui.messageBox.hide()
		for w in self.gui.__dict__.values():
			if isinstance(w, AutoResizingTextEdit):
				w.setMaximumHeight(100)
		if self.entity_type=='Candidate':
			self.gui.w_comment.setMaximumHeight(200)
			self.gui.w_main_text.setMaximumHeight(200)

		# All widgets in the ui file that we inted to populate with data are
		# prefixed with w_
		self.widgets = dict((name[2:], widget) \
                            for name, widget in self.gui.__dict__.items() \
                            if name.startswith('w_'))

		self._connectWidgetsToSave()

		if self.entity_type=='Candidate':
			# Qt Designer doesn't set layout properly on , so child widgets may not be
			# bound to the edges of the parent widget correctly. We can't be sure what
			# the name of the top layout is when regenerating the ui file in the
			# future, so should find a better solution to this (maybe look for the
			# layout that has the expected children)

			# edit: First this worked and now it doesn't. Damnit. Have to put a QSpacer
			# at the end, which adds some ugly extra space under the last widget
			self.setLayout(self.gui.verticalLayout_12)
			self.gui.scrollAreaWidgetContents.setLayout(self.gui.verticalLayout_6)

			##self.gui.b_create.clcked.connect(self._connectWidgetsToSave)
			for b in ('url_showreel','url_cv','imdb','selfie'):
				getattr(self.gui, 'b_'+b).clicked.connect(partial(self.launchWebPage.emit, b))


##		def setDate(date):
##			date = date.toPyDate().strftime(_STRFTIME)
##			self.gui.w_interview.setValue(date)
##			self.emitChanged()
		if self.entity_type=='Candidate':
			self.gui.interview_dateEdit.dateChanged.connect(
			    lambda x: self.gui.w_interview.setValue(x, blockSignals=False))
			self.gui.interview_dateEdit.setMaximumWidth(17)

			self.gui.w_interview.setHighlightingEnabled(False)

	# --------------------------------------------------------------------------
	# LOAD FORM

	def loadFormWidget(self, *args, **kwargs):
		"""EntityPage._onSwitchTabsRight() calls load on the actual widget (this class),
		so this is a cheap hack to pass responsibility up to the Form class"""
		#qshot.RAISE_HELL('loadFormWidget')
		if (args, kwargs) == (([],), {}):
			return
		self.daddy.loadForm(*args, **kwargs)

	def clearFormWidget(self):
		self._loadingForm = True
		QtCore.QTimer.singleShot(1000, lambda: setattr(self, '_loadingForm', False))
		for name, widget in self.widgets.items():
			self.setWidgetValue(widget, name, None)
		if hasattr(self.gui, 'titleLabel'):
			self.gui.titleLabel.setText('')
		self._loadingForm = False

	def populate(self, values):
		self.current_entity = values
		self._initialValues = values
		self._loadingForm = True
		QtCore.QTimer.singleShot(1000, lambda: setattr(self, '_loadingForm', False))

		if not values:
			self.clearFormWidget(self)
			return

		for name, widget in self.widgets.items():
			if name in values:
				self.setWidgetValue(widget, name, values[name])
			if isinstance(widget, QtGui.QLineEdit):
				widget.setCursorPosition(0)
		self.gui.titleLabel.setText(values['name'])
		self._loadingForm = False

	def fillCombos(self, values):
		self._loadingForm = True
		QtCore.QTimer.singleShot(1000, lambda: setattr(self, '_loadingForm', False))
		for k, columnValues in values.items():
			widget = getattr(self.gui, 'w_'+k, None)
			if widget is None:
				print('fillCombo ERROR: w_'+k)
			elif isinstance(widget, QtGui.QComboBox):
				widget.addItem('')
				for entry in columnValues:
					widget.addItem(entry)
		self._loadingForm = False


	def setWidgetValue(self, widget, name, value):
		onOffCheckBox = getattr(self, 'cb_'+name, None)
		onOff = onOffCheckBox.checked() if onOffCheckBox else None

		if value is None:
			if isinstance(widget, QtGui.QLineEdit):
				qth.setValue2(widget, '')
			elif isinstance(widget, (QtGui.QSpinBox, QtGui.QDoubleSpinBox)):
				qth.setValue2(widget, -1)
				widget._defaultValue = None
			elif isinstance(widget, QtGui.QDateEdit):
				widget.setDate(QtCore.QDate.currentDate())
				widget._defaultValue = None
				if onOffCheckBox:
					onOffCheckBox.setChecked(False)
			return

		if isinstance(widget, SgTagsEditorWidget):
			widget.add_tag
		elif isinstance(widget, QtGui.QComboBox):
			if value in (None,'',' ','  ','   '):
				widget.setCurrentIndex(0)
			else:
				qth.setComboValue(widget, value, blockSignals=None, addMissing=True)
		else:
			qth.setValue2(widget, value)

		widget._defaultValue = value

	# --------------------------------------------------------------------------
	# SAVE FORM

	def values(self):
		values = {}
		changedValues = {}
		for name, widget in self.widgets.items():
			if isinstance(widget, lineEdit2.FunkyLineEdit):
				if not widget.validate(showMessage=True):
					return {}
			onOffCheckBox = getattr(self.gui, 'cb_'+name, None)
			if onOffCheckBox:
				if onOffCheckBox.isChecked():
					values[name] = qth.getValue(widget)
			elif isinstance(widget, SgTagsEditorWidget):
				values[name] = c.TAG_SEPARATOR.join(widget.get_value())
			elif isinstance(widget, TagEditor3):
				values[name] = c.TAG_SEPARATOR.join(widget.tags())
			elif hasattr(widget, 'getValue'):
				values[name] = widget.getValue()
			else:
				try:
					values[name] = qth.getValue(widget)
				except Exception as err:
					print('Error on widget w_%s: %s' % (name, repr(err)))

		if not self._initialValues:
			warnings.warn('_initialValues is None? Has anything been loaded in the form yet?')
			return

		for k,v in values.items():
			if k not in self._initialValues:
				warnings.warn('key not found in _initialValues: %s' % k)
				continue
			if v != self._initialValues[k]:
				if not (self._initialValues[k] is None and v==''):
					changedValues[k] = v
##		import pprint
				##		pprint.pprint(changedValues)
		return values

# Haven't decided 100% yet, but formWidget should probably just return its
# values, and have Form figure out what has changed
##	def changedValues(self):
##		changedValues =	{}
##		currentValues = self.values()
##		for k, v in currentValues.items():
##			if self._initialValues[k] != v\
##			   and (self._initialValues[k] not in ('',None) and v not in ('',None)):
##				changedValues[k] = v
##		return changedValues

	def emitChanged(self):
		if not self._loadingForm:
			values = self.values()
			self.formChanged.emit(self.values())


	def showPopupMessage(self, text, timeout=2000, force=False):
		from qshot.qt.gpl.message import PopupMessageWidget
		if self._popupMessageWidget:
			self._popupMessageWidget.hide()
			self._popupMessageWidget.deleteLater()
		if isinstance(text, (list, tuple)):
			text = '<br>'.join(text)
		self._popupMessageWidget = PopupMessageWidget(self)
		self._popupMessageWidget.showMessage(text, timeout=timeout)
		pos = self.x()+self.width()-20 - self._popupMessageWidget.width()
		self._popupMessageWidget.updatePosition(QtCore.QPoint(pos,0))

	##	if self.pconfig.HOTKEYS:
	##		hotkey = self.pconfig.CONFIG.get(name,
	##	                    self.pconfig.CONFIG.get('f_'+name, {})).get('hotkey')
	##
	##		if hotkey:
	##			def focusBunny(widget):
	##				widget.setFocus()
	##			action = QtGui.QAction(DADDY)
	##			action.setShortcut(hotkey)
	##			action.triggered[bool].connect(lambda x, w=widget: focusBunny(w)) # pyobfuscate
	##			DADDY.addAction(action)

	def _connectWidgetsToSave(self):
		"""Adapted from messy ugly ShotDetails` - trying to clean up this damn mess"""
		import qshot.entities.shot.form_old.shitform_widgets as details_widgets
		from qshot.gui.widgets.tagEditor import TagEditor3
		import qshot.qt.widgets.auto_resizing_text_edit as auto_resizing_text_edit
		from qshot.qt.widgets.lineEdit2 import FunkyLineEdit

		for name, widget in self.widgets.items():
			if isinstance(widget, (details_widgets.ComboBox,
		                           QtGui.QSpinBox,
		                           QtGui.QDoubleSpinBox)):
				# The ComboBox custom widgets emits signals for changes to lineEdit as well.
				# Use this for all editable combos
				# do we need editFinished or does it emit currentIndexChanged
				print('Connect form combo ' + widget.objectName())
				widget.valueChanged.connect(lambda *x: self.emitChanged())

			elif isinstance(widget, QtGui.QComboBox):
				print('Connect standard combo ' + widget.objectName())
				widget.currentIndexChanged[str].connect(lambda *x: self.emitChanged())

			elif isinstance(widget, FunkyLineEdit):
					print('Connect FunkyLineEdit ' + widget.objectName())
					widget.funkyTextDone_notTested.connect(lambda: self.emitChanged())

			elif isinstance(widget, (details_widgets.CompletionTextEdit,
		                             details_widgets.LineEdit)):
				print('Connect custom lineEdit ' + widget.objectName())
				widget.looseFocus.connect(lambda: self.emitChanged())

			elif isinstance(widget, (QtGui.QCheckBox)):
				print('Connect custom checkBox ' + widget.objectName())
				widget.toggled[bool].connect(lambda *x: self.emitChanged())

			elif isinstance(widget, (TagEditor3)):
				print('Connect custom TagEditor ' + widget.objectName())
				widget.valueChanged.connect(lambda *x: self.emitChanged())

			elif isinstance(widget, auto_resizing_text_edit.AutoResizingTextEdit):
				widget.looseFocus.connect(lambda *x: self.emitChanged())

			else:#f isinstance(QtGui.QWidget) and hasattr(widget, 'setText'):
				print(TypeError("98981 - unsupported widget type: '%s' (%s)" \
			                    % (name, str(widget))))

	# Check if value has changed when widget looses focus, BEFORE emitting formChanged()
	# Not implemented, so for the time being, just make Form.saveForm() figure out
	# if anything actually has been changed
	##def widgetLostFocus(self, widget, value):
	##	"""Called when ``looseFocus`` is emitted by the EditWidgets.
	##	This fires off ``saveForm``."""
	##	key = widget.objectName()[2:]
	##	self.__debug(key)
	##
	##	if widget._defaultValue in (None, '') and value in (None,''):
	##		return
	##	if widget._defaultValue != value:
	##		self.DADDY.saveForm(widget, value)
	##	elif key == 'sm_prop_anim' and (widget._defaultValue or value):
	##		print('SKIP %s: old/new value: %s/%s' % (key, widget._defaultValue, value))

##	path_fields = dict((name[2:], widget) for name, widget in self.gui.__dict__.items() \
##                  if name.startswith('f_path'))

##	if hasattr(self.gui,'title_label'):
##		if self.multi_selected:
##			self.gui.title_label.setText('%i Projects selected'%len(rows))
##		else:
##			name, year = rows[0]['name'], rows[0]['year']
##			if year and year not in name:
##				name = '%s (%s)' % (name, year)
##			self.gui.title_label.setText(name)
##
##	self.gui.f_id.setText(','.join(map(str, [row['id'] for row in rows])))

##def set_widget_value(self, name, widget, rows):
##	if self.multi_selected:
##		values = [row[name] for row in rows]
##		multiple_values = not all([v==values[0] for v in values[1:]])
##		if multiple_values:
##			if isinstance(widget, QtGui.QLineEdit):
##				widget.setText('multiple values')
##
##			elif isinstance(widget, QtGui.QComboBox):
##				widget._QCombo_setMultiValue(widget, True)
##
##			else:
##				print('multiple_values', name, widget)
##		else:
##			if isinstance(widget, QtGui.QComboBox):
##				widget._QCombo_setMultiValue(widget, False)
##			qth.setValue(widget, rows[0][name])
##
##	else:

Form._formWidgetClass = FormWidget

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = Form(None, None)
	widget.show()
	app.exec_()