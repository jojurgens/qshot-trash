import qshot
from qshot.qt import QtGui,QtCore,Qt
import qshot.icons2 as qicons
import qshot.filesys.projectpaths.fix_paths as fix_paths


class ChangePathsAction(object):
	def __init__(self, appi, entity_type, column, getEntitiesFunction):
		self.appx = qshot.core.connect_to_app2(self, appi, 'ChangePathsAction')
		self.grid = self.appx.page().pageGrid
		self.entity_type = entity_type
		self.column = column
		self.getEntitiesFunction = getEntitiesFunction
		self.widget = None

	def showGui(self, parent):
		if not self.widget:
			self.widget = FixAssetPathDialog(parent, self.column,
			                                 self.getEntitiesFunction)
			self.widget.doIt.connect(self.apply)
		self.widget.show()

	def apply(self, operation, text1, text2):
		func = fix_paths.fix_path
		entities = self.getEntitiesFunction()
		if operation=='remove':
			result = func(self.entity_type, 'remove', self.column, entities, text1)
		elif operation=='strip':
			result = func(self.entity_type, 'split', self.column, entities, text1)
		elif operation=='replace':
			result = func(self.entity_type, 'replace', self.column, entities, text1, text2)

		updates = dict((x['id'], x[self.column]) for x in result)
		self.grid.gridUpdater.injectColumn2017(self.column, updates,
		                                       'ChangePathsAction.apply')


class FixAssetPathDialog(QtGui.QDialog):
	doIt = QtCore.Signal(str, str, str)

	def __init__(self, parent, column, getEntitiesFunction):
		super(FixAssetPathDialog, self).__init__(parent)
		self.DICT = self.__dict__
		#self._getEntitiesFunction = getEntitiesFunction
		#self._column = getEntitiesFunction

		import qshot.ui.filepath_replace_ui as ui
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)
		self.gui.w_remove.setFocus()
		self.setWindowTitle('Fix Paths')
		self.setWindowIcon(qicons.filetypes.folder.QIcon)

	def accept(self):
		if self.gui.w_operation_remove.isChecked():
			self.doIt.emit('remove', self.gui.w_remove.text(), '')
		elif self.gui.w_operation_strip.isChecked():
			self.doIt.emit('strip', self.gui.w_strip.text(), '')
		else:
			self.doIt.emit('replace',
			               self.gui.w_search.text(),
			               self.gui.w_replace.text())



def show_missing_file_warning(parent, path, what='File', showing_cache=True, title=''):
	from qshot.qt import QtGui
	message = ("Could not find '%s'\n"
	           "It may have been moved, or you don't have access to the server it's on.") % path
	if showing_cache:
		message += "\nShowing Qshot's cached version instead"
	title = title or '%s not found' % what.capitalize()
	QtGui.QMessageBox.information(parent, title, message,
	                              QtGui.QMessageBox.Ok)



if __name__=='__main__':
	qapp = QtGui.QApplication([])
	widget = FixAssetPathDialog(None, None)
	widget.show()
	qapp.exec_()
