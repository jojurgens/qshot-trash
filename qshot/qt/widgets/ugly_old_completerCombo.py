VIEWFUCK = 0
import sys
import fnmatch
from qshot.qt import QtGui, QtCore
from qshot.qt.QtGui import QComboBox, QCompleter, QSortFilterProxyModel,\
     QStandardItemModel, QStandardItem, QLineEdit, QStyledItemDelegate, QTextDocument,\
     QAbstractTextDocumentLayout, QStyle, QBrush, QColor, QToolButton, QPixmap, QIcon, QItemDelegate
from qshot.qt.QtCore import Qt, SIGNAL, QSize, QEvent, pyqtSignal
#, QEvent, pyqtSignal, QVariant

ITEMS = '''aardvark alligator anteater antelope ape armadillo ass baboon
	badger bat bear beaver bighorn bison boar buffalo bull bunny burro camel
	canary cat chameleon chamois cheetah chimpanzee chinchilla chipmunk cow
	coyote crocodile crow deer dingo doe dog donkey dromedary duckbill
	elephant elk fawn ferret finch fish fox frog gazelle giraffe gnu goat
	gopher gorilla grizzly@bear ground@hog guanaco guinea@pig hamster hare
	hedgehog hippopotamus hog horse hyena ibex iguana impala jackal jaguar
	jerboa kangaroo kid kitten koala koodoo lamb lemur leopard lion lizard
	llama lovebird lynx mandrill mare mink mole mongoose monkey moose
	mountain@goat mouse mule musk@deer musk@ox muskrat mustang mynah@bird
	newt ocelot opossum orangutan otter ox panda panther parakeet parrot
	peccary pig platypus polar bear pony porcupine porpoise prairie dog puma
	puppy rabbit raccoon ram rat reindeer reptile rhinoceros salamander seal
	sheep silver@fox skunk sloth snake springbok squirrel stallion steer
	tapir tiger toad turtle walrus warthog waterbuck weasel whale wildcat
	wolf wolverine wombat woodchuck'''
ITEMS = sorted([w for w in ' '.join([line for line in ITEMS.replace('\t', ' ').split('\n')]).split(' ') if w], key=str.lower)


# Icons used for animation:
_icon0_xpm = [
    "16 16 4 1",
    ".  c None",
    "s  c #cccc00",
    "x  c #ffffff",
    "   c #000000",
    "................",
    ".              .",
    ". xxxxxxxxxxxx .",
    ". x          x .",
    ".. x ssssss x ..",
    "... x ssss x ...",
    ".... x ss x ....",
    "..... x  x .....",
    "..... x  x .....",
    ".... x    x ....",
    "... x      x ...",
    ".. x        x ..",
    ". x          x .",
    ". xxxxxxxxxxxx .",
    ".              .",
    "................"]

_icon1_xpm = [
    "16 16 4 1",
    ".  c None",
    "s  c #cccc00",
    "x  c #ffffff",
    "   c #000000",
    "................",
    ".              .",
    ". xxxxxxxxxxxx .",
    ". x          x .",
    ".. x s    s x ..",
    "... x ssss x ...",
    ".... x ss x ....",
    "..... x  x .....",
    "..... x  x .....",
    ".... x ss x ....",
    "... x  ss  x ...",
    ".. x        x ..",
    ". x          x .",
    ". xxxxxxxxxxxx .",
    ".              .",
    "................"]

_icon2_xpm = [
    "16 16 4 1",
    ".  c None",
    "s  c #cccc00",
    "x  c #ffffff",
    "   c #000000",
    "................",
    ".              .",
    ". xxxxxxxxxxxx .",
    ". x          x .",
    ".. x        x ..",
    "... x ssss x ...",
    ".... x ss x ....",
    "..... x  x .....",
    "..... x  x .....",
    ".... x ss x ....",
    "... x  ss  x ...",
    ".. x   ss   x ..",
    ". x          x .",
    ". xxxxxxxxxxxx .",
    ".              .",
    "................"]

