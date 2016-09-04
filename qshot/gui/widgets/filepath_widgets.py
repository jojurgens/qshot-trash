from qshot.qt import QtGui,QtCore,Qt
import qshot.icons2 as qicons

class FixAssetPathDialog(QtGui.QDialog):
	signal_result = QtCore.Signal(list)

	def __init__(self, parent, get_entities_function):
		super(FixAssetPathDialog, self).__init__(parent)
		self.DICT = self.__dict__

		import qshot.ui.filepath_replace_ui as ui
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)
		self.gui.w_remove.setFocus()
		self._get_entities_function = get_entities_function
		self.setWindowTitle('Fix Paths')
		self.setWindowIcon(qicons.filetypes.folder.QIcon)

	def accept(self):
		import qshot.projectpaths.fix_paths as fix_paths
		func = fix_paths.fix_path
		entities = self._get_entities_function()
		if self.gui.w_operation_remove.isChecked():
			text = self.gui.w_remove.text()
			updates = func('Asset', 'remove', 'path_ref', entities, text)
		elif self.gui.w_operation_strip.isChecked():
			text = self.gui.w_strip.text()
			updates = func('Asset', 'split', 'path_ref', entities, text)
		if updates:
			self.signal_result.emit(updates)
		#super(FixAssetPathDialog, self).accept()


if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = FixAssetPathDialog(None, None)
	widget.show()
	app.exec_()
