from qshot.qt import QtCore,Qt,QtGui
import qshot.config_tasks as cnft


class StatusMenuNEW(QtGui.QMenu):
	signal_status_changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, statuses=None, firstEmpty=True):
		super(StatusMenuNEW, self).__init__(parent)
		self._statuses = []
		self._actions = {}
		self._currentAction = None
		self._blockSignals = False
		if statuses:
			self.addStatuses(statuses, firstEmpty)

	def addStatuses(self, statuses, firstEmpty=True):
		if firstEmpty:
			statuses = statuses[:]
			statuses.insert(0, {})

		for i, st in enumerate(statuses):
			if not st:
				continue
			if not isinstance(st, cnft.Status):
				statuses[i] = cnft.STATUSES[st]
		self._statuses = statuses

		ag = QtGui.QActionGroup(self, exclusive=True)
		for st in statuses:
			if not st:
				a = ag.addAction(QtGui.QAction('', self, checkable=False))
				a.STATUS = None
				self._actions[None] = a

			else:
				a = ag.addAction(QtGui.QAction(st.name, self, checkable=True))
				a.STATUS = st
				a.setIcon(st.icon.getQIcon())
				self._actions[st.code] = a

			a.triggered[bool].connect(lambda x, ac=a: self.somethingSelected(ac))
			self.addAction(a)

	def checkedAction(self):
		for ac in self._actions.values():
			if ac.isChecked():
				return ac

	def checkedStatus(self):
		ac = self.checkedAction()
		return ac.STATUS

	def getValue(self):
		return self.checkedStatus()

	def setChecked(self, status):
		if not status:
			self.setCheckable(False)
			return
		else:
			self.setCheckable(True)

		if not isinstance(status, cnft.Status):
			status = cnft.STATUSES[status]
		self._actions[status.code].setChecked(True)

	def setCheckable(self, state):
		for key, ac in self._actions.items():
			if key:
				ac.setCheckable(state)

	def somethingSelected(self, action):
		if self._blockSignals:
			return
		self._currentAction = action
		self._blockSignals = True
		if not action.STATUS:
			self.setCheckable(False)
		else:
			self.setCheckable(True)
			action.setChecked(True)
		self._blockSignals = False
		#if action.STATUS
		self.signal_status_changed.emit(action.STATUS)

##	def showEvent(self, event):
##		if self.checkedAction():
##			self

class StatusMenuButton(QtGui.QPushButton):
	signal_status_changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, statuses=None, currentStatus='', firstEmpty=True):
		super(StatusMenuButton, self).__init__(parent)

		self._menu = StatusMenuNEW(self, statuses, firstEmpty)
		self.setMenu(self._menu)

		if currentStatus:
			if isinstance(currentStatus, basestring):
				currentStatus = cnft.STATUSES[currentStatus]
			self._menu.setChecked(currentStatus)
			self.setText(currentStatus.name)
			self.setIcon(currentStatus.icon.getQIcon())

		self._menu.signal_status_changed.connect(self.onStatusChanged)

	def addStatuses(self, statuses):
		self._menu.addStatuses(statuses)

	def onStatusChanged(self, status):
		if not status:
			self.setText('')
			self.setIcon(QtGui.QIcon())
		else:
			self.setText(status.name)
			self.setIcon(status.icon.getQIcon())
		self.signal_status_changed.emit(status)

	def getValue(self):
		return self._menu.checkedStatus()

	def setValue(self, status):
		return self._menu.setChecked(status)



##if __name__=='__main__':
##	def onStatusChanged(status):
##		butt.setText(status.name)
##		butt.setIcon(status.icon.getQIcon())
##
##	app = QtGui.QApplication([])
##	butt = StatusMenuButton(None, ['ip','apr','Final'], 'ip')
####	menu = StatusMenuNEW(None, ['ip','apr','Final'])
####	menu.setChecked('ip')
####	butt.setMenu(menu)
####	butt.setIcon(menu.checkedStatus().icon.getQIcon())
####	menu.signal_status_changed.connect(onStatusChanged)
##	butt.show()
##	app.exec_()


if __name__=='__main__':
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	widget = StatusMenuButton(None, ['ip','apr','Final'], 'ip')
	label = QtGui.QLabel(str(widget.getValue()))
	layout.addWidget(widget)
	layout.addWidget(label)
	widget.signal_status_changed.connect(lambda x: label.setText(str(x)))
	mainWidget.show()
	app.exec_()

