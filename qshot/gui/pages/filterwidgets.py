import warnings
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.qt.widgets.checkBoxCombo2015 as checkBoxCombo
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.qt.qtwidgets as qtw
LABEL_WIDTH = 65 # move to config

import qshot.loggers as loggers
_info, _debug, _debug2, _debug3 = loggers._make_sidebar_loggers('SIDEBAR.FilterWidget')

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


##class Bobby:
##	"""Temp hack, gonna refactor"""
##	_none = object
##	def __init__(self, data):
##		if isinstance(data, basestring):
##			data = {'code': data}
##		self.data = data
##		self.code = data['code']
##		if 'name' not in data:
##			self.name = ' '.join([x.capitalize()
##		                          for x in self.code.split('_')])
##		else:
##			self.name = data['name']
##		self.code = data['code']
##		self.icon = None # qicons.arrow.thin_right_8
##		self.checkBox = True
##		self.id = data.get('id')
##
##	def __getitem__(self, key):
##		return self.__dict__[key]
##
##	def get(self, key, default=_none):
##		if default != self._none:
##			return self.__dict__.get(key, default)
##		return self.__dict__[key]
##
##
##	def __getstate__(self):
##		# using a class for this is just silly, so when pickling while saving
##		# qsettings, just save the dict
##		data = self.__dict__.copy()
##		data.pop('ITEM', None)
##		data.pop('item', None)
##		data.pop('data', None)
##		return data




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
##	def __init__(self, parent):
##		super(OperatorButton, self).__init__(parent)

	def mouseReleaseEvent(self, event):
		_debug3('')
		super(OperatorButton, self).mouseReleaseEvent(event)
		self.setShit()

	def setShit(self, force=False):
		_debug3('')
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
	             code = ''):
		super(ClearableComboWidget, self).__init__(parent)
		for k,v in locals().items():
			if k!='self':
				self.__dict__['_'+k] = v
		self.DICT = self.__dict__
		self._labelWidth = labelText
		self._labelText = labelText
		self._labelText = labelText
		self._checkableCombo = checkableCombo

		objectName = 'ClearableComboWidget(%s)' % labelText
		_debug2(objectName)
		self.setObjectName(objectName)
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
		                   objectName = '%s-clearButton' % objectName,
		                   flat = True,
		                   fixedSize = (15, 20),
		                   noFocus=True,)

		# operator button ( is / is_not )
		self.operatorButton = OperatorButton(self,
		                                     clicked = lambda x: self.setOperator(x) if showOperatorButton else None,
		                                     flat = True,
		                                     enabled = showOperatorButton,
		                                     fixedSize = (15, 20),
		                                     parentLayout = layout,
		                                     objectName='%s-OperatorButton' % objectName,
		                                     checkable = True)
		self.operatorButton.setStyleSheet('QPushButton:checked{background-color:transparent}')

		##menu = QtGui.QMenu(self)
        ##
		##		# shots WITH Lu Plo re
		##		# shots WITHOUT Lu Plo Re
		##		# shots d EITHER Lu Plo Re
		##		# shots with EITHER Lu Plo Re
		##qth.makeAction(menu, 'Contains all')
		##qth.makeAction(menu, 'Contains any')
		##qth.makeAction(menu, 'Does not contain')
		###qth.makeAction(menu, 'Missing any')
		##self.operatorButton.setMenu(menu)


	def __repr__(self):
		return '<%s at %s>' % (self.objectName(), hex(id(self)))

	"""
	MINE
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
			if comboValues[0]=='' or firstEmpty:
				combo.addItem('')
				count += 1
			for v in comboValues:
				if isinstance(v, dict):
					combo.addItem(v['code'], v)
				elif v not in (None,''):
					combo.addItem(v)
			height = count * 13
			if height > 666:
				height = 666
			combo.view().setMinimumHeight(height)
			if 'qshot-dev' in __file__:
				self.setToolTip('ClearableComboWidget._buildComboBox() - height=%i'%height)
		if comboWidth:
			combo.setMinimumWidth(comboWidth)
			combo.setMaximumWidth(comboWidth)
		combo.sizePolicy().setHorizontalPolicy(QtGui.QSizePolicy.Expanding)

		combo.currentIndexChanged.connect(lambda *x: self.onChanged())
		combo.currentIndexChanged.connect(lambda *x: self.setClearButtonVisibility())
		return combo
	"""

	def setComboData(self, comboValues): # 2.6.5 tags
		data = map(checkBoxCombo.Bobby, comboValues)
		self.combo.clear()
		self.combo.addItems(data)

	def _buildComboBox(self, comboValues, comboWidth, firstEmpty):
		objname = self.objectName()
		count = len(comboValues)
		if self._checkableCombo:
			self.combo = combo = checkBoxCombo.setup(self, comboValues)
			combo.checkStateChanged.connect(
			    lambda entries: self.setClearButtonVisibility(state=len(entries)>0))
			combo.finishedEditing.connect(
			    lambda entries: self.onChanged())
			self.setComboData(comboValues)
		else:
			# Build a regular QComboBox
			##class Combo(QtGui.QComboBox):
			##	def __repr__(self):
			##		return super(ClearableComboWidget, self).__repr__() + ' - ' + self.objectName()

			self.combo = combo = QtGui.QComboBox(self)
			combo.setFocusPolicy(Qt.NoFocus)
	##		combo.setSizeAdjustPolicy(QtGui.QComboBox.AdjustToContentsOnFirstShow)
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

	def setValue(self, value, blockSignals=False, setClearButton=True):#, skipMissing=False):
		"""This from some 2.6.2 stash: Not sure what

		if value:
			# new style asset combo - 2.5.3: setComboValue bugfix
			try:
				value = value.get('name', value['code'])
			except Exception as err:
				print 938928938,repr(err)
			qth.setComboValue(self.combo,
				              value,
				              blockSignals,
				              addMissing = False)
		else:
			# Set combo to None - we'll just assume first item is empty
			qth.setComboValue(self.combo, 0,
				              blockSignals,
				              addMissing = False)
		"""
		if isinstance(self.combo, checkBoxCombo.CheckBoxCombo):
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
			self.combo.setCheckState(words)
		else:
			if value:
				if isinstance(value, basestring):
					warnings.warn('ClearableCOmboWidget value given as string')
				elif isinstance(value, bool):
					warnings.warn('ClearableCOmboWidget value given as True/False')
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
		_debug2('')
		value = qth.getComboValue(self.combo)
		return value not in (None, [], '')

	def onChanged(self, i=None, blockSignals=False):
		_debug2('')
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
		_debug2('')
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
		_debug3('')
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
		_debug3('')
		self.operatorButton.setShit(True)

	def leaveEvent(self, event):
		_debug3('')
		self.operatorButton.setShit()