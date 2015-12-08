from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.loggers as loggers
import qshot.icons2 as qicons
_LOGNAME = loggers.get_logname(__file__)
import qshot.qt.qtwidgets as qtw
LABEL_WIDTH = 65 # move to config

class SecretClickLabel(QtGui.QLabel):
	"""Label with mouseover. Not in use"""
	checkStateChanged = QtCore.pyqtSignal(bool)
	def __init__(self, parent):
		super(SecretClickLabel, self).__init__(parent)
		self.setMouseTracking(True)
		self.checkState = False

	def mouseReleaseEvent(self, event):
		super(SecretClickLabel, self).mouseReleaseEvent(event)
		if self.checkState:
			self.setStyleSheet('color:orange')
		else:
			self.setStyleSheet('color:yellow')
		self.checkState = not self.checkState
		self.checkStateChanged.emit(self.checkState)

	def mousePressEvent(self, event):
		super(SecretClickLabel, self).mousePressEvent(event)
		self.setStyleSheet('color:%s' % ['yellow','orange'][self.checkState])

	def enterEvent(self, event):
		if not self.checkState:
			self.setStyleSheet('color:orange')

	def leaveEvent(self, event):
		if not self.checkState:
			self.setStyleSheet('')


class SearchShatButt(QtGui.QPushButton):
	#_debug = loggers.register_logger(_LOGNAME+'.SearchShatButt').debug
	def __init__(self, parent):
		super(SearchShatButt, self).__init__(parent)
		self.setMouseTracking(True)
		self.setText('x')

	def enterEvent(self, event):
		self.setStyleSheet('color:orange')

	def leaveEvent(self, event):
		self.setStyleSheet('')


class OperatorButton(qtw.PushButton):
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.OperatorButton')
##	def __init__(self, parent):
##		super(OperatorButton, self).__init__(parent)

	def mouseReleaseEvent(self, event):
		self._debug('')
		super(OperatorButton, self).mouseReleaseEvent(event)
		self.setShit()

	def setShit(self, force=False):
		self._debug('')
		if self.isChecked():
			self.setIcon(qicons.view.equal_not.QIcon)
		elif force:
			self.setIcon(qicons.view.equal.QIcon)
		else:
			self.setIcon(qicons.gui.transparent.QIcon)


class ClearableComboWidget(QtGui.QWidget):
	currentIndexChanged = QtCore.Signal(int)
	_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('sidebar.ClearableComboWidget')

	def __init__(self, parent,
	             labelText = '',
	             comboValues=None,
	             labelWidth = LABEL_WIDTH,
	             comboWidth = None,
	             showClearButton=True,
	             showOperatorButton=True,
	             firstEmpty = True,
	             operator = None,
	             objectName = 'ClearableComboWidget',
	             code = ''):
		super(ClearableComboWidget, self).__init__(parent)
		for k,v in locals().items():
			if k!='self':
				self.__dict__['_'+k] = v
		self.DICT = self.__dict__
		self._labelWidth = labelText
		self._labelText = labelText
		self._labelText = labelText
		self._debug2("ClearableComboWidget '%s'" % labelText)
		self.setObjectName('%s-ClearableComboWidget' % objectName)
		self.is_not = False
		self._operators = operator or ['is','is_not']
		self.operator = self._operators[0]

		layout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		layout.setMargin(0)
		layout.setSpacing(0)
		self.setLayout(layout)

		self.label = SecretClickLabel(self)
		self.label.setObjectName('%s-SecretClickLabel' % objectName)
		self.label.setText(labelText+'  ')

		self.label.setFixedSize(labelWidth, 15)
		self.label.setAlignment(Qt.AlignRight|Qt.AlignBottom)
		layout.addWidget(self.label)

		# task assignee combo
		self.combo = self._buildComboBox(comboValues, comboWidth, firstEmpty)
		self.combo.setObjectName('%s-QCombo' % objectName)
		self.combo.WIDTH = comboWidth
		layout.addWidget(self.combo)

		self.clearButton = qtw.PushButton(
		    self, text = 'x',
		    clicked = lambda x: self.clearSelection(),
		    parentLayout = layout,
		    objectName = '%s-clearButton' % objectName,
		    flat = True, fixedSize = (15, 20), noFocus=True,)
		self.clearButton_ID = id(self.clearButton)

