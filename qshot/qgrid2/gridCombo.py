__all__ = ['GridSelectCombo', 'connectComboToGrid']
from qshot.qt import QtGui, QtCore, Qt
import qshot.qt.qthelpers as qth
from qshot.loggers import register_logger, get_logname
import qshot.config._stupid_gui_config as gui
import qshot.qt.style.config.color as colorconf
_LOGNAME = get_logname(__file__)
#_LOGNAME = 'qshot.sm.gui.shotform.Details.gridCombo'


HAKKE_REFACTOR = True

class GridSelectCombo(QtGui.QWidget):
	__debug = register_logger(_LOGNAME+'.GridSelectCombo').debug

	signal_changed = QtCore.pyqtSignal(object)

	def __init__(self, parent, lazy=False):
		qth.assertParent(parent)
		self.__debug('')
		super(GridSelectCombo, self).__init__(parent)
		#self = parent
		#self.layout() = layout
		layout = QtGui.QHBoxLayout(self)
		self.items = None
		#self.entity_code = None
		self.firstEmpty = 0
		self.currentSelection = None
		self.setContentsMargins(0,0,0,0)
		layout.setMargin(0)
		layout.setSpacing(4)
		if not lazy:
			self.build()


	def parent(self):
		return self


	def initSlots(self):
		self.__debug('')
		self.butt_prev.clicked.connect(self.selectPrevious)
		self.butt_next.clicked.connect(self.selectNext)

		# fix annoying focus problem
		self.combo.currentIndexChanged.connect(lambda x: self.combo.clearFocus())


	def setDisabled(self, dis):
		#self.label.setDisabled(dis)
		self.__debug('')
		self.combo.setDisabled(dis)
		self.butt_prev.setDisabled(dis)
		self.butt_next.setDisabled(dis)


	def setEnabled(self, enbl):
		self.__debug('')
		self.setDisabled(not enbl)


	def hide(self):
		self.__debug('')
		self.combo.hide()
		self.butt_prev.hide()
		self.butt_next.hide()


	def build(self):
		self.__debug('')
		self.combo = QtGui.QComboBox()
		if HAKKE_REFACTOR==1:
			lineEdit = _comboLineEdit(self)
			self.combo.setLineEdit(lineEdit)

		self.combo.setMinimumContentsLength(8)
		self.combo.setMaxVisibleItems(50)
		self.combo.setToolTip('Select sequence')
		self.combo.setStatusTip('Select sequence')

		self.butt_prev = QtGui.QPushButton(self)
		self.butt_next = QtGui.QPushButton(self)
		self.butt_prev.setText('<')
		self.butt_next.setText('>')
		self.butt_prev.setMaximumHeight(25)
		self.butt_next.setMaximumHeight(25)
		self.butt_prev.setMaximumWidth(25)
		self.butt_next.setMaximumWidth(25)
		self.butt_next.setStyleSheet(colorconf.buttonStyle('boringButton', radius=4, padding=1))
		self.butt_prev.setStyleSheet(colorconf.buttonStyle('boringButton', radius=4, padding=1))
		#self.butt_prev.setFlat(True)
		#self.butt_next.setFlat(True)

		self.layout().addWidget(self.combo)
		self.layout().addWidget(self.butt_prev)
		self.layout().addWidget(self.butt_next)

		self.initSlots()

		#for thing in (self.butt_next, self.butt_prev):
		#	thing.setFocusPolicy(QtCore.Qt.NoFocus)

		return self


	def fill(self, preSelect, items):
		self.__debug("preSelect: %s; %s items" % (preSelect, preSelect) )

		if isinstance(preSelect, list):
			raise TypeError('Expected str, list')

		# first item empty
		if self.firstEmpty:
			items.insert(0, '')
		self.items = items

		self.combo.blockSignals(True)
		self.combo.clear()
		for item in items:
			self.combo.addItem(item)

		if preSelect:
			self.setValue(preSelect)

		self.combo.blockSignals(False)
		self.combo.currentIndexChanged.connect(self.onChanged)
		if not HAKKE_REFACTOR:
			self.combo.completed.connect(self.onChanged)

		return self


	def onChanged(self, thing):
		if isinstance(thing, int):
			#print 'YEAH', thing, self.items[thing]
			thing = self.items[thing]
		else:
			#print 'SHIT', thing
			pass
		self.__debug('emit signal_changed')
		self.signal_changed.emit(thing)
		self.currentSelection = thing


	def selectPrevious(self, *x):
		self.__debug('')
		currIdx = self.combo.currentIndex()
		self.combo.setCurrentIndex(currIdx-1)


	def selectNext(self, *x):
		self.__debug('')
		currIdx = self.combo.currentIndex() + 1
		if not self.firstEmpty and currIdx == len(self.items):
			currIdx = 0
		if currIdx < 0:
			currIdx  = len(self.items)
		#self.combo.blockSignals(True)
		self.combo.setCurrentIndex(currIdx)
		print 'selectNext', currIdx
		#self.combo.blockSignals(False)


	def setValue(self, value, blockSignals=True):
		self.__debug('')
		currentSeqIndex = 0
		if value!='':
			for i, q in enumerate(self.items):
				if q==value:
					currentSeqIndex = i + self.firstEmpty # ugly bugly
					break

		self.combo.blockSignals(blockSignals)
		self.combo.setCurrentIndex(currentSeqIndex)
		self.currentSelection = value
		self.combo.blockSignals(False)


	def getValue(self):
		self.__debug('')
		return  qth.getValue(self.combo)


