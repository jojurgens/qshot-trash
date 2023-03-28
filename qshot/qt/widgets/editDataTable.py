# -*- coding: utf-8-*-

"""
Taken from qshot.qt.projexui

BUG: Stuff disappears if you drag it down to the last, empty placeholder row
"""
from __future__ import print_function, absolute_import, division


from qshot.qt import QtCore, QtGui
from qshot import loggers
from qshot.qsix import unicode
from qshot.qsix import range2
__version__ = '0.0.2'
#*******************************************************************
#
#*******************************************************************
class _DragTableMimeData(QtCore.QMimeData):
	MIME_TYPE = '{e336d7ec-309f-11dc-a5f6-d5c266d865d5}'

	def __init__(self, data):
		QtCore.QMimeData.__init__(self)
		self._data = data

	def formats(self):
		return [self.MIME_TYPE]

	def hasFormat(self, mimeType):
		return mimeType == self.MIME_TYPE

	def data(self, mimeType):
		if mimeType == self.MIME_TYPE:
			return self._data


#*******************************************************************
#
#*******************************************************************
# TODO: maybe check for object identity instead of mimeDataFormat
#             to ensure internal drag/dropp.

class _RowDragTable(QtGui.QTableWidget):
	"""TableWidget that allows the user to arrange the table by draging Comut around


	The widget supports the following keycuts:

	"Ctrl+Down" = moves the curent row down
	"Ctrl+Up" = moves the current row up
	"Del" = deletes the current row
	"""
	rowMoved = QtCore.Signal(int, int)
	_log = loggers.getLogger(__name__+'._RowDragTable')

	def __init__(self, parent, canDelete=True):
		"""
		@param parent: parent widget
		@param canDelete: if True the user may hit "Del" to remove the current row
		"""
		self._log.debug('')
		QtGui.QTableWidget.__init__(self, parent)
		self.setSelectionBehavior(self.SelectRows)	# required
		self.setSelectionMode(self.SingleSelection)	# required

		self.canDelete = canDelete
		self.dragStartPosition = None

		self.setDragEnabled(True)
		self.setAcceptDrops(True)
		self.cellChanged.connect(self.onTextChanged)


	###################################################
	## events
	###################################################
	def dragEnterEvent(self, event):
		if event.mimeData().hasFormat(_DragTableMimeData.MIME_TYPE):
			event.acceptProposedAction()

	def dragMoveEvent(self, event):
		if event.mimeData().hasFormat(_DragTableMimeData.MIME_TYPE):
			event.accept()
		else:
			event.ignore()

	def dropEvent(self, event):
		self._log.debug('')
		if event.mimeData().hasFormat(_DragTableMimeData.MIME_TYPE):
			indexFrom = event.mimeData().data(_DragTableMimeData.MIME_TYPE)

			item = self.itemAt(event.pos() )
			if item is None:
				indexTo = self.rowCount() -1
			else:
				indexTo = item.row()
			if indexFrom != indexTo:
				self.blockSignals(True)
				itemsFrom = [self.takeItem(indexFrom, i) for i in range2(self.columnCount())]
				self.removeRow(indexFrom)
				self.insertRow(indexTo)
				for i, item in enumerate(itemsFrom):
					self.setItem(indexTo, i, item)
				self.selectRow(indexTo)
				event.acceptProposedAction()
				self.blockSignals(False)
				self.rowMoved.emit(indexFrom, indexTo)

				for i in range2(self.rowCount()):
					self.setRowHeight(i, 20)

	def keyPressEvent(self, event):
		# ??? someone seems to process key down events, intercept here ....
		if event.key() == QtCore.Qt.Key_Up:
			if event.modifiers() == QtCore.Qt.ControlModifier:
				event.ignore()
				return
		elif event.key() == QtCore.Qt.Key_Down:
			if event.modifiers() == QtCore.Qt.ControlModifier:
				event.ignore()
				return
		QtGui.QTableWidget.keyPressEvent(self, event)

	def keyReleaseEvent(self, event):
		if event.key() == QtCore.Qt.Key_Delete:
			if self.canDelete:
				i = self.deleteCurrentRow()
				if i > -1:
					self.selectRow(i)
			return
		elif event.key() == QtCore.Qt.Key_Up:
			if event.modifiers() == QtCore.Qt.ControlModifier:
				self.moveCurrentRowUp()
				return
		elif event.key() == QtCore.Qt.Key_Down:
			if event.modifiers() == QtCore.Qt.ControlModifier:
				self.moveCurrentRowDown()
				return
		QtGui.QTableWidget.keyReleaseEvent(self, event)

	def mouseMoveEvent(self, event):
		if self.dragStartPosition is None:
			return QtGui.QTableWidget.mousePressEvent(self, event)

		if not event.buttons() & QtCore.Qt.LeftButton:
			return
		if (event.pos() - self.dragStartPosition).manhattanLength() < QtGui.QApplication.startDragDistance():
			return QtGui.QTableWidget.mousePressEvent(self, event)

		item = self.itemAt(event.pos() )
		if item is not None:
			drag = QtGui.QDrag(self)
			mimeData = _DragTableMimeData(item.row() )
			drag.setMimeData(mimeData)
			dropAction = drag.start(QtCore.Qt.MoveAction)

	def mousePressEvent(self, event):
		if event.button() == QtCore.Qt.LeftButton:
			self.dragStartPosition = QtCore.QPoint(event.pos())	# copy here
		return QtGui.QTableWidget.mousePressEvent(self, event)

	def mouseReleaseEvent(self, event):
		self.dragStartPosition = None
		return QtGui.QTableWidget.mouseReleaseEvent(self, event)

	###################################################
	## methods
	###################################################
	def deleteCurrentRow(self):
		self._log.debug('')
		index = self.currentRow()
		if index > -1:
			self.removeRow(index)
		return index

	def swapItem(self, rowFrom, colFrom, rowTo, colTo):
		self._log.debug('')
		itemFrom = self.takeItem(rowFrom, colFrom)
		itemTo = self.takeItem(rowTo, colTo)
		self.setItem(rowTo, colTo, itemFrom)
		self.setItem(rowFrom, colFrom, itemTo)

	def swapRow(self, rowFrom, rowTo):
		self._log.debug('')
		for i in range2(self.columnCount() ):
			self.swapItem(rowFrom, i, rowTo, i)
		self.rowMoved.emit(rowFrom, rowTo)

	def moveCurrentRowDown(self):
		self._log.debug('')
		index = self.currentRow()
		if index > -1:
			count = self.rowCount()
			if index < count -1:
				self.swapRow(index, index +1)
				self.selectRow(index +1)

	def moveCurrentRowUp(self):
		self._log.debug('')
		index = self.currentRow()
		if index > 0:
			self.swapRow(index, index -1)
			self.selectRow(index -1)

	def onTextChanged(self, row, col):
		self._log.debug('')
		count = self.rowCount()
		#if row
		if row == count-1:
			self.blockSignals(True)
			emptyItem = QtGui.QTableWidgetItem('')
			self.setRowCount(count+1)
			self.setItem(count, 0, emptyItem)
			self.setRowHeight(count, 20)
			self.blockSignals(False)


