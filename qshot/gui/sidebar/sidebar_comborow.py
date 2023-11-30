import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.widgets.checkBoxCombo2015 as checkBoxCombo2015 # deprecating checkBoxCombo2015
#                                                                I think we should try to deprecate it soon - Sep, 2021
#                                                                Still planning to do this - Nov 2023. Very soon now...
import qshot.qt.widgets.checkBoxCombo as newCombo
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2
from qshot.qsix import basestring
LABEL_WIDTH = 65 # move to config

from qshot import loggers
LOG = loggers.getLogger('SIDEBAR.combo_row')
NEW_COMBO = False # need more work on this
# He wrote in a comment, 4 years ago... 


class SecretClickLabel(QtGui.QLabel):
	"""Label with mouseover. Not in use"""
	checkStateChanged = QtCore.pyqtSignal(bool)
	def __init__(self, parent, parentName):
		super(SecretClickLabel, self).__init__(parent)
		self.setMouseTracking(True)
		self.checkState = False
		qshot.qt.setStrictObjectName(self, parentName+'/clickLabel')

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
	def __init__(self, parent):
		super(SearchShatButt, self).__init__(parent)
		self.setMouseTracking(True)
		self.setText('x')

	def enterEvent(self, event):
		self.setStyleSheet('color:orange')

	def leaveEvent(self, event):
		self.setStyleSheet('')


class OperatorButton(qtw.PushButton):

	def mouseReleaseEvent(self, event):
		LOG.nag2('')
		super(OperatorButton, self).mouseReleaseEvent(event)
		self.setShit()

	def setShit(self, force=False):
		LOG.nag2('')
		if self.isChecked():
			self.setIcon(qicons.view.equal_not.QIcon)
		elif force:
			self.setIcon(qicons.view.equal.QIcon)
		else:
			self.setIcon(qicons.gui.transparent.QIcon)


