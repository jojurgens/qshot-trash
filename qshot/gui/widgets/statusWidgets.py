from __future__ import print_function
import qshot
from qshot.qt import QtCore, Qt, QtGui, QApplicationContext
import qshot.config.tasks as config_tasks

class RadioMenu(QtGui.QMenu):
	signal_radioMenu_changed = QtCore.pyqtSignal(object)

	def __init__(self, parent):
		super(RadioMenu, self).__init__(parent)
		self._items = []
		self._actions = {}
		self._currentAction = None
		self._blockSignals = False

	def addItems(self, items, firstEmpty=True):
		items = self.validateItems(items)
		if firstEmpty:
			items = items[:]
			items.insert(0, {})

		for i, item in enumerate(items):
			if not item:
				continue
		self._items = items

		ag = QtGui.QActionGroup(self, exclusive=True)
		for item in items:
			if not item:
				a = ag.addAction(QtGui.QAction('', self, checkable=False))
				a.VALUE = None
				self._actions[None] = a

			else:
				a = ag.addAction(QtGui.QAction(item.name, self, checkable=True))
				a.VALUE = item
				a.setIcon(item.icon.getQIcon())
				self._actions[item.code] = a

			a.triggered[bool].connect(lambda x, ac=a: self.somethingSelected(ac))
			self.addAction(a)

	def validateItems(self, items):
		return items

	def checkedAction(self):
		if self._actions:
			for ac in self._actions.values():
				if ac.isChecked():
					return ac

	def checked(self):
		ac = self.checkedAction()
		if ac:
			return ac.VALUE

	def getValue(self):
		return self.checked()

	def setChecked(self, value):
		value = self.validateItems([value])[0]
		if not value:
			self.setCheckable(False)
			return
		else:
			self.setCheckable(True)

		self._actions[value.code].setChecked(True)

	def setCheckable(self, state):
		for key, ac in self._actions.items():
			if key:
				ac.setCheckable(state)

	def somethingSelected(self, action):
		if self._blockSignals:
			return
		self._currentAction = action
		self._blockSignals = True
		if not action.VALUE:
			self.setCheckable(False)
		else:
			self.setCheckable(True)
			action.setChecked(True)
		self._blockSignals = False
		self.signal_radioMenu_changed.emit(action.VALUE)



class StatusRadioMenu(RadioMenu):
	def validateItems(self, values):
		for i, v in enumerate(values):
			if not v:
				continue
			if not isinstance(v, config_tasks.Status):
				values[i] = config_tasks.STATUSES.get(v)
		return values


class StatusMenuButton(QtGui.QPushButton):
	signal_status_changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, statuses=None, currentStatus='', firstEmpty=True):
		super(StatusMenuButton, self).__init__(parent)
		self.setLayoutDirection(Qt.LeftToRight)

		self._menu = StatusRadioMenu(self)#, statuses, firstEmpty)
		self.setMenu(self._menu)

		if statuses:
			self.addItems(statuses)

		if currentStatus:
			if isinstance(currentStatus, basestring):
				currentStatus = config_tasks.STATUSES[currentStatus]
			self._menu.setChecked(currentStatus)
			self.setText(currentStatus.name)
			self.setIcon(currentStatus.icon.getQIcon())

		self._menu.signal_radioMenu_changed.connect(self.onStatusChanged)

		self.setStyleSheet('background-repeat:no-repeat;'
		                   'background-position:left top')

	def addItems(self, statuses):
		self._menu.addItems(statuses)

	def onStatusChanged(self, status):
		if not status:
			self.setText('')
			self.setIcon(QtGui.QIcon())
		else:
			self.setText(status.name)
			self.setIcon(status.icon.getQIcon())
		self.signal_status_changed.emit(status)

	def getValue(self):
		return self._menu.getValue()

	def setValue(self, status):
		return self._menu.setChecked(status)