##		self.clearButton.setObjectName('%s-clearButton' % objectName)
##		self.clearButton_ID = id(self.clearButton)
##		self.clearButton.setText('x')
##		#self.clearButton.hide()
##		self.clearButton.clicked.connect(lambda *x: self.clearSelection())

		# operator button ( is / is_not )
		self.operatorButton = OperatorButton(self,
		                                     clicked = lambda x: self.setOperator(x),
		                                     flat = True, fixedSize = (15, 20),
		                                     parentLayout = layout,
		                                     objectName='%s-OperatorButton' % objectName,
		                                     checkable = True)
		#self.operatorButton.clicked.connect(lambda x: self.setOperator(x))
		self.operatorButton.setStyleSheet('QPushButton:checked{background-color:transparent}')

##		for but in (self.clearButton, self.operatorButton):
##			but.setFixedSize(15, 20)
##			but.setFlat(True)
##			layout.addWidget(but)

	def __repr__(self):
		return super(ClearableComboWidget, self).__repr__() \
		       + ' - ' + self._objectName


	def _buildComboBox(self, comboValues, comboWidth, firstEmpty):
		class Combo(QtGui.QComboBox):
			def __repr__(self):
				return super(ClearableComboWidget, self).__repr__() + ' - ' + self.objectName()

		objname = self.objectName()
		combo = QtGui.QComboBox(self)
		combo.setFocusPolicy(Qt.NoFocus)
##		combo.setSizeAdjustPolicy(QtGui.QComboBox.AdjustToContentsOnFirstShow)
		if comboValues:
			count = len(comboValues)
			if comboValues[0]!='' and firstEmpty:
				combo.addItem('')
				count += 1
			for v in comboValues:
				if isinstance(v, dict):
					combo.addItem(v['code'], v)
				else:
					if v not in (None,''):
						combo.addItem(v)
			height = count * 13
			if height > 666:
				height = 666
			combo.view().setMinimumHeight(height)
		if comboWidth:
			combo.setMinimumWidth(comboWidth)
			combo.setMaximumWidth(comboWidth)
		self.setToolTip(str(height))
		combo.sizePolicy().setHorizontalPolicy(QtGui.QSizePolicy.Expanding)

		combo.currentIndexChanged.connect(lambda *x: self.onChanged())
		combo.currentIndexChanged.connect(lambda *x: self.setClearButtonVisibility())
		return combo

	def setValue(self, value, blockSignals=False, setClearButton=True):#, skipMissing=False):
		if isinstance(value, dict):
			# newstyle asset combo - 2.5.3: setComboValue bugfix
			qth.setComboValue(self.combo,
			             value.get('name',value['code']),
			             blockSignals, skipMissing=True)
		if setClearButton and blockSignals:
			self.setClearButtonVisibility()

	def getValue(self): # 2.5 itemData refactor 2015-09-10
		index = self.combo.currentIndex()
		itemData = self.combo.itemData(index)
		itemText = self.combo.itemText(index)
		currentText = self.combo.currentText()
		if itemText != currentText:
			itemText # breakpoint 2015-09-10
		# goddamn bug on take page
		if not itemData and itemText:
			return itemText
		return itemData

	def isActive(self):
		self._debug2('')
		value = qth.getComboValue(self.combo)
		return value not in (None, [], '')

	def onChanged(self, i=None):
		self._debug2('')
		if i is None:
			i = self.combo.currentIndex()
		self.setClearButtonVisibility()
		self.currentIndexChanged.emit(i)

	def clearSelection(self):
		self.combo.blockSignals(True)
		self.combo.setCurrentIndex(0)
		self.combo.blockSignals(False)
		self.setClearButtonVisibility()
		self.onChanged()

	def setOperator(self, state, blockSignals=False, setChecked=False):
		self._debug2('')
		if setChecked:
			self.operatorButton.blockSignals(True)
			self.operatorButton.setChecked(state)
			self.operatorButton.blockSignals(False)
		self.operator = self._operators[state]
		self.operatorButton.setShit()
		self.operatorButton.repaint()
		if not blockSignals:
			self.onChanged()

	def setClearButtonVisibility(self, *x):
		self._debug3('')
		if self.isActive():
			if not self.combo.WIDTH:
				self.combo.WIDTH = self.combo.width()
			self.combo.setMinimumWidth(self.combo.WIDTH-17)
			self.combo.setMaximumWidth(self.combo.WIDTH-17)
			self.clearButton.show()
		else:
			self.combo.setMinimumWidth(self.combo.WIDTH)
			self.combo.setMaximumWidth(self.combo.WIDTH)
			self.clearButton.hide()

	def enterEvent(self, event):
		self._debug3('')
		self.operatorButton.setShit(True)

	def leaveEvent(self, event):
		self._debug3('')
		self.operatorButton.setShit()