class DataTableDialog(QtGui.QDialog):
	finished = QtCore.Signal(object)
	dataChangedStr  = QtCore.Signal(unicode)
	dataChangedList = QtCore.Signal(list)

	def __init__(self, parent, data=None):
		super(DataTableDialog, self).__init__(parent)
		self.mainLayout = QtGui.QHBoxLayout()
		self.setLayout(self.mainLayout)
		self.content = DataTableWidget(self, data)
		self.content.finished.connect(self.finished)
		self.content.dataChangedStr.connect(self.dataChangedStr)
		self.content.dataChangedList.connect(self.dataChangedList)
		self.mainLayout.addWidget(self.content)


class DataTableWidget(QtGui.QWidget):
	finished = QtCore.Signal(object)
	dataChangedStr  = QtCore.Signal(unicode)
	dataChangedList = QtCore.Signal(list)
	_log = loggers.getLogger(__name__+'.DataTableWidget')

	def __init__(self, parent, data=None):
		super(DataTableWidget, self).__init__(parent)
		self._log.debug('')
		self.build()
		self.load(data or [])
		self.setWindowTitle('Edit data')

	def load(self, data):
		self._log.debug('')
		self.textArea.setPlainText(','.join(data or []))
		self.fillTable(data)

	def clear(self):
		self._log.debug('')
		self.textArea.setPlainText('')
		self.table.clear()

	def build(self):
		self._log.debug('')
		t = self.table = _RowDragTable(self)
		t.horizontalHeader().hide()
		t.setColumnCount(1)

		t.cellChanged.connect(lambda *x: self.encodeText())
		t.rowMoved.connect(lambda *x: self.encodeText())

		lay1 = QtGui.QVBoxLayout()
		self.textArea  = QtGui.QPlainTextEdit(self)
		self.textArea.textChanged.connect(lambda: self.onTextChanged())

##		self.cancelButton =  QtGui.QPushButton('Cancel')
##		self.cancelButton.clcked.connect(lambda: self.close())

		self.insertButton =  QtGui.QPushButton('Insert Row')
		self.insertButton.clicked.connect(lambda *x: self.insertRow())

		self.okButton =  QtGui.QPushButton('Save')
		self.okButton.clicked.connect(lambda: self.onOkay())

		lay1.addWidget(self.table)
		lay1.addWidget(self.textArea)

		lab = QtGui.QLabel('Drag rows, or use Control + Up/Down Arrow to move them')
		lab.setStyleSheet('color:grey')

		lay2 = QtGui.QHBoxLayout()
		lay2.addWidget(lab)
		lay2.addWidget(self.okButton)
		lay2.addWidget(self.insertButton)