_icon3_xpm = [
    "16 16 4 1",
    ".  c None",
    "s  c #cccc00",
    "x  c #ffffff",
    "   c #000000",
    "................",
    ".              .",
    ". xxxxxxxxxxxx .",
    ". x          x .",
    ".. x        x ..",
    "... x      x ...",
    ".... x    x ....",
    "..... x  x .....",
    "..... x  x .....",
    ".... x ss x ....",
    "... x ssss x ...",
    ".. x ssssss x ..",
    ". x          x .",
    ". xxxxxxxxxxxx .",
    ".              .",
    "................"]


class WaitDelegate(QItemDelegate):

	needsRedraw = pyqtSignal()

	def __init__(self, parent = None):

		QItemDelegate.__init__(self, parent)
		self.current = 0
		self.timerId = self.startTimer(250)
		self.model = QStandardItemModel()
		self.pixmaps = (QPixmap(_icon0_xpm),
				        QPixmap(_icon1_xpm),
				        QPixmap(_icon2_xpm),
				        QPixmap(_icon3_xpm))

	def timerEvent(self, event):

		if event.timerId() == self.timerId:
			self.current = (self.current + 1) % 4
			self.needsRedraw.emit()

	def paint(self, painter, option, index):

		waiting = index.data(Qt.UserRole).toBool()
		if waiting:
			option = option.__class__(option)
			painter.drawPixmap(option.rect.topLeft(), self.pixmaps[self.current])
			option.rect = option.rect.translated(20, 0)

		QItemDelegate.paint(self, painter, option, index)



class WaitLineEdit(QLineEdit):
	icon = 'clock.png'

	def __init__(self, parent):
		assert parent is not None
		super(WaitLineEdit, self).__init__(parent)

		self.clearButton = QToolButton(self)
		#self.pixmap=QPixmap(self.icon)

		self.pixmaps = (QIcon(QPixmap(_icon0_xpm)),
				        QIcon(QPixmap(_icon1_xpm)),
				        QIcon(QPixmap(_icon2_xpm)),
				        QIcon(QPixmap(_icon3_xpm)))


		self.current = 0
		self.timerId = self.startTimer(250)


		self.clearButton.setIcon(self.pixmaps[0])
		self.clearButton.setIconSize(QSize(12, 12))#self.pixmap.size())
		self.clearButton.setCursor(Qt.WaitCursor)
##		iconPos = self.width() - 20
##		iconPos = 60
		self.clearButton.setStyleSheet("QToolButton {border: none;}")
##		self.clearButton.setStyleSheet(
##		    "QToolButton {border: none; padding-top: 0px; padding-bottom: 0px; padding-right: %ipx;}"%iconPos)
		self.clearButton.move(5, 1)
		self.clearButton.hide()

	def timerEvent(self, event):
		if event.timerId() == self.timerId:
			self.current = (self.current + 1) % 4
			self.clearButton.setIcon(self.pixmaps[self.current])

	def resizeEvent(self,  evt):
		sz = self.clearButton.sizeHint()
		frameWidth = self.style().pixelMetric(QStyle.PM_DefaultFrameWidth)
		self.clearButton.move(self.rect().right() - frameWidth - sz.width(), (self.rect().bottom() + 1 - sz.height())/2)

	def showIcon(self):
		self.clearButton.setVisible(True)
		self.setReadOnly(True)
		self.setCursor(Qt.WaitCursor)

		frameWidth = self.style().pixelMetric(QStyle.PM_DefaultFrameWidth)
		#self.setStyleSheet("QLineEdit { padding-bottom:2px; padding-left: %ipx;}" \
		#                   % (self.clearButton.sizeHint().width() + frameWidth - 2))
		style = "QLineEdit { padding-bottom:2px; padding-left: 20px;}"
		self.setStyleSheet(style)