class _comboLineEdit(QtGui.QLineEdit):
	def __init__(self, parent):
		super(_comboLineEdit, self).__init__(parent)
		self.setReadOnly(True)

	def paintEvent(self, event):
		painter = QtGui.QPainter()
		painter.begin( self )
		r = self.rect()
		painter.drawText(QtCore.QRect(r.x()+5, r.y()+2, 80, 20),
		                 Qt.AlignLeft | Qt.AlignTop, 'Select Shot')
		painter.end()

##class MyHappyCombo(CompleterCombo):
##	def __init__(self, *args, **kwargs):
##		super(MyHappyCombo, self).__init__(*args, **kwargs)
##		self.setEditable(False)
##
##	def onClicked(self, index):
##		pass
##
##	def setModel(self, model):
##		self.blockSignals(True)
##		super(MyHappyCombo, self).setModel(model)
##		self.pFilterModel.setSourceModel(model)
##		self.completer.setModel(self.pFilterModel)
##		self.blockSignals(False)
##
##	def paintEvent(self, event):
##		#super(MyHappyCombo, self).paintEvent(event)
##
##			QStylePainter painter(this);
##
##						# draw the combobox frame, focusrect and selected etc.
##	QStyleOptionComboBox opt;
##	initStyleOption(&opt);
##	painter.drawComplexControl(QStyle::CC_ComboBox, opt);
##
##	// draw something in the edit
##	QRect rect = painter.style()->subControlRect(QStyle::CC_ComboBox, &opt, QStyle::SC_ComboBoxEditField, this);
##       // now you have the rect of the lineEdit and a painter and you can paint wathever you want.
##
##		painter = QtGui.QPainter()
##		painter.begin( self )
##		rect = self.rect()
##		w,y = rect.width(), rect.y()
##		painter.drawText(self.rect(), Qt.AlignLeft | Qt.AlignTop, 'paskks')
##		painter.end()
##
####	def setItems(self, items):
####		'''Fill the combo, using given list of strings. Sets the model.'''
####		for i, word in enumerate(items):
####			item = QStandardItem(word)
####			self.addItem(item)

log = register_logger(_LOGNAME+'.connectComboToGrid').debug
def connectComboToGrid(grid, combo, key='code'):
	log('connectComboToGrid %s' % key)
	def onComboSelectionChanged(value):
		log('onComboSelectionChanged %s' % value)
		indexes = grid.VIEW.getIndexes()
		for index in indexes:
			itemX = index.internalPointer()
			if itemX.isGroupingRow:
				continue
			itemX, colConfigX, rowDataX, cellDataX \
			    =  itemX.rowObject.getRowData(index, itemX, None)
			if rowDataX[key]==value:
				grid.VIEW.setCurrentIndex(index)
				grid.VIEW._emitSelectionChange('after', caller='connectComboToGrid')
				break

	def onGridSelectionChanged(view, indexes):
		log('onGridSelectionChanged %s' % len(indexes))
		if not indexes:
			return
		value = indexes[0].internalPointer().get(key)['value']
		if combo.currentSelection==value:
			return
		print 'grid selected '+value, combo.currentSelection
		combo.setValue(value)
		combo.currentSelection

	def onGridDataLoaded(data):
		log('onGridDataLoaded %s' % len(data))
		values = [row[key] for row in data]
		selected = grid.VIEW.getSelected()
		if selected:
			selected = 1
		else:
			selected = None
		combo.fill(selected, values)

	if grid.DATA:
		data = grid.DATA.gridRows18
		items = [row[key] for row in grid.DATA.gridRows18]
		combo.fill(None, items)

	grid.signal_dataLoaded.connect(onGridDataLoaded)
	combo.signal_changed.connect(onComboSelectionChanged)


if __name__=='__main__':
	import qshot
	from  qshot.qt import QtGui
	from  qshot.core import Application
	from qshot.qgrid2.controller import Controller
	import qshot.qgrid2.gridCombo as gridCombo

	app = Application(id_2018=(qshot.__id2__, 'demo-GridSelectCombo'))
	qapp = QtGui.QApplication([])
	grid = Controller(None,
		              lazy = False,
	                  APPX = app,
		              objectName2018 = 'asdfasf',
		              columnConfig = [{'code': 'code'},
	                                  {'code': 'id', 'datatype': 'int'}],
		              data = [{'code': 'a1', 'id': 0},
		                      {'code': 'a2', 'id': 1},
		                      {'code': 'a3', 'id': 2},
		                      {'code': 'a4', 'id': 3}])


	#widget = QtGui.QWidget(None)
	#layout = QtGui.QHBoxLayout(widget)

	widget = QtGui.QWidget(None)

	combo = gridCombo.GridSelectCombo(widget)
	combo.build()
	gridCombo.connectComboToGrid(grid, combo)

	layout = QtGui.QVBoxLayout(widget)
	layout.addWidget(combo)
	layout.addWidget(grid.VIEW)
	widget.show()
	qapp.exec_()