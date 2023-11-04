import qshot
from qshot.qsix import unicode, basestring, long
from qshot import api
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.spyder.icon_manager as ima
from qshot.gui.form import form_widgets
from qshot import loggers
from qshot import icons2 as qicons
LOG = loggers.getLogger(__name__)
from . import value_widget_getters
from . import value_widgets2
from . import combo as combo1


if 0:
	# ide navigation helpers
	from qshot.gui.form.form_widgets import FormLineEdit, DoubleSpinBox, FormComboBox, FormCompletionTextEdit # type: ignore
	from qshot.gui.widgets.value_widgets2 import ValueWidgetBase, SmartLineEdit # type: ignore
	ValueWidgetBase._settersAndGettersFactory
	ValueWidgetBase._getVoodooProperties

class FunkyComboBox(value_widgets2.ValueWidgetBase,
					combo1.EntityCombo3,
					):
	"""
	ComboBo that emits the same signal - ``formValueChanged`` - when the
	selection is changed (``currentIndexChanged``) AND when it is edited
	manually (``lineEdit().editingFinished``). ::

	  app = QtGui.QApplication([])
	  widget = FunkyComboBox()
	  widget.fill([
		  {'code': 'a', 'name': 'A'},
		  {'code': 'b', 'name': 'B'},
		  {'code': 'c', 'name': 'C'}])
	  widget.show()
	  app.exec_()
	"""
	formValueChanged = QtCore.pyqtSignal(object, unicode)

	_log = loggers.getLogger(__name__+'.FunkyComboBox')

	def __init__(self, parent,
	             updateListWithEdit = True,
	             firstEmpty = True,
	             displayKey = '',
	             valueKey = ''):
		assert parent is not None
		super(FunkyComboBox, self).__init__(parent=parent,
											displayKey=displayKey,
											valueKey=valueKey)
		self._log.nag('init')
		if self.lineEdit():
			self.lineEdit().editingFinished.connect(self.onLineEditChanged)
			if form_widgets.SET_STYLESHEET:
				self.lineEdit().setStyleSheet(form_widgets.css.lineEdit)
		self.currentIndexChanged[str].connect(self.onIndexChanged)
		self._updateListWithEdit = updateListWithEdit
		self._firstEmpty = firstEmpty
		self._data = None
		if form_widgets.SET_STYLESHEET:
			self.setStyleSheet(form_widgets.css.comboBox)

	def populate(self, displayKey='', valueKey='', firstEmpty=None):
		values, defaultValue = self._getVoodooProperties()
		self._values = values
		if not values:
			print('Failed to get values for %s' % self)
			return
		self.blockSignals(True)
		self.clear()
		if firstEmpty:
			self.addItem('')

		for entry in values:
			if isinstance(entry, basestring):
				self.addItem(entry)
			elif isinstance(entry, (int, float, long)):
				# Allow using int/float as value - this may need some improval...
				self.addItem(str(entry))
			else:
				self._addModelItem(entry, displayKey, valueKey)

		if isinstance(defaultValue, int):
			self.setCurrentIndex(defaultValue)

		self.blockSignals(False)
	_comboPopulate= lambda slf, *x, **xx: slf.populate(*x, **xx)

	def _finishBuild(self):
		super(FunkyComboBox, self)._finishBuild()
		#for k in ('_valueKey', '_valueKey', )
		if self.getProperty('displayKey') and not self._displayKey:
			self._displayKey = self.getProperty('displayKey')
		if self.getProperty('displayKey') and not self._displayKey:
			self._displayKey = self.getProperty('displayKey')

	def _addModelItem(self, entry, displayKey='', valueKey=''):

		displayKey = self.displayKey(displayKey)
		valueKey = self.valueKey(valueKey)
		if isinstance(entry, (basestring, int, long, float)):
			entry = {displayKey: str(entry)}

		item = QtGui.QStandardItem(entry[displayKey])
		item.setData(entry[valueKey], value_widgets2.SAVE_ROLE)
		item.setData(entry, Qt.UserRole)

		icon = entry.get('icon')
		if icon:
			if isinstance(icon, basestring):
				item.setIcon(qicons.Icon(icon).QIcon)
			else:
				item.setIcon(icon)
		self.model().appendRow(item)

	def onIndexChanged(self, value):
		text = self.currentText()
		self._log.debug(text)
		self.formValueChanged.emit(self, text)
	"""
	def onLineEditChanged(self, *x):
		# this is ugly since it's fired when looses focus; should detect enter/return KeyEvents
		text = self.lineEdit().text()
		self._log.debug(text)
		if self.lineEdit().text() not in self.getItems():
			self.formValueChanged.emit(self, self.lineEdit().text())

	def getItems(self):
		self._log.nag('')
		m = self.model()
		return [m.data(m.index(i, 0), 0) for i in range2(m.rowCount())]
	"""
	def value(self):
		selected = self._comboSelectedData()
		if isinstance(selected, dict):
			return selected[self.valueKey()]
		else:
			return selected
	_comboValue = lambda slf: slf.value()

	def condition(self, key='sm_mattepaint'):
		# todo: use contains if this is partial value; is if its same as original values
		value = self._comboValue()
		return ([key, 'is', value])
	_comboCondition = lambda slf: slf.value()

	def allData(self):
		data = []
		model = self.model()
		for i in range(model.rowCount()):
			if i==0 and self._firstEmpty:
				continue
			data.append(model.index(i, 0).data(Qt.UserRole))
		return data
	_comboAllData = lambda slf: slf.allData()

	def selectedData(self):
		data = {}
		item = self.selectedItem()
		if not item is None:
			data = item.data(Qt.UserRole)
			if not data:
				data = item.data(Qt.DisplayRole)
			if not isinstance(data, dict):
				data = {'value': data}
		return data
	_comboSelectedData = lambda slf: slf.selectedData()

	def displayKey(self, displayKey=''):
		displayKey = displayKey or self._displayKey
		if not displayKey:
			displayKey = 'code'
		return displayKey

	def valueKey(self, valueKey=''):
		return (valueKey or self._valueKey) or self.displayKey()