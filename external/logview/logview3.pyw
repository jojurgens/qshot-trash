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

	def __init__(self, parent=None):
		super(MainWindow, self).__init__()
		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(os.path.dirname(__file__)+\
		                             '/atagar.com__section_devLog.png'))
		self.setWindowIcon(icon)

		self.treeModel = self.tmodel
		self.logViewModel = self.lmodel
		self.propertySheetModel = self.pmodel

	def setupUi(self, parent):
		super(MainWindow, self).setupUi(parent)
		self.detail.verticalHeader().setDefaultSectionSize(20)
		self.master.verticalHeader().setDefaultSectionSize(15)
		self.tbtree.show()
		self._update_detail.connect(self.update_detail)

	def on_master_selection_changed(self, sel, desel):
		self._update_detail.emit()

	def on_detail_click(self, index):
		model = self.pmodel
		col1 = model.data(model.index(index.row(), 0))
		col2 = model.data(model.index(index.row(), 1))
		if (isinstance(col2, basestring)
		    and ('\n' in col2 or len(col2)>200)
		    and index.column() == 2):
			dlg = textinfo.TextInfoDialog(self, col2)
			dlg.exec_()

	def on_clear(self, checked=False):
		##QMessageBox = QtGui.QMessageBox
		##dlg = QMessageBox(QMessageBox.Question, 'Clear All Records?',
		##		          'Are you sure you want to clear all %d collected records?' % len(self.records),
		##		          QMessageBox.Yes | QMessageBox.No)
		##dlg.setInformativeText('This action cannot be undone.')
		##rc = dlg.exec_()
		##if rc == QMessageBox.Yes:
		self._lock.acquire()
		try:
			self.logViewModel.clear()
			##self.treeModel.clear()
			self.propertySheetModel.reset()
		finally:
			self._lock.release()
			self.validate()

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
		if record and self.editorPanel.isVisible():
			if ui.PCEF:
				if not hasattr(record, 'pathname_full'):
					record.pathname_full = record.pathname
				self.pathLineEdit.setText(record.pathname_full)
				self.editor.openFile(record.pathname_full)
				self.editor.gotoLine(record.lineno)

				currentVerticalValue = self.editor.verticalScrollBar().value();
				self.editor.verticalScrollBar().setValue(currentVerticalValue + self.SCROLL_PAST)
			elif ui.PYQODE:
				editor = self.editorPanel.editor
				editor.DICT = editor.__dict__
				if editor.file.path != record.pathname:
					editor.file.open(record.pathname)

				from pyqode.core import api
				helper = api.TextHelper(editor)
				helper.goto_line(record.lineno-1, move=True)

				self.editorPanel.pathLineEdit.setText(record.pathname)

			else:
				with open(record.pathname_full,'r') as f:
					self.editor.setPlainText(f.read())



if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = MainWindow()
	widget.show()
	app.exec_()