##		msz = self.minimumSizeHint()
##		self.setMinimumSize(max(msz.width(), self.clearButton.sizeHint().width() + frameWidth * 2 + 0),
##				            max(msz.height(), self.clearButton.sizeHint().height() + frameWidth * 2 + 0))
		QtGui.QApplication.processEvents()
##		while 1:
##
##		self.pixmap=QPixmap(self.icon)
##		self.clearButton.setIcon(QIcon(self.pixmap))


	def hideIcon(self):
		self.clearButton.setVisible(False)
		self.setReadOnly(False)

		self.setCursor(Qt.IBeamCursor)
		self.setStyleSheet('')
		QtGui.QApplication.processEvents()


def insert_tags(string, matches, tag='<font color="red">', tag_close='</font>'):
	if isinstance(matches, basestring):
		matches = matches.split('*')
	matches = [m for m in matches if m!='']
	i = 0
	pukk = []
	for x in list(string):
		found_match = False
		for m in matches:
			if not found_match and string[i:].lower().startswith(m):
				pukk.append('%s%s%s' % (tag, string[i:i+len(m)], tag_close))
				i += len(m)-1
				found_match = True
		if not found_match and i<len(string):
			pukk.append(string[i])
		i += 1

	return ''.join(pukk)


class HtmlDelegate(QStyledItemDelegate):

	def __init__(self, parent):
		super(HtmlDelegate, self).__init__(parent)
		self._doc = QTextDocument()

	def paint(self, painter, option, index):
##		if VIEWFUCK==1:
##			sourceModel = index.model()
##			sourceModelIndex = sourceModel.index(index.row(), index.column())
##			text = str(sourceModel.data(sourceModelIndex, Qt.DisplayRole).toString())
##			html = text
##		else:
		#pointer = index.internalPointer()
		if VIEWFUCK==1:
			try:
				sourceModel = index.model().sourceModel()
				sourceModelIndex = sourceModel.index(index.row(), index.column())
				text = QtCore.toString(sourceModel.data(sourceModelIndex, Qt.DisplayRole))
				html = insert_tags(text, index.model().searchString.replace(' ','*'))
			except:
				sourceModel = index.model()
				sourceModelIndex = sourceModel.index(index.row(), index.column())
				html = str(sourceModel.data(sourceModelIndex, Qt.DisplayRole).toString())
		else:
			pointer = index.internalPointer()

			sourceModel = index.model().sourceModel()
			sourceModelIndex = sourceModel.index(index.row(), index.column())

			text = str(sourceModel.data(sourceModelIndex, Qt.DisplayRole).toString())
			html = insert_tags(text, sourceModel.searchString.replace(' ','*'))


		rect = option.rect
		width, height = float(rect.width()), float(rect.height())

		self._doc.setTextWidth(width)
		self._doc.setDefaultFont(option.font)

		self._doc.setHtml('<p style="font-size:11px">'+html+'</p>')
		#self._doc.setHtml(html)

		if( option.state & QStyle.State_Selected):
			painter.fillRect(option.rect, QBrush(QColor(199,217,255)))

			#option.palette.highlight()

		ctx = QAbstractTextDocumentLayout.PaintContext()
		painter.save()
		painter.translate(option.rect.topLeft());
		rect = option.rect.translated(-option.rect.topLeft())
		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
		dl = self._doc.documentLayout()
		dl.draw(painter, ctx)
		painter.restore()
		'''
		doc.setTextWidth(option.rect.width())
		ctx = QAbstractTextDocumentLayout.PaintContext()

		painter.translate(option.rect.topLeft());
		painter.setClipRect(option.rect.translated(-option.rect.topLeft()))
		dl = doc.documentLayout()
		dl.draw(painter, ctx)
		'''




class SortFilterProxyModel(QSortFilterProxyModel):
	def __init__(self, parent):
		super(SortFilterProxyModel, self).__init__(parent)
		self.items = {}
		self.textItems = {}
		self.searchString = ''

