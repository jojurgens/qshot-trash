from __future__ import print_function
from  qshot.qsix import long, basestring

import qshot as qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as _qicons
from qshot import loggers
from qshot.qsix import basestring
from qshot.qsix import long
from qshot.qsix import range2

LOG = loggers.getLogger(__file__)


class EntityCombo3(QtGui.QComboBox):
	"""
	A QComboBox that supports Qshot entity data. This is a much improved version
	of ``qshot.gui.widgets.EntityCombo`` - though only used by TaskFilters
	artistCombo at this point
	"""
	signal_combo_changed = QtCore.Signal(object)
	comboSelectionChanged = QtCore.Signal(object)
	_log = LOG
	def __init__(self, parent, data=None, key='id', displayKey='name',
				 firstEmpty=True, objectName=''):
		if parent==-1:
			parent = None
		else:
			assert parent is not None
		if qshot.DEBUGMODE: self.DICT = self.__dict__
		QtGui.QComboBox.__init__(self, parent)

		if objectName:
			self.setObjectName(objectName)

		self.key = key
		self._displayKey = displayKey
		self._firstEmpty = firstEmpty

		self.currentIndexChanged.connect(self._selectionChanged)
		if data:
			self.addItems(data, displayKey, firstEmpty)

	def populate(self, data, replace=True, preserveSelection=True):
		blockSignals = not self.signalsBlocked()
		if blockSignals:
			self.blockSignals(True)
		self._log.nag('')

		if preserveSelection:
			currentData = self._comboSelectedData()
		self.clear()

		if self._firstEmpty:
			self.model().appendRow(QtGui.QStandardItem(''))

		for entry in data or []:
			self._addModelItem(entry)

		if preserveSelection and currentData:
			self._comboSetValue(currentData)

		if blockSignals:
			self.blockSignals(False)
	_comboPopulate = lambda slf, *x: slf.populate(*x)

	def _addModelItem(self, entry):
		if isinstance(entry, (basestring, int, long, float)):
			entry = {self._displayKey: str(entry)}

		item = QtGui.QStandardItem(entry.get(self._displayKey,
											 entry.get('code', 'error-32610')))
		item.setData(entry, Qt.UserRole)

		icon = entry.get('icon')
		if icon:
			if isinstance(icon, basestring):
				icon =_qicons.Icon(icon).QIcon
			else:
				item.setIcon(icon)
		self.model().appendRow(item)

	def insert(self, entry):
		# get all data, sort, insert, blablabla
		self._addModelItem(entry)
	_comboInsert = lambda slf, *x: slf.insert(*x)

	def setValue(self, value, key='', blockSignals=True, append=True):
		"""Set the item and set data and stuff properly. This thing needs a refactor"""
		blocked = self.signalsBlocked()
		if blockSignals:
			self.blockSignals(True)
		if value in ('', None, 0):
			if self._firstEmpty:
				self.setCurrentIndex(0)
				self.blockSignals(blocked)
				return
			else:
				raise Exception('sldksldk')

		if isinstance(value, (basestring, int, long)):
			actualValue = None
			for x in self.allData():
				if x[self.key] == value:
					actualValue = x
			if not actualValue:
				for x in self.allData():
					if x[self._displayKey] == value:
						actualValue = x
			if actualValue:
				value = actualValue
			else:
				raise Exception('skjsoi0widi')

		key = key or self.key

		model = self.model()
		if not model.rowCount():
			self._comboPopulate([value])
			if self._firstEmpty:
				self.setCurrentIndex(1)
			else:
				self.setCurrentIndex(0)
			self.blockSignals(blocked)
			return

		gotIt = False
		for i in range2(model.rowCount()):
			index = model.index(i, 0)
			if isinstance(value, basestring):
				text = index.data(Qt.DisplayRole)
				if text == value:
					gotIt = True
					break
			else:
				data = index.data(Qt.UserRole)
				if data and data[key] == value[key]:
					gotIt = True
					break
		if gotIt:
			self.setCurrentIndex(i)
		else:
			if append:
				self._comboInsert(value)
				self._comboSetValue(value, key, blockSignals)
				self.blockSignals(blocked)
				return
			else:
				raise Exception('asdasd')
		self.blockSignals(blocked)
	_comboSetValue = lambda slf, *x, **xx: slf.setValue(*x, **xx)

	def selectedItem(self):
		model = self.model()
		current = self.currentIndex()
		return model.index(current, 0)

	def selectedData(self):
		item = self.selectedItem()
		if item:
			return item.data(Qt.UserRole)
		else:
			return {}

	_comboSelectedData = lambda slf: slf.selectedData()

	def allData(self):
		data = []
		model = self.model()
		for i in range2(model.rowCount()):
			if i==0 and self._firstEmpty:
				continue
			data.append(model.index(i, 0).data(Qt.UserRole))
		return data
	_comboAllData = lambda slf: slf.allData()

	def _selectionChanged(self, idx):
		data = self._comboSelectedData()
		self.signal_combo_changed.emit(data)
		self.comboSelectionChanged.emit(data)

def _demo():
	_DEMODATA = [
		{'active': 1, 'shortname': u'David.b',    'id': 913},
		{'active': 1, 'shortname': u'Joachim B.', 'id': 974},
		{'active': 1, 'shortname': u'Mads',       'id': 898},
		{'active': 0, 'shortname': u'Sondre',     'id': 835},
		{'active': 1, 'shortname': u'Stine.S',    'id': 984},
		{'active': 1, 'shortname': u'William',    'id': 909},
		{'active': 1, 'shortname': u'Yaprak',     'id': 43}]

	qapp = QtGui.QApplication([])
	widget = EntityCombo3(-1, key='id', displayKey='shortname')
	widget._comboSetValue({'shortname': u'BObbY', 'id': 666})
	widget._comboPopulate(_DEMODATA)
	widget._comboSetValue('Yaprak')
	#widget._comboSetValue(984)
	#widget._comboSetValue('')
	def onSelectionChanged(x):
		print(x)
	widget.comboSelectionChanged.connect(onSelectionChanged)
	widget.show()
	qapp.exec_()

if __name__=='__main__':
	_demo()