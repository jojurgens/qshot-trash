import os
from qshot.gui.pages.details import *
from qshot.lib.qpath import Path
from qshot.qt.widgets.lineEdit import makeDroppable
import qshot.gui.pages.details as JALLABALLA

import qshot.entities.project.page.project_details_scratch as project_details_scratch
_LOGNAME = 'qshot.entities.project.page.project_details'

# ------------------------------------------------------------------------------

isinstance(JALLABALLA.Details, QtGui.QWidget)
class Details(JALLABALLA.Details):
	type = 'Project'
	__debug = qshot.loggers.register_logger(_LOGNAME).debug
	_table = m.Project


	def __init__(self, parent, gui):
		self.__debug('')
		super(Details, self).__init__(parent, gui)

		for k in ('root', 'online', 'movie'):
			lineEdit     = getattr(self.gui, 'f_path_'+k)
			openButton   = getattr(self.gui, 'b_open_'+k)
			selectButton = getattr(self.gui, 'b_select_'+k)
			if lineEdit is None:
				raise ValueError('f_path_'+k)
			makeDroppable(lineEdit)
			openButton.clicked.connect(
			    lambda x, w=lineEdit: self.cmd_startfile(w))
			selectButton.clicked.connect(
			    lambda x, w=lineEdit: self.cmd_select_folder(w))


	def cmd_startfile(self, lineEdit):
		path = lineEdit.text()
		if os.path.exists(path):
			os.startfile(path)
		else:
			QtGui.QMessageBox.critical(self.gui.tabWidget_2, u'Error',
		                           ('Could not find file/folder.'),
			                       QtGui.QMessageBox.Ok)


	def cmd_select_folder(self, lineEdit, native=True):
##			curdir = os.path.abspath('.')
##			if startdir:
##				if startdir == 'gui':
##					startdir = self.lineEdit.text()
##				if os.path.exists(startdir):
##					os.chdir(str(startdir))
		if native:
			directory = QtGui.QFileDialog.getExistingDirectory()
		else:
			fd = QtGui.QFileDialog(None, 'Select Folder', "")
			#my computer - '::{20D04FE0-3AEA-1069-A2D8-08002B30309D}'
			fd.setFileMode(QtGui.QFileDialog.DirectoryOnly)
			#fd.setOption(QtGui.QFileDialog.DontUseNativeDialog, False)
			if fd.exec_() == 1:
				directory = str(fd.selectedFiles().first())
		#os.chdir(curdir)
		#if callable(func_se
		#self.set_project_root(path=directory)
		lineEdit.setText(directory)#, blockSignals=False, defaultValue=False)
		#return directory

	def set_title(self, rows):
		if hasattr(self.gui,'title_label'):
			if self.multi_selected:
				self.gui.title_label.setText('%i Projects selected'%len(rows))
			else:
				name, year = rows[0]['name'], rows[0]['year']
				if year and str(year) not in name:
					name = '%s (%s)' % (name, year)
				self.gui.title_label.setText(name)

if __name__=='__main__':
	app = QtGui.QApplication([])

	import qshot.entities.project.page.ui.project_page2_ui as ui
	hidden_widget = QtGui.QWidget(None)
	project_gui = ui.Ui_Form()
	project_gui.setupUi(hidden_widget)

	gui = Details(None, project_gui)
	hidden_widget.show()
	app.exec_()