##	def data(self, index, role):
##		if role == Qt.DisplayRole:
##			text = super(SortFilterProxyModel, self).data(index, Qt.DisplayRole)
##			text = str(text.toString())
##			if self.searchString != '':
##				html = insert_tags(text, self.searchString.replace(' ','*'))
##			else:
##				html = text
##			self.textItems[html] = text
##			return html
##		super(SortFilterProxyModel, self).data(index, role)

	def filterAcceptsRow (self, source_row, source_parent):
		source_index = self.sourceModel().index(source_row, 0, source_parent)
		data = source_index.data()
##		if QtCore.PYSIDE:
##			data = source_index.data()
##		else:
##			data = str(source_index.data().toString())
		self.items[data] = True

		text = str(self.COMBO.currentText())
		self.searchString = text

		if text=='':
			return True

		if text in data or fnmatch.fnmatch(data, '*%s*'%text):
			return True
		else:
			wildcards = '*'.join(text.split(' '))
			if fnmatch.fnmatch(data, '*%s*'%wildcards):
				return True
		self.items[data] = False
		return False

from qshot.qt.QtGui import QListView, QLineEdit

if VIEWFUCK:
	class ComboView(QtGui.QTreeView):
		def __init__(self, parent):
			super(ComboView, self).__init__(parent)
			self.delegate = HtmlDelegate(parent)
			self.setItemDelegateForColumn(0, self.delegate)
			self.setMinimumWidth(150)
			self.header().hide()


	class ComboModel(QStandardItemModel):
		pass

class CompleterCombo(QtGui.QComboBox):
	"""Used by gridCombo"""

	valueChanged = pyqtSignal(str)
	completed = pyqtSignal(str)

	def __init__(self,  parent=None):#, waitable=False):
		super(CompleterCombo, self).__init__(parent)
		#self.waitable = waitable
		self.currentIndexChanged.connect(self.onChangeValue)
		self.setupCombo()

	def setupCombo(self):
		self.setFocusPolicy(Qt.StrongFocus)
		self.setEditable(True)

		# brojken
		#if self.waitable:
		#	self.setLineEdit(WaitLineEdit(self))

		if VIEWFUCK==1:
			self._view = ComboView(self)
			self.setView(ComboView(self))

			completer = self.completer = QCompleter(self)
			completer.setCompletionMode(QCompleter.UnfilteredPopupCompletion)
			completer.setPopup(self._view)
			self.setCompleter(completer)
		else:
			completer = self.completer = QCompleter(self)
			completer.setCompletionMode(QCompleter.UnfilteredPopupCompletion)
			completer.setPopup(self.view())
			self.setCompleter(completer)

		if VIEWFUCK==2:
			self.view().setItemDelegateForColumn(0, HtmlDelegate(self))
			self.view().setMinimumWidth(150)

		# always show all completions
		self.pFilterModel = SortFilterProxyModel(self)
		self.pFilterModel.setFilterCaseSensitivity(Qt.CaseInsensitive)
		self.pFilterModel.COMBO = self

		self.lineEdit().textEdited[unicode].connect(self.pFilterModel.setFilterFixedString)
		#self.lineEdit().textChanged.connect(self.textChanged)
		completer.activated.connect(self.setTextIfCompleterIsClicked)

		self.editTextChanged.connect(self.onEditTextChanged)
		self.currentIndexChanged.connect(self.onCurrentIndexChanged)

		class CompleterComboLineEdit(QtGui.QLineEdit):
			def mousePressEvent(self, event):
				super(CompleterComboLineEdit, self).mousePressEvent(event)
				self.selectAll()

		self.setLineEdit(CompleterComboLineEdit(self))
		self.lineEdit().textChanged.connect(self.onTextChanged)