class ClearableComboWidget(QtGui.QWidget):
	currentIndexChanged = QtCore.Signal(int)

	def __init__(self, parent,
	             labelText = '',
	             comboValues=None,
	             labelWidth = LABEL_WIDTH,
	             comboWidth = 135,
	             comboViewWidth = 200,
	             showClearButton=True,
	             showOperatorButton=True,
	             firstEmpty = True,
	             operator = None,
	             checkableCombo = False,
	             editableCombo = False,
	             parentName = '',
	             code = '',
				 ):
		super(ClearableComboWidget, self).__init__(parent)
		for k,v in locals().copy().items():
			if k!='self':
				self.__dict__['_'+k] = v
		self.DICT = self.__dict__
		self._labelWidth = labelText
		self._labelText = labelText
		self._labelText = labelText
		self._checkableCombo = checkableCombo
		self._editableCombo = editableCombo

		objectName = '%s/clearCombo-%s' % (parentName, labelText)
		qshot.qt.setStrictObjectName(self, objectName)
		self.is_not = False
		self._operators = operator or ['is','is_not']
		self.operator = self._operators[0]

		layout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		layout.setMargin(0)
		layout.setSpacing(0)
		self.setLayout(layout)

		self.label = SecretClickLabel(self, parentName=objectName)
		self.label.setObjectName('%s-SecretClickLabel' % objectName)
		self.label.setText(labelText+'  ')

		self.label.setFixedSize(labelWidth, 15)
		self.label.setAlignment(Qt.AlignRight|Qt.AlignBottom)
		layout.addWidget(self.label)

		# Build the combo
		self.combo = self._buildComboBox(comboValues, comboWidth, firstEmpty)
		self.combo.setObjectName('%s-QCombo' % objectName)
		self.combo.WIDTH = comboWidth + 15
		self.combo.setFixedWidth(self.combo.WIDTH)
		if comboViewWidth:
			self.combo.view().setMinimumWidth(200)
		layout.addWidget(self.combo)

		# BUG @934820: Several args implemented but dont work properly yet
		# (checkableCombo, negate/showOperatorButton) - gui elelemnts should be hidden
		self.clearButton = \
		    qtw.PushButton(self,
		                   text = 'x' if showClearButton else '',
		                   clicked = lambda x: self.clearSelection() if showClearButton else None,
		                   enabled = showClearButton,
		                   parentLayout = layout,
		                   objectName = '%s-ComboClearButton' % objectName,
		                   flat = True,
		                   fixedSize = (15, 20),
		                   noFocus=True,
						   visible=False)

		# operator button (is / is_not)
		self.operatorButton = OperatorButton(self,
		                                     clicked = lambda x: self.setOperator(x) if showOperatorButton else None,
		                                     flat = True,
		                                     enabled = showOperatorButton,
		                                     fixedSize = (15, 20),
		                                     parentLayout = layout,
		                                     objectName='%s-OperatorButton' % objectName,
		                                     checkable = True)
		self.operatorButton.setStyleSheet('QPushButton:checked{background-color:transparent}')


	def __repr__(self):
		return '<%s at %s>' % (self.objectName(), hex(id(self)))

	def setComboData(self, comboValues):
		if NEW_COMBO:
			self.combo._clearCheckableCombo()
		else:
			self.combo.clear()
		comboValues2 = newCombo.makeComboEntries(comboValues)
		self.combo.addItems(comboValues2)

	def _buildComboBox(self, comboValues, comboWidth, firstEmpty):
		objname = self.objectName()
		count = len(comboValues)
		if self._checkableCombo:
			# Build a funky checkable QComboBox
			#
			if NEW_COMBO:
				self.combo = combo = newCombo.setup(self, comboValues)
			else:
				self.combo = combo = checkBoxCombo2015.setup(self, comboValues) # deprecating checkBoxCombo2015
			combo.checkStateChanged.connect(
			    lambda entries: self.setClearButtonVisibility(state=len(entries)>0))
			combo.finishedEditing.connect(
			    lambda entries: self.onChanged())
			self.setComboData(comboValues)
		else:
			# Build a regular QComboBox
			self.combo = combo = QtGui.QComboBox(self)
			self.combo.setEditable(self._editableCombo) # doesn't work?
			combo.setFocusPolicy(Qt.NoFocus)
			##combo.setSizeAdjustPolicy(QtGui.QComboBox.AdjustToContentsOnFirstShow)
			if comboValues:
				if comboValues[0]!='' and firstEmpty:
					combo.addItem('')
					count += 1
				for v in comboValues:
					if isinstance(v, dict):
						combo.addItem(v['code'], v)
					else:
						if v not in (None,''):
							combo.addItem(v)
				combo.currentIndexChanged.connect(lambda *x: self.onChanged())
				combo.currentIndexChanged.connect(lambda *x: self.setClearButtonVisibility())

		height = count * 13
		if height > 666:
			height = 666
		combo.view().setMinimumHeight(height)

		if comboWidth:
			combo.setMinimumWidth(comboWidth)
			combo.setMaximumWidth(comboWidth)
		combo.sizePolicy().setHorizontalPolicy(QtGui.QSizePolicy.Expanding)

		return combo

	def setValue(self, value, blockSignals=False, setClearButton=True):
		if isinstance(self.combo, checkBoxCombo2015.CheckBoxCombo): # deprecating checkBoxCombo2015
			value = value or []
			if isinstance(value, basestring):
				# Only seen this happen when switching from old style to checkable combos
				# Gues we should support this in any case
				words = [value]
			elif isinstance(value, (list,tuple)) and all([isinstance(x, basestring) for x in value]):
				words = value
			else:
				words = [x.get('name', x['code']) for x in value]
			# todo: check that `words` actually exist in combo
			self.combo.setCheckState(words, setText=True)
		else:# GO TO HELL
			if NEW_COMBO:
				self.combo._setCheckboxComboValues(value, blockSignals)
			elif value:
				if isinstance(value, basestring):
					qshot.RAISE_HELL('ClearableComboWidget value given as string')
				elif isinstance(value, bool):
					qshot.RAISE_HELL('ClearableCOmboWidget value given as True/False')
				else:
					value = value.get('name', value['code'])
				# new style asset combo - 2.5.3: setComboValue bugfix
				qth.setComboValue(self.combo, value,
					              blockSignals,
					              addMissing = False)
			else:
				# Set combo to None - we'll just assume first item is empty
				qth.setComboValue(self.combo, 0,
					              blockSignals,
					              addMissing = False)

		if setClearButton and blockSignals:
			self.setClearButtonVisibility()

	def getValue(self): # 2.5 itemData refactor 2015-09-10
		if self._checkableCombo:
			values = self.combo.getCheckedData()
			return values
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
		LOG.nag('')
		value = qth.getComboValue(self.combo)
		return value not in (None, [], '')

	def onChanged(self, i=None, blockSignals=False):
		LOG.nag('')
		if i is None:
			i = self.combo.currentIndex()
		self.setClearButtonVisibility()
		if not blockSignals:
			self.currentIndexChanged.emit(i)

	def clearSelection(self, blockSignals=False):
		if self._checkableCombo:
			self.combo.setValues([], True)
		else:
			qth.setComboValue(self.combo, 0, True)
		self.setClearButtonVisibility(False)
		self.onChanged(None, blockSignals)

	def setOperator(self, state, blockSignals=False, setChecked=False):
		LOG.nag('')
		if setChecked:
			self.operatorButton.blockSignals(True)
			self.operatorButton.setChecked(state)
			self.operatorButton.blockSignals(False)
		self.operator = self._operators[state]
		self.operatorButton.setShit()
		self.operatorButton.repaint()
		if not blockSignals:
			self.onChanged()

	def setClearButtonVisibility(self, state=None):
		LOG.nag2('')
		if state is None:
			state = self.isActive()
		if state:
			self.clearButton.setEnabled(True)
			self.clearButton.setText('x')
			#if not self.combo.WIDTH:
			#	self.combo.WIDTH = self.combo.width()
			self.combo.setMinimumWidth(self.combo.WIDTH-15)
			#self.combo.setMaximumWidth(self.combo.WIDTH-17)
			self.clearButton.show()
		else:
			self.clearButton.setEnabled(False)
			self.clearButton.setText('')
			self.combo.setMinimumWidth(self.combo.WIDTH)
			#self.combo.setMaximumWidth(self.combo.WIDTH)
			self.clearButton.hide()

	def enterEvent(self, event):
		LOG.nag2('')
		self.operatorButton.setShit(True)

	def leaveEvent(self, event):
		LOG.nag2('')
		self.operatorButton.setShit()