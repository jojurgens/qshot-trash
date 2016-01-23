import subprocess
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.config as CONFIG
import qshot.configg.gui as qgui
from qshot import Path
import qshot.gui.toolbar3 as tb3
import qshot.programs.dragon.commands as drcommands
import qshot.programs.dragon.actions as dractions
import qshot.programs.dragon.paths as take_paths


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
		                               self.createFilesCommand,
		                               qicons2.filetypes.folders.folder_open_add,
		                               '', self)

		tip = 'Create selected files and folders'
		if 'qshot-dev' in __file__:
			tip += ('<pre>\nqshot.programs.dragon.actions.CreateXsheet >'
			        '\nqshot.programs.dragon.commands.create_xsheets()</pre>')


	def add_view_buttons(self):
		super(ToolBar, self).add_view_buttons()
		self.view_buttons.set_viewButtons_visibility(False) # make config


	def createFilesCommand(self, *x):
		import qshot.projectpaths.assetpath as assetpath
		reload(assetpath)
		# ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha ha
		page = self.parent().parent().parent().parent().parent().parent().parent().parent().parent().content
		slected = page.get_selected_entities()
		if not slected:
			QtGui.QMessageBox.warning(self, 'Error', 'Nothing Selected',
			                          QtGui.QMessageBox.Ok)
			return
		files = [x['obj'] for x in slected]
		assetpath.create_files([x['obj'] for x in slected])
