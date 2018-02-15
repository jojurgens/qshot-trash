from qshot.qt import QtGui
import qshot.qt.widgets.lineEdit


class SearchField(qshot.qt.widgets.lineEdit.ClearableLineEdit):
	def __init__(self, parent):
		assert parent is not None
		super(SearchField, self).__init__(parent)
		self.setHighlight(False) # sets the stylesheet

##	def keyPressEvent(self, event):
##		if event.key() in (QtCore.Qt.Key_Enter, QtCore.Qt.Key_Return, QtCore.Qt.Tab):
##			text = self.get_typed_text()
##			self.clear_typed_text()
##			event.ignore()
##			return
##
##		if self.completer and self.completer.popup().isVisible():
##			if event.key() in (
##                QtCore.Qt.Key_Enter,
##                QtCore.Qt.Key_Return,
##			    QtCore.Qt.Key_Escape,
##			    QtCore.Qt.Key_Tab,
##			    QtCore.Qt.Key_Backtab):
##				event.ignore()
##				return
##
##		QtGui.QTextEdit.keyPressEvent(self, event)

	def onTextChanged(self, text):
		super(SearchField, self).onTextChanged(text)
		self.setHighlight(text not in ('',['']))

	def onTextEdited(self, text):
		super(SearchField, self).onTextEdited(text)
		self.setHighlight(text not in ('',['']))

	def clear(self, blockSignals=False):
		self.setHighlight(False)
		QtGui.QApplication.processEvents() # ok
		super(SearchField, self).clear(blockSignals)

	def reset(self):
		self.setHighlight(False)
		QtGui.QApplication.processEvents() # ok
		super(SearchField, self).reset()

	def setHighlight(self, state):
		tx, bg, br = '240', '55', '100'
		if state:
			self.setStyleSheet((
				    'QLineEdit{color: rgb(TX,TX,TX); '
				    'background-color: rgb(BG,BG,BG); '
				    'border: 1px solid rgb(68, 121, 186); '
				    'padding-left: 5px; '
				    'padding-right: 20px; '
				    'border-radius: 4px;}').replace('TX',tx).replace('BG',bg))

		else:
			self.setStyleSheet((
				    'QLineEdit{color: rgb(TX,TX,TX); '
				    'background-color: rgb(BG,BG,BG); '
				    'border: 1px solid rgb(BR,BR,BR); '
				    'padding-left: 5px; '
				    'padding-right: 20px; '
				    'border-radius: 4px;}').replace('TX',tx).replace('BG',bg).replace('BR',br))

def omniShotSearch(parent, projectname):
	import qshot.qt.omnibar.omnibar_shots as omn
	loader = omn.DataLoader(projectname=projectname)
	omnibar = omn.ShotOmnibar(parent, loader=loader, autoClose=True)
	return omnibar

if __name__=='__main__':
	#from qshot.qt.window2 import launch
	qapp = QtGui.QApplication([])
	widget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(widget)
	widget.setLayout(layout)

	clearable = SearchField()
	clearable.setDelay(0.2)

	l1 = QtGui.QLabel()
	l2 = QtGui.QLabel()

	clearable.textChanged.connect(lambda t: l1.setText('textChanged: '+t))
	clearable.textEditedDelayed.connect(lambda t: l2.setText('textEditedDelayed: '+t))

	layout.addWidget(clearable)
	layout.addWidget(l1)
	layout.addWidget(l2)

	#makeDroppable(gui)
	widget.show()
	qapp.exec_()