##		def lineEdit_mousePressEvent(slef, event):
##			QtGui.QLineEdit.mousePressEvent (slef, event)
##			slef.selectAll()
##		self.mousePressEvent = lineEdit_mousePressEvent
##		#.connect(self.onTextChanged)


	def setItems(self, items):
		'''Fill the combo, using given list of strings. Sets the model.'''
		if VIEWFUCK==1:
			self._model = ComboModel()
		else:
			self._model = QStandardItemModel()
		for i, word in enumerate(items):
			item = QStandardItem(word)
			self._model.setItem(i, 0, item)

		self.ITEMS = items
		self.setModel(self._model)
		self.setModelColumn(0)
		self.setEditText('')

	def onTextChanged(self, text):
		'''Signaled whenever lineEdit changes, including list selection *and* typing'''
		if text.startswith('q') and len(text)==1:
			text = text.replace('q','')
			self.lineEdit().blockSignals(True)
			self.lineEdit().setText(text)
			self.lineEdit().blockSignals(False)

	def onEditTextChanged(self, text):
		#prinxt 'onEditTextChanged', str(text)
		pass

	def onCurrentIndexChanged(self, index):
		#self.__d'onCurrentIndexChanged', index
		pass

	def onChangeValue(self, num):
		#prinxt 'onChangeValue', self.ITEMS[num]
		self.valueChanged.emit(self.ITEMS[num])

	def onSomethingSelected(self, num):
		#prinxt 'onSomethingSelected', self.ITEMS[num]
		self.valueChanged.emit(self.ITEMS[num])

	def onClicked(self, index):
		pass
		#text = str(self.lineEdit().text())
		#prinxt 'onTextChanged', str(text), index
##		str(self.model().index(index.row(), 0).data().toString())


	def setModel(self, model):
		self.blockSignals(True)
		if self.lineEdit():
			self.lineEdit().blockSignals(True)
		super(CompleterCombo, self).setModel(model)
		self.pFilterModel.setSourceModel(model)
		self.completer.setModel(self.pFilterModel)
		if VIEWFUCK:
			self.view().setModel(self.pFilterModel)
		if self.lineEdit():
			self.lineEdit().blockSignals(False)
		self.blockSignals(False)

	def setModelColumn(self, column):
		self.completer.setCompletionColumn(column)
		self.pFilterModel.setFilterKeyColumn(column)
		super(CompleterCombo, self).setModelColumn(column)

	def view(self):
		if VIEWFUCK==1:
			return self._view
		return self.completer.popup()

	def index(self):
		return self.currentIndex()

	def complete(self, completion):
		#prinxt 'complete'
		if self.completer.popup().isHidden():
			# user probably pressed enter or tab in lineEdit
			return
		selectedIndex = self.view().selectedIndexes()
		if selectedIndex:
			text = str(selectedIndex[0].data().toString())
			self.setEditText(text)
		else:
			text = selectedIndex
			pf = self.pFilterModel
			pf.rowCount()
			#if QtCore.PYSIDE:
			text = pf.index(0,0).data()
			#html2 = str(self.model().index(index.row(), 0).data().toString())
			#prinxt html2, html
			# hack: model actually returns html formatted string, so get the original string
			#text = pf.textItems[html]
			self.setEditText(text)

		self.completer.popup().hide()
		self.completed.emit(text)

	def clear(self):
		self.setEditText('')
		self.completer.popup().hide()

	def focusInEvent(self, *args):
		if self.lineEdit():
			self.lineEdit().selectAll()

##	def keyPressarooni(self, event):
##		if event.key() == Qt.Key_Down:
##			prinxt 'self.view.setCurrentIndex(index);'
##			index = self.model().index(1,0);
##			self.view().setCurrentIndex(index)

	def keyPressEvent(self, event):
		# enter, return, tab
