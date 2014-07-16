from qshot.qt import QtCore,Qt,QtGui
import qshot.config_tasks as cnft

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
		for ac in self._actions.values():
			if ac.isChecked():
				return ac

	def checked(self):
		ac = self.checkedAction()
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
			if not isinstance(v, cnft.Status):
				values[i] = cnft.STATUSES[v]
		return values


class StatusMenuButton(QtGui.QPushButton):
	signal_status_changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, statuses=None, currentStatus='', firstEmpty=True):
		super(StatusMenuButton, self).__init__(parent)

		self._menu = StatusRadioMenu(self)#, statuses, firstEmpty)
		self.setMenu(self._menu)

		if statuses:
			self.addItems(statuses)

		if currentStatus:
			if isinstance(currentStatus, basestring):
				currentStatus = cnft.STATUSES[currentStatus]
			self._menu.setChecked(currentStatus)
			self.setText(currentStatus.name)
			self.setIcon(currentStatus.icon.getQIcon())

		self._menu.signal_radioMenu_changed.connect(self.onStatusChanged)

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


if __name__=='__main__':
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	widget = StatusMenuButton(None, ['ip','apr','Final'], 'ip')
	label = QtGui.QLabel(str(widget.getValue()).replace(',','\n '))
	layout.addWidget(widget)
	layout.addWidget(label)
	widget.signal_status_changed.connect(lambda x:
	                                    label.setText(str(x).replace(',','\n ')))
	mainWidget.show()
	app.exec_()

