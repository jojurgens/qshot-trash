from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.icons as qicons
import qshot.gui.toolbar3
import qshot.config as CONFIG
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class ToolBar(qshot.gui.toolbar3.ToolBar):
	__name__ = 'ProjectToolbar'
	page_type = 'Project'

	sig_project_toolbar_play = QtCore.pyqtSignal()
	sig_project_toolbar_opendir = QtCore.pyqtSignal()

	__debug  = register_logger(_LOGNAME+'.ToolBar').debug


##	def __init__(self, parent, owner, DADDY=None, view_controller=None, page_type='', APP_ID=None):
##		self._app_id = APP_ID
##		self.DADDY = DADDY
##		self.owner = owner
##
##		super(Toolbar, self).__init__(parent, width=None, height=None, color=None,
##		                              horizontal=True, view_controller=view_controller,
##		                              page_type=page_type)



	def add_items(self):
		self.__debug('')

		self.button_create = QtGui.QPushButton(self)
		self.button_create.setText('Create')
		#self.button_create.clicked[bool].connect(lambda: self.sig_project_toolbar_play.emit())

		self.button_create.setEnabled(False)
		self.button_create.setMaximumSize(QtCore.QSize(61, 16777215))
		self.button_create.setIcon(qicons.actions.new.getQIcon())
		self.button_create.setIconSize(QtCore.QSize(16, 16))
		self.button_create.setFlat(True)
		self.mainLayout.addWidget(self.button_create)
		self.mainLayout.addWidget(QtGui.QLabel('   '))

		self.button_edit = QtGui.QPushButton(self)
		self.button_edit.setText('Edit')
		#self.button_create.clicked[bool].connect(lambda: self.sig_project_toolbar_play.emit())

		self.button_edit.setEnabled(False)
		self.button_edit.setMaximumSize(QtCore.QSize(46, 16777215))
		self.button_edit.setIcon(qicons.actions.config_wrench.getQIcon())
		self.button_edit.setIconSize(QtCore.QSize(16, 16))
		self.button_edit.setFlat(True)
		self.mainLayout.addWidget(self.button_edit)
		self.mainLayout.addWidget(QtGui.QLabel('   '))


		self.button_open = QtGui.QPushButton(self)
		self.button_open.setText('Open')
		self.button_open.clicked[bool].connect(lambda: self.sig_project_toolbar_opendir.emit())

		self.button_open.setMaximumSize(QtCore.QSize(54, 16777215))
		self.button_open.setIcon(qicons.actions.nounproject_folder_open.getQIcon())
		self.button_open.setIconSize(QtCore.QSize(16, 16))
		self.button_open.setFlat(True)
		self.mainLayout.addWidget(self.button_open)
		self.mainLayout.addWidget(QtGui.QLabel('   '))


		self.button_play = QtGui.QPushButton(self)
		self.button_play.setText('Play')
		self.button_play.clicked[bool].connect(lambda: self.sig_project_toolbar_play.emit())

		self.button_play.setMaximumSize(QtCore.QSize(47, 16777215))
		self.button_play.setIcon(qicons.film.play_darktheme.getQIcon())
		self.button_play.setIconSize(QtCore.QSize(16, 16))
		self.button_play.setFlat(True)
		self.mainLayout.addWidget(self.button_play)
		self.mainLayout.addWidget(QtGui.QLabel('   '))


		self.checkBox_vlc = QtGui.QCheckBox(self)
		self.checkBox_vlc.setChecked(True)
		self.checkBox_vlc.setText('Vlc')
		self.checkBox_vlc.setToolTip(  "Always play movies with VLC")
		self.checkBox_vlc.setStatusTip("Always play movies with VLC")
		self.mainLayout.addWidget(self.checkBox_vlc)

		self.checkBox_fullscreen = QtGui.QCheckBox(self)
		self.checkBox_fullscreen.setChecked(False)
		self.checkBox_fullscreen.setText('Fullscreen')
		self.checkBox_fullscreen.setToolTip(  'Start VLC movies fullscreen (Press Esc to revert to normal player, or Control-Q to quit)')
		self.checkBox_fullscreen.setStatusTip('Start VLC movies fullscreen (Press Esc to revert to normal player, or Control-Q to quit)')
		self.mainLayout.addWidget(self.checkBox_fullscreen)
		self.checkBox_vlc.clicked[bool].connect(lambda x: self.checkBox_fullscreen.setEnabled(x))


##import qshot.entities.project.page.ui.project_toolbar_ui as project_toolbar_ui
##class FilterToolbar(QtGui.QScrollArea, project_toolbar_ui.Ui_ScrollArea):
##	def __init__(self, parent):
##		super(FilterToolbar, self).__init__(parent)
##		self.setupUi(self)
##		self.setMaximumHeight(45)
