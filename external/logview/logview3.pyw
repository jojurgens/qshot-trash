import os, sys
from _qt import QtCore, QtGui, Qt
sys.path.insert(0, os.path.dirname(__file__))
import logview
import ui_mainwindow as ui


class LogRecordModel(logview.LogRecordModel):
	def data(self, index, role=Qt.DisplayRole):
		result = None
		if index.isValid():
			record = self._records[index.row()]
			if role in (Qt.DisplayRole, Qt.ToolTipRole):
				viscols = [c for c in self._columns if c.visible]
				col = viscols[index.column()]
				v = getattr(record, col.name)
				result = v

			elif role == Qt.BackgroundColorRole:
				result = self.background_map.get(record.levelno)

			elif role == Qt.TextColorRole:
				# buynch of hacky jj color stuff
##				# jj highligh
##				viscols = [c for c in self._columns if c.visible]
##				col = viscols[index.column()]
##				v = getattr(record, col.name)
##				if v == self.highlight:
##					return QtGui.QColor('red')
##				# /jj highlight
##
##				# jj HACK
##				# jj TODO: color prefs
##				if record.name.startswith('threads'):
##					result = QtGui.QColor('grey')
##					# /jj
##				else:
				result = self.foreground_map.get(record.levelno)

##			elif role == Qt.FontRole:
##				QFont = QtGui.QFont
##				result = None
##				style = self.style_map.get(record.levelno)
##				if style:
##					result = QFont(self.font)
##					if 'bold' in style:
##						result.setWeight(QFont.Bold)
##					if 'italic' in style:
##						result.setStyle(QFont.StyleItalic)

			elif role == logview.MessageRole: # special role used for searching
				result = record.message
		return result


class MainWindow(logview.MainWindow):
	_classes = {'LogRecordModel': LogRecordModel}
	_update_detail = logview.QtCore.Signal()

	SCROLL_PAST = 10

	def setupUi(self, parent):
		super(MainWindow, self).setupUi(parent)
		self.detail.verticalHeader().setDefaultSectionSize(20)
		self.master.verticalHeader().setDefaultSectionSize(15)
		self.tbtree.show()
		self._update_detail.connect(self.update_detail)

	def on_master_selection_changed(self, sel, desel):
		self._update_detail.emit()


	def update_detail(self):
		# ----------------------------------------------------------------------
		index = self.master.currentIndex()
		self.set_search_start(index)
		sindex = self.flmodel.mapToSource(index)
		if sindex.isValid():
			record = self.lmodel.get_record(sindex.row())
		else:
			record = None
		self.pmodel.record = record
		# ----------------------------------------------------------------------
		if record:
			if ui.PCEF:
				if not hasattr(record, 'pathname_full'):
					record.pathname_full = record.pathname
				self.pathLineEdit.setText(record.pathname_full)
				self.editor.openFile(record.pathname_full)
				self.editor.gotoLine(record.lineno)

				currentVerticalValue = self.editor.verticalScrollBar().value();
				self.editor.verticalScrollBar().setValue(currentVerticalValue + self.SCROLL_PAST)
			elif ui.PYQODE:
				if self.editorPanel.file.path != record.pathname:
					self.editorPanel.file.open(record.pathname)

				from pyqode.core import api
				helper = api.TextHelper(self.editorPanel)
				helper.goto_line(record.lineno-1, move=True)
			else:
				with open(record.pathname_full,'r') as f:
					self.editor.setPlainText(f.read())


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = MainWindow()
	widget.show()
	app.exec_()