##		lay2.addWidget(self.cancelButton)

		self.mainLayout = QtGui.QVBoxLayout(self)
		self.mainLayout.addLayout(lay1)
		self.mainLayout.addLayout(lay2)
		self.setLayout(self.mainLayout)

	def fillTable(self, data, addFirstDefault=True):
		self._log.debug('')
		t = self.table
		t.blockSignals(True)
		t.clear()
		rowCount = len(data)
		if rowCount:
			t.setRowCount(rowCount+1)
			for i in range2(rowCount):
				item = QtGui.QTableWidgetItem(data[i])
				t.setItem(i, 0, item)
				t.setRowHeight(i, 20)

			emptyItem = QtGui.QTableWidgetItem('')
			t.setItem(i+1, 0, emptyItem)
			t.setRowHeight(i+1, 20)
		elif addFirstDefault:
			t.setRowCount(1)
			emptyItem = QtGui.QTableWidgetItem('')
			t.setItem(0, 0, emptyItem)
			t.setRowHeight(0, 20)

		t.blockSignals(False)

	def insertRow(self, *x):
		self._log.debug('')
		indexes = self.table.selectedIndexes()
		if indexes:
			currentRow = self.table.selectedIndexes()[0].row()
		else:
			currentRow = self.table.rowCount()
		self.table.insertRow(currentRow)
		self.table.setRowHeight(currentRow, 20)
		self.table.selectRow(currentRow)

	def getData(self, *x):
		self._log.debug('')
		data = []
		for i in range2(self.table.rowCount()-1):
			item = self.table.item(i, 0)
			if item:
				data.append(item.text())
		return data

	def getValue(self, *x): # unclear, improve this
		self._log.debug('')
		return u','.join(self.getData())

	def onTextChanged(self):
		self._log.debug('')
		text = self.textArea.toPlainText()
		data = text.split(u',')
		self.fillTable(data)
		self.dataChangedStr.emit(text)
		self.dataChangedList.emit(data)

	def encodeText(self):
		self._log.debug('')
		data = []
		for i in range2(self.table.rowCount()-1):
			item = self.table.item(i, 0)
			if item:
				data.append(self.table.item(i, 0).text())
		self.textArea.setPlainText(','.join(data))

	def onOkay(self):
		self._log.debug('')
		self.finished.emit(self.getData())
		#self.close()

#****************************************************************************
def _demo():
	import sys
	#words = ('aardvark,alligator,anteater,antelope,ape,armadillo,ass,baboon,badger,bat,bear,bear,beaver,bighorn,bison,boar,buffalo,bull,bunny,burro,camel,canary,cat,chameleon,chamois,cheetah,chimpanzee,chinchilla,chipmunk,cow,coyote,crocodile,crow,deer,dingo,doe,dog,donkey,dromedary,duckbill,elephant,elk,fawn,ferret,finch,fish,fox,frog,gazelle,giraffe,gnu,goat,gopher,gorilla,grizzly_bear,ground_hog,guanaco,guinea_pig,hamster,hare,hedgehog,hippopotamus,hog,horse,hyena,ibex,iguana,impala,jackal,jaguar,jerboa,kangaroo,kid,kitten,koala,koodoo,'
	#         'lamb,lemur,leopard,lion,lizard,llama,lovebird,lynx,mandrill,mare,mink,mole,mongoose,monkey,moose,mountain_goat,mouse,mule,musk_deer,musk_ox,muskrat,mustang,mynah_bird,newt,ocelot,opossum,orangutan,otter,ox,panda,panther,parakeet,parrot,peccary,pig,platypus,polar,pony,porcupine,porpoise,prairie_dog,puma,puppy,rabbit,raccoon,ram,rat,reindeer,reptile,rhinoceros,salamander,seal,sheep,silver_fox,skunk,sloth,snake,springbok,squirrel,stallion,steer,tapir,tiger,toad,turtle,walrus,warthog,waterbuck,weasel,whale,wildcat,wolf,wolverine,wombat,woodchuck')
	words = (u'Øyvind,Åse,Bæpe,æøå')
	words = words.split(u',')
	from qshot.qt.darkscheme import applyScheme
	qapp = QtGui.QApplication(sys.argv)

	w = DataTableWidget(None, words)
	def callback(what, data):
		print(what+':', data)
	w.dataChangedStr.connect(lambda x: callback('dataChangedStr', x))
	w.dataChangedList.connect(lambda x: callback('dataChangedList', x))
	w.finished.connect(lambda x: callback('finished', x))
	w.resize(600, 300)

	applyScheme(w)
	w.show()
	sys.exit(qapp.exec_())

#********************************************************************
#
#********************************************************************
if __name__ == '__main__':
	pass
	_demo()
