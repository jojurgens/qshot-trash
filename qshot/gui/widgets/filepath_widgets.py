import qshot
from qshot.qt import QtGui,QtCore,Qt
import qshot.icons2 as qicons
import qshot.projectpaths.fix_paths as fix_paths

class FixAssetPathDialog(QtGui.QDialog):
	signal_result = QtCore.Signal(list)

	def __init__(self, parent, entity_type, get_entities_function):
		super(FixAssetPathDialog, self).__init__(parent)
		self.DICT = self.__dict__
		self._entity_type = entity_type
		self._get_entities_function = get_entities_function

		import qshot.ui.filepath_replace_ui as ui
		self.gui = ui.Ui_Dialog()
		self.gui.setupUi(self)
		self.gui.w_remove.setFocus()
		self.setWindowTitle('Fix Paths')
		self.setWindowIcon(qicons.filetypes.folder.QIcon)

	def accept(self):
		func = fix_paths.fix_path
		entities = self._get_entities_function()
		column = {'Asset': 'path_root',
			      'Assetfile': 'path_origin'}[self._entity_type]
		if not entities:
			QtGui.QMessageBox.warning(self, 'Dude...',
			                          'Nothing selected', QtGui.QMessageBox.Ok)
			return
		updates = None
		if self.gui.w_operation_remove.isChecked():
			text = self.gui.w_remove.text()
			updates = func(self._entity_type, 'remove', column, entities, text)
		elif self.gui.w_operation_strip.isChecked():
			text = self.gui.w_strip.text()
			updates = func(self._entity_type, 'split', column, entities, text)
		if updates:
			self.signal_result.emit(updates)
		#super(FixAssetPathDialog, self).accept()



def fixPaths_guiCommand(parent, entity_type, entities):
	#if not hasattr(parent, 'fixFilePathWidget'):
	def getSelected():
		return [x.sourcedata for x in parent.parent().getSelected()]

	parent.fixFilePathWidget = FixAssetPathDialog(parent, entity_type,
	                                              get_entities_function=getSelected)
	parent.fixFilePathWidget.show()
	parent.fixFilePathWidget.signal_result.connect(
	    lambda updates: on_made_path_changes(entity_type, parent, entities, updates))


def on_made_path_changes(entity_type, parent, entities, updates):
	column = {'Asset': 'path_root',
	          'Assetfile': 'path_origin'}[entity_type]

	app = qshot._get_app_from_parent(parent)
	grid = app.page().GRID
	updates2 = dict((x['id'], x[column]) for x in updates)
	grid.inject_column(column, updates2)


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
	app = QtGui.QApplication([])
	widget = FixAssetPathDialog(None, None)
	widget.show()
	app.exec_()