class DataCombo(QtGui.QComboBox):
	signal_combo_changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, data=None, display_key='name', first_empty=True):
		assert parent is not None
		QtGui.QComboBox.__init__(self, parent)
		self.DICT = self.__dict__

		self.data = data
		self.display_key = display_key
		self.first_empty = first_empty

		self.currentIndexChanged.connect(self.onChanged)
		if data:
			self.addItems(data, display_key, first_empty)

	def addItems(self, data, display_key=None, first_empty=None):
		self.clear()
		self.data = data
		if display_key is not None:
			self.display_key = display_key
		if first_empty is not None:
			self.first_empty = first_empty

		self.blockSignals(True)
		if self.first_empty:
			super(DataCombo, self).addItem('')

		for item in data:
			self.addItem(item)
		self.blockSignals(False)


	def addItem(self, item):
		if 'icon' in item:
			try:
				icon = item.icon.getQIcon()
			except:
				icon = qicons.Icon(item['icon']).getQIcon()
			super(DataCombo, self).addItem(icon, item[self.display_key])
		else:
			super(DataCombo, self).addItem(item[self.display_key])


	def onChanged(self, idx):
		if not self.data:
			return
		if self.first_empty and idx == 0:
			self.signal_combo_changed.emit(None)
			self.setToolTip('')
			self.setStatusTip('')
			return
		elif self.first_empty:
			idx -= 1

		self.signal_combo_changed.emit(self.data[idx])

		self.setToolTip(self.data[idx]['name'])
		self.setStatusTip(self.data[idx]['name'])

	def getValue(self):
		if not self.data:
			return None
		idx = self.currentIndex()
		if self.first_empty:
			idx -= 1
		if idx == -1:#ok
			return None
		data = self.data[idx]
		#if 'ID' in data:
		return data#

	def setValue(self, value, blockSignals=True):
		raise Exception('fuck no')
		self.blockSignals(blockSignals)
		if value in ('',None):
			if self.first_empty:
				self.setCurrentIndex(0)
				self.blockSignals(False)
				return
			else:
				raise ValueError('value is none')

		data_by_code = dict((d['code'], d) for d in self.data)
		if value in data_by_code:
			items = [self.itemText(i) for i in range(self.count())]
			for i, itemText in enumerate(items):
				if itemText==value:
					widget.setCurrentIndex(i)
					self.blockSignals(False)
					return
		raise ValueError('sdkjkdjf')



class StatusCombo(DataCombo):
	def __init__(self, parent, data=None, display_key='name',
	            first_empty=True):
		assert parent is not None
		super(StatusCombo, self).__init__(parent, display_key=display_key,
		                                  first_empty=first_empty)
		self.statuses = []
		if data:
			self.addItems(data)

	def validateStatuses(self, values):
		for i, v in enumerate(values):
			if not v:
				continue
			if not isinstance(v, config_tasks.Status):
				values[i] = config_tasks.STATUSES.get(v)
		return values

	def addItems(self, statuses):
		statuses = self.validateStatuses(statuses)
		super(StatusCombo, self).addItems(statuses)

	def setValue(self, value, blockSignals=True):
		self.blockSignals(blockSignals)
		if value in ('',None) and self.first_empty:
			self.setCurrentIndex(0)
		else:
			if self.data[0] in ('',None):
				raise ValueError('first data entry is empty')
			for i, st in enumerate(self.data):
				if st.code==value:
					if self.first_empty:
						self.setCurrentIndex(i+1)
					else:
						self.setCurrentIndex(i)
		self.blockSignals(False)


##	def getValue(self, statuses):
##		statuses = self.validateStatuses(statuses)
##		super(StatusCombo, self).addItems(statuses)



def _demo_RadioCombo():
	import qshot.icons2 as qicons
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	butt = QtGui.QPushButton('Click Me')
	layout.addWidget(butt)

	menu = RadioMenu(butt)
	values = [
	    qshot.sdict(code='help',  name='Help',  icon=qicons.icons.kukmerke),
	    qshot.sdict(code='bug',   name='Bug',   icon=qicons.icons.firebug_16),
	    qshot.sdict(code='angry', name='Angry', icon=qicons.icons.very_happy)]
	menu.addItems(values)

	butt.setMenu(menu)
	mainWidget.show()
	return mainWidget

def _demo_StatusMenuButton():
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	widget = StatusMenuButton(None, ['ip','apr','Final'], 'ip')
	label = QtGui.QLabel(str(widget.getValue()).replace(',','\n '))
	layout.addWidget(widget)
	layout.addWidget(label)
	widget.signal_status_changed.connect(lambda x:
                                        label.setText(str(x).replace(',','\n ')))
	mainWidget.show()
	return mainWidget

def _demo_StatusCombo():
	mainWidget = QtGui.QPushButton('Click Me')
	widget = StatusCombo(mainWidget)
	widget.addItems(['ip','apr','Final'])
	label = QtGui.QLabel(str(widget.getValue()).replace(',','\n '))

	def onChanged(x):
		x = str(x)
		print(x)
		label.setText(str(x).replace(',','\n '))
	widget.signal_combo_changed.connect(onChanged)

	mainWidget.show()
	return mainWidget

def _demo_DataCombo():
	import qshot.icons2 as qicons
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)

	combo = DataCombo(mainWidget)
	layout.addWidget(combo)

	values = [
	    qshot.sdict(code='help',  name='Help',  icon=qicons.icons.kukmerke),
	    qshot.sdict(code='bug',   name='Bug',   icon=qicons.icons.firebug_16),
	    qshot.sdict(code='angry', name='Angry', icon=qicons.icons.very_happy)]
	combo.addItems(values)
	mainWidget.show()
	return mainWidget

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	x = _demo_RadioCombo()
	y = _demo_DataCombo()
	z = _demo_StatusMenuButton()
	qapp.exec_()