##		if event.key() == Qt.Key_Return:
##			prinxt 'keyPressEvent: Key_Return'
##		if event.key() == Qt.Key_Enter:
##			prinxt 'keyPressEvent: Key_Enter'
##		if event.key() == Qt.Key_Backtab:
##			prinxt 'keyPressEvent: Key_Backtab'
##		if event.key() == Qt.Key_Tab:
##			prinxt 'keyPressEvent: Key_Tab'

		if event.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Backtab, Qt.Key_Tab):
			self.complete(self.completer.currentCompletion())
		# esc
		elif event.key() == Qt.Key_Escape:
			self.clear()
##		elif event.key() == Qt.Key_Down:
##			prinxt 'self.view.setCurrentIndex(index);'
##			index = self.model().index(1,0);
##			self.view().setCurrentIndex(index)
##			#if self.completer.popup().isHidden():
##			#	self.completer.popup().show()
##			#	prinxt 'anus',1
##
##			#index = self.model().index(1,0)
##			#self.view().setCurrentIndex(index)
		else:
			QtGui.QComboBox.keyPressEvent(self, event)
			# emit layoutChanged from model. This ensures that delegate.paint() is called
			#self.model().emit(SIGNAL("layoutChanged()"))

	def event(self, event):
		# When combo is child of a layout, keyPressEvent doesnt catch tab key
		# presses, so handle it here.
		# If popup is showing, run completer. If not, do normal tab navigation
		if (event.type()==QEvent.KeyPress) and (event.key()==Qt.Key_Tab):
			#self.emit(SIGNAL("tabPressed"))
			if not self.completer.popup().isHidden():
				self.complete(self.completer.currentCompletion())
				return True
		return QtGui.QComboBox.event(self, event)

	def setTextIfCompleterIsClicked(self, text):
		if text:
			index = self.findText(text)
			self.setCurrentIndex(index)


ANIMALS = '''aardvark alligator anteater antelope ape armadillo ass baboon
	badger bat bear bear beaver bighorn bison boar buffalo bull bunny burro camel
	canary cat chameleon chamois cheetah chimpanzee chinchilla chipmunk cow
	coyote crocodile crow deer dingo doe dog donkey dromedary duckbill
	elephant elk fawn ferret finch fish fox frog gazelle giraffe gnu goat
	gopher gorilla grizzly@bear ground@hog guanaco guinea@pig hamster hare
	hedgehog hippopotamus hog horse hyena ibex iguana impala jackal jaguar
	jerboa kangaroo kid kitten koala koodoo lamb lemur leopard lion lizard
	llama lovebird lynx mandrill mare mink mole mongoose monkey moose
	mountain@goat mouse mule musk@deer musk@ox muskrat mustang mynah@bird
	newt ocelot opossum orangutan otter ox panda panther parakeet parrot
	peccary pig platypus polar pony porcupine porpoise prairie@dog puma
	puppy rabbit raccoon ram rat reindeer reptile rhinoceros salamander seal
	sheep silver@fox skunk sloth snake springbok squirrel stallion steer
	tapir tiger toad turtle walrus warthog waterbuck weasel whale wildcat
	wolf wolverine wombat woodchuck'''
ANIMALS = ANIMALS.replace('\n', ' ').split(' ')
ANIMALS = sorted([w.strip().replace('@',' ') for w in ANIMALS if w], key=str.lower)


if __name__ == "__main__":
	qapp = QtGui.QApplication(sys.argv)
	combo = CompleterCombo()
	combo.setItems(ANIMALS)
	combo.show()

	sys.exit(qapp.exec_())


##	qapp = QtGui.QApplication(sys.argv)
##	widget = QtGui.QWidget()
##	hbox = QtGui.QHBoxLayout(widget)
##	label = QtGui.QLabel(widget)
##	label.setText('Critters')
##	combo = CompleterCombo(widget)
##	combo.setItems(ITEMS)
##	hbox.addWidget(label)
##	hbox.addWidget(combo)
##	widget.show()
##
##	sys.exit(qapp.exec_())