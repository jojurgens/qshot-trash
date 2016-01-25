import subprocess
import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.config as CONFIG
import qshot.configg.gui as qgui
import qshot.gui.toolbar3 as tb3
import qshot.entities.projectfiles.page.projectfiles_actions as pr_actions


class ToolBar(tb3.ToolBar):
	page_type = 'ProjectFiles'
	#signal_export_audio = QtCore.pyqtSignal()
	#signal_create_xsheets = QtCore.pyqtSignal()
	#signal_open_xsheets_dir = QtCore.pyqtSignal()

	def add_items(self):
		super(ToolBar, self).add_items()
		self.buttons = {}

		def button(parent, text, signal, icon, tip, parentLayout):
			b = QtGui.QPushButton(parent)
			b.setText(text)
			b.clicked[bool].connect(signal)
			b.setToolTip(tip)
			b.setStatusTip(tip)
			b.setIcon(icon.getQIcon())
			parentLayout.addWidget(b)
			b.setStyleSheet(qgui.buttonStyle())
			return b

		bts = self.buttons
		betaLabel = QtGui.QLabel('This is a beta!  ')
		betaLabel.setStyleSheet('color:yellow')
		self.addWidget(betaLabel)

		bts['export_audio']   = button(self, 'Create Files && Folders',
		                               self.showCreateFilesDialog,
		                               qicons2.filetypes.folders.folder_open_add,
		                               '', self)

		tip = 'Create selected files and folders'
		if 'qshot-dev' in __file__:
			tip += ('<pre>\nqshot.programs.dragon.actions.CreateXsheet >'
			        '\nqshot.programs.dragon.commands.create_xsheets()</pre>')


	def add_view_buttons(self):
		super(ToolBar, self).add_view_buttons()
		self.view_buttons.set_viewButtons_visibility(False) # make config

	"""
		def showCreateFilesDialog(self, *x):
		page = self.toolbarParentPage#.HACKSHIT_EntityTabWidget_Page # 2016-01-23 # e38378973
		
		self.createFilesDialog = \
		    pr_actions.CreateFilesDialog(page.widget,
		                                 page.HACKSHIT_EntityTabWidget_Page, page.projectname)
		self.createFilesDialog.signal_create_files.connect(
		    lambda steps: self._createFilesCommand(steps))
		self.createFilesDialog.show()
	"""
	def showCreateFilesDialog(self, *x):
		topPage = self.page.HACKSHIT_EntityTabWidget_Page # 2016-01-23 # e38378973
		entities = topPage.ENTITY_LIST2
		self.createFilesDialog = \
		    pr_actions.CreateFilesDialog(topPage.widget, topPage.page_type, topPage.projectname)
		self.createFilesDialog.signal_create_files.connect(
		    lambda steps: self._createFilesCommand(steps))
		self.createFilesDialog.show()


	def selectedEntities(self):
		topPage = self.page.HACKSHIT_EntityTabWidget_Page # 2016-01-23 # e38378973
		return topPage.selectedEntities()


	def _createFilesCommand(self, steps):
		entities = self.selectedEntities()
		if not entities:
			QtGui.QMessageBox.warning(self, 'Error', 'Nothing Selected',
			                          QtGui.QMessageBox.Ok)
			return

		pr_actions.createFilesAction(self, entities, steps)

		self.toolbarParentPage.HACKSHIT_EntityTab.reloadShit()
		#topPage = self.page.HACKSHIT_EntityTabWidget_Page # 2016-01-23 # e38378973
		#topPage.reloadSubtabs()