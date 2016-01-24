import subprocess
import qshot
from qshot import Path
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons2
import qshot.config as CONFIG
import qshot.configg.gui as qgui
import qshot.gui.toolbar3 as tb3
import qshot.programs.dragon.commands as drcommands
import qshot.programs.dragon.actions as dractions
import qshot.programs.dragon.paths as take_paths
import qshot.projectpaths.assetpath as asssetpath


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

		topPage = self.toolbarParentPage.HACKSHIT_EntityTabWidget_Page # 2016-01-23 # e38378973

		paths = topPage.ENTITY_LIST2[0]
		if not paths:
			QtGui.QMessageBox.warning(self, 'Error', 'Nothing Selected',
			                          QtGui.QMessageBox.Ok)
			return
		import qshot.entities.projectfiles.page.projectfiles_toolbar as lojhoiuhi
		reload(lojhoiuhi)		
		self.createFilesDialog = lojhoiuhi.CreateFilesDialog(topPage.widget, topPage.page_type, 
		                                                     topPage.projectname, paths)
		self.createFilesDialog.show()


class CreateFilesDialog(QtGui.QDialog):
	import qshot.ui.dialog_buttonsRight_ui as _dialog_ui

	def __init__(self, parent, entity_type, projectname, paths):
		super(CreateFilesDialog, self).__init__(parent)
		self.DICT = self.__dict__
		self.entity_type = entity_type
		self.projectname = projectname
		self.paths = paths

		self.gui = self._dialog_ui.Ui_Dialog()
		self.gui.setupUi(self)
		self.resize(10,10)

		lay = QtGui.QVBoxLayout(self.gui.frame)
		lay.setMargin(0)

		settings = self.settings().get('steps', {})
		self.checkboxes = {}
		for step in ('Root Folder','Public Files',
		             'Design','Model','Look','Texture','Rig'):
			step_code = step.split(' ')[0].lower()
			cb = QtGui.QCheckBox(step)
			cb.setChecked(settings.get(step_code, False))
			self.checkboxes[step_code] = cb
			lay.addWidget(cb)
		lay.addWidget(QtGui.QPushButton('Yeah!'))
		if not settings:	
			self.checkboxes['root'].setChecked(True)	

	def getValues(self):
		return [x for x,cb in self.checkboxes.items() if cb.isChecked()]

	def accept(self):
		steps = [x for x,cb in self.checkboxes.items() if cb.isChecked()]
		assetpath.create_default_files(self._entity['project'], self._entity, steps)

	def closeEvent(self, event):
		self.saveSettings()
		super(CreateFilesDialog, self).closeEvent(event)

	def saveSettings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		steps = dict((k,cb.isChecked()) for k,cb in self.checkboxes.items())
		qsettings.setValue(('CreateFilesDialog-%s-%s' 
		                    % (self.entity_type, self.projectname)), 
		                   {'steps':steps})

	def settings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value(('CreateFilesDialog-%s-%s' 
		                        % (self.entity_type, self.projectname)),{})
		

##	def showEvent(self, event):
##		self.restoreSettings()
##		if _splashscreen:
##			_splashscreen.hide()
##		super(CreateFilesDialog, self).showEvent(event)
##
##	def restoreSettings(self):
##		selectedTab = settings.value('selectedTab', None)
##		if selectedTab and not self._ignoreSavedTabIndex:
##			self.tabWidget.setCurrentIndex(selectedTab)

##	def accept(self):
##		print 'So Happy'

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = CreateFilesDialog(None, None)
	def happy():
		print 'YEAH'
	def sad():
		print 'NO WAY'
	widget.accepted.connect(happy)
	widget.rejected.connect(sad)
	widget.show()
	app.exec_()