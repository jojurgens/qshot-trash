import os
#from qshot.entities.project.page.project_details_form_orig import *
#import qshot.entities.project.page.project_details_form_orig as details

from qshot.entities.project.page.project_details import *
import qshot.entities.project.page.project_details as details
from qshot.lib.qpath import Path
from qshot.qt.widgets.lineEdit import makeDroppable
import qshot.entities.project.page.ui.project_details_ui as project_details_ui

import qshot.entities.project.page.project_details_scratch as project_details_scratch
_LOGNAME = 'qshot.entities.project.page.project_details'
import qshot.loggers
# ------------------------------------------------------------------------------



class DetailsForm(details.ProjectDetails):
	page_type = 'Project'
	__debug = qshot.loggers.register_logger(_LOGNAME).debug

	def __init__(self, parent, APPX, projectname='', ui=project_details_ui, *swallow):
		self.__debug('')
		super(DetailsForm, self).__init__(parent, APPX, ui)

		for k in ('root', 'online', 'offline', 'movie', 'archive', 'tape'):
			lineEdit     = getattr(self.gui, 'f_path_'+k, None)
			openButton   = getattr(self.gui, 'b_open_'+k, None)
			selectButton = getattr(self.gui, 'b_select_'+k, None)
			if not lineEdit:
				continue
			makeDroppable(lineEdit)
			selectButton.hide()

			openButton.clicked[bool].connect(
			    lambda x, w=lineEdit, kk=k: self.cmd_startfile(w, parent=(kk=='movie')))
			selectButton.clicked[bool].connect(
			    lambda x, w=lineEdit: self.cmd_select_folder(w))

		icon = QtGui.QIcon()
		icondir = str(Path(__file__).parent / 'ui/')
		icon.addPixmap(QtGui.QPixmap(icondir + 'youtube.png'))
		self.gui.b_youtube.setIcon(icon)
		self.gui.b_youtube.clicked[bool].connect(
			    lambda x: self.cmd_open_url(self.gui.f_youtube))

		icon = QtGui.QIcon()
		icon.addPixmap(QtGui.QPixmap(icondir + 'vimeo.png'))
		self.gui.b_vimeo.setIcon(icon)
		self.gui.b_vimeo.clicked[bool].connect(
			    lambda x: self.cmd_open_url(self.gui.f_vimeo))


	def cmd_open_url(self, lineEdit):
		if lineEdit.text():
			import webbrowser
			webbrowser.open_new_tab(lineEdit.text())


	def cmd_startfile(self, lineEdit, parent=False):
		path = lineEdit.text()
		if parent:
			path = os.path.dirname(path)
		if not os.path.exists(path):
			path = os.path.join(self.current_entity['path_root'] , path)
		if os.path.exists(path):
			if path.startswith('//'):
				path = path.replace('/','\\')
			os.startfile(path)
		else:
			QtGui.QMessageBox.critical(self, u'Error',
		                           (u'Could not find file/folder.\n%s'%s),
			                       QtGui.QMessageBox.Ok)


	def cmd_select_folder(self, lineEdit, native=True):
##			curdir = os.path.abspath('.')
##			if startdir:
##				if startdir == 'gui':
##					startdir = self.lineEdit.text()
##				if os.path.exists(startdir):
##					os.chdir(str(startdir))
		# how to fix native dialog:
		# filename = QtGui.QFileDialog.getOpenFileName(self.widget, 'Select Image', 'S:/');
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

def demo():
	import qshot.entities.project.page.ui.project_details_ui as ui
	from qshot.qt.window import MainWindow

	class Demo(MainWindow):
		_app_id = ('x', 'y')
		def __init__(self, parent):
			super(Demo, self).__init__(parent)
			self.resize(270, 1000)

		def setupUi(self, parent):
			widget = QtGui.QWidget()
			self.setCentralWidget(widget)

			gui = ui.Ui_Form()
			gui.setupUi(widget)


			def on_save(x):
				import pprint
				text.setHtml('<pre>%s</pre>'%pprint.pformat(x))

			#gui.button_save.clicked.disconnect(gui.save)
			gui.button_save.clicked[bool].connect(on_save)


	Demo.launch(parent=None, dark=True)


if __name__=='__main__':
	demo()
##	qapp = QtGui.QApplication([])
##
##	import qshot.entities.project.page.ui.project_page2_ui as ui
##	hidden_widget = QtGui.QWidget(None)
##	project_gui = ui.Ui_Form()
##	project_gui.setupUi(hidden_widget)
##	#project_gui.tabWidget.hide()
##
##	gui = Details(hidden_widget, project_gui)
##
##	lay = QtGui.QVBoxLayout()
##	project_gui.view_parent.setLayout(lay)
##	text = QtGui.QTextBrowser()
##	lay.addWidget(text)
##
##
##
##	hidden_widget.show()
##	qapp.exec_()
