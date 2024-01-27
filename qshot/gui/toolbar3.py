from __future__ import absolute_import
import os, time
import qshot
from qshot import constants as c
import qshot.config.dbconfig as dbconfig
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.widgets as widgets
import qshot.qt.qtwidgets as qtw
import qshot.qgrid.toolbar as qgrid_toolbar
from qshot.qsix import range2

if qshot.TYPE_CHECKING:
	import qshot.gui.main
	import qshot.qgrid
	import qshot.application
	import qshot.gui.pages.page_config
	import qshot.gui.pages.entity_page
	import qshot.gui.main_config
	import qshot.gui.pages.entity_page_gui
	from typing import Any


class ToolBar(QtGui.QToolBar):
	reloadFromToolbarSignal = QtCore.Signal(dict)
	signal_reload_grid = QtCore.Signal() # deprecating

	signal_open_dir = QtCore.Signal()
	signal_create = QtCore.Signal()
	signal_command = QtCore.Signal(str, dict) # emits action nname and args
	signal_command2 = QtCore.Signal(str) # emit only action name. Hardly used anywhere
	signal_showDialog = QtCore.Signal(str)
	runCommandSignal = QtCore.Signal(str, dict)

	def __init__(self, parent,
	             APPX,                    # type: qshot.application.QshotApp
	             page,                    # type: qshot.gui.pages.entity_page.EntityPage
	             page_type = '',
	             project = '',
	             config_global = None,     # type: qshot.gui.main_config.GuiConfig | None
	             config_page = None,       # type: qshot.gui.pages.page_config.PageConfig | None
	             view_controller = None,   # type: qshot.qgrid.Controller | None
	             toolbarParentPage = None, # type: qshot.gui.pages.entity_page_gui.EntityPage_Gui | None
	             ):
		super(ToolBar, self).__init__(parent)
		self.app18 = qshot.core.connect_app2018(self, APPX, 'ToolBar') # type: qshot.application.QshotApp # type: ignore

		self.DICT = self.__dict__
		self.view_controller = view_controller
		self.page_type = page_type
		self.page = page
		if page.config_page is not config_page:
			raise TypeError(str(page))

		self.config_global = config_global
		self.config_page = config_page or {'page_type':''}
		self.project = project
		self._WIDGET_NAME = config_page['objectName2018'] + '/ToolBar'
		self.setObjectName(self._WIDGET_NAME)

		qsettings = QtCore.QSettings(*qshot.__id__)
		self.saved_settings = qsettings.value('widgets///'+self._WIDGET_NAME, {})

		self.mainLayout = self
		self.setContentsMargins(0,0,0,0)
		self._addToolBarItemsFirst()
		self._addToolBarItems()
		self._addToolBarItemsLast()
		self.add_spacer(1,1,True)

		if view_controller.gridConfig['showSwitchWidget']:
			self.addViewButtons()

		for widget in self.__dict__.values():
			if hasattr(widget, 'setFocusPolicy') and not isinstance(widget, QtGui.QLineEdit):
				widget.setFocusPolicy(Qt.NoFocus)

		# apply gui state settings if they have been saved (not sure which toolbas use this)
		self.apply_settings()


	def add_spacer(self, width, height, expanding):
		qth.createSpacer(self.mainLayout, width, height, expanding)

	def apply_settings(self):
		pass

	_addToolBarItemsFirst = lambda x: x.addItemsFirst() # find usages helper
	def addItemsFirst(self):
		self._addTitleLabel()
		self._add_create_button()
		self._add_edit_button()
		self._add_open_dir_button()

	_addToolBarItems = lambda x: x.addItems() # find usages helper
	def addItems(self):
		pass

	@qshot.catch_errors
	def _addToolBarItemsLast(self):
		if self.page.project['code']=='qvisten_assets':
			return
		showTaskStatusAsset = dbconfig.show_taskstatus_asset.getbool(self.page.project['id'])
		showTaskStatusSeq   = dbconfig.show_taskstatus_seq.getbool(self.page.project['id'])
		if (not self._pageIsSubtab()
		    and ((self.page_type == 'Asset' and showTaskStatusAsset)
				 or (self.page_type in ('Shot', 'Sequence') and showTaskStatusSeq))):
			self._addTaskStatusButton()

		if qshot.DEBUGMODE:
			from qshot.gui.pages.entity_page_gui import PageDebugMenu
			self._debugButton = qtw.FlatHoverButt2(self, icon=qicons.icons.firebug_16.QIcon,
				                                   fixedSize=(20,20))
			self._debugButton._PageDebugMenu = PageDebugMenu(self, self.window())
			self._debugButton.setMenu(self._debugButton._PageDebugMenu)
			self.addWidget(self._debugButton)

	def isSubTab(self):
		return hasattr(self.page, 'HACKSHIT_EntityTab')
	_pageIsSubtab = isSubTab # find usages helper

	def parentPage(self):
		"""Return the parent page for subtabs. Returns None if toolbar belongs to a main page"""
		if not self._pageIsSubtab():
			return None
		else:
			return self.page.HACKSHIT_EntityTabWidget_Page

	@qshot.catch_errors
	def _addTitleLabel(self):
		if 'page_type' in self.config_page and not self._pageIsSubtab():
			pagetype = self.config_page['page_type']

			if pagetype in ('Take', 'Movie', 'Version', qshot.constants.GALLERY,
			                'Cutlist', 'Playlist', 'PublishEvent', 'ProjectFile', 'PublishFile'):
				if pagetype=='PublishEvents':
					pagetype = 'Snapshots/Publishes '
				elif pagetype==qshot.constants.GALLERY:
					pagetype = 'Gallery '
				else:
					pagetype += 's '
				lab = QtGui.QLabel(pagetype)
				lab.setStyleSheet('font-weight:bold')
				self.mainLayout.addWidget(lab)

	def topLevelWidget(self):
		widget = self
		for i in range2(100):
			widget = self.parent()
			if isinstance(widget, QtGui.QMainWindow):
				return widget

	def _add_create_button(self, force=False, label=''):
		if not self._pageIsSubtab():
			#window = qshot.get_app(self).window
			if force or self.config_page['has_add_entity']:
				if 0:
					# qs3 nav helper: When emitting signal_create, we'll end up here
					qshot.gui.main.CreateEntityDialogs.showDialog
					self.mainWindow().create.showDialog

				self.createButton = qtw.PushButton(
					self,
					objectName = self.objectName()+'/createButton',
					text = label or ('Add %s ' % self.config_page['page_type']),
					icon = qicons.actions.new.getQIcon(),
					clicked = lambda *x: self.signal_create.emit(),
					parentLayout = self.mainLayout
				)

	def _addTaskStatusButton(self):
		import qshot.actions.dialogs as acdialogs
		def callback():
			if hasattr(self, 'scheduleWindow'):
				self.scheduleWindow.window.show()
			else:
				w = acdialogs.showScheduleWindow(self.mainWindow(),
				                                 entity_type=self.config_page['page_type'],
				                                 projectname=self.config_page['projectname'],
				                                 forceTab = True)
				self.scheduleWindow = w

		b = widgets.createCommandButton(self.mainLayout, 'Task Status ', callback,
		                                qicons.view.bar_chart_grey.QIcon, flat=False,
		                                objectName=self.objectName()+'/TaskStatusButton')
		self.status_gui_button = b

	# what's this?
	def _add_edit_button(self, force=False):
		if not self._pageIsSubtab() \
		   and (force or self.config_page['has_edit_entity']):
			butt = qtw.FlatHoverButt2(self,
			                          icon=qicons.actions.edit_document.getQIcon())
			butt.clicked.connect(lambda *x: self.signal_command.emit('edit', {}))
			self.mainLayout.addWidget(butt)


	def _add_open_dir_button(self, force=False):
		# Todo: Perhaps have our own class for FolderButton, that is passed
		# entitytype, project etc and selects which menu to show
		if force or self.config_page['has_open_dir']:
			butt = qtw.FlatHoverButt2(self, 'Folders',
			                          tip = 'Open folder(s) - Control+O',
			                          icon=qicons.actions.nounproject_folder_open.getQIcon())
			#butt.clicked[bool].connect(self.signal_open_dir)

			if self.config_page['page_type']=='Shot':
				import qshot.entities.shot.page.shot_menu as shot_menu
				if self.config_page['project']['technique'] == 'Stop Motion':
					self.folderMenu = shot_menu.SmFolderButtonMenu(self, self.app18)
				else:
					self.folderMenu = shot_menu.FolderButtonMenu(self, self.app18)
				butt.setMenu(self.folderMenu)
				butt.setFixedWidth(80)
			else:
				butt.clicked[bool].connect(lambda: self.signal_open_dir.emit())
			self.mainLayout.addWidget(butt)

	def addPlaybackOptionsButton(self):
		self.playback_menu_button = butt = \
		    qtw.FlatHoverButt2(self, 'Playback',
		                       tip='Playback settings',
		                       minimumWidth=90)
		self.setPlayerIcon()

		from qshot.gui.pages.playback import PlaybackSettingsMenu
		self.playbackMenu = PlaybackSettingsMenu(self, self.config_page.project)
		self.playback_menu_button.setMenu(self.playbackMenu)
		self.mainLayout.addWidget(self.playback_menu_button)
		self.playbackMenu.settingChanged.connect(self.setPlayerIcon)

		return self.playback_menu_button

	def setPlayerIcon(self, *x):
		b = self.playback_menu_button
		##play_with = self.app18.preferences2018.playPrefs['play_with']
		##if 'djv' in play_with:
		##	b.setIcon(qicons.apps.djv.getQIcon())
		##elif play_with != 'rv':
		##	b.setIcon(qicons.apps.quicktime.getQIcon())
		##else:
		b.setIcon(qicons.apps.rv.getQIcon())

	def addViewButtons(self):
		if hasattr(self.page, 'fakePage'):
			return
		if not self.view_controller:
			raise Exception('Cannot add view buttons unless view instance is passed to constructor')
		self.add_spacer(1,1,True)
		gridViews = self.config_page.get('gridViews-2017',
		                                 ['grid','box','card'])
		v = self.view_buttons_controller = \
	        qgrid_toolbar.ViewButtonsController(self, self.view_controller, gridViews)

		v.signal_from_qgrid_toolbar.connect(
		    lambda *x: self.signal_command.emit(*x))

		self.view_buttons = v.buttonWidget
		self.view_buttons_menuButton = v.menuButton
		self.mainLayout.addWidget(v.menuButton)
		self.mainLayout.addWidget(v.buttonWidget)

	def resizeEvent(self, event):
		super(ToolBar, self).resizeEvent(event)
		if hasattr(self, 'view_buttons'):#CONFIG.VIEWBUTTONS_VERSION > 0 and self.view_buttons:
			if 1:#not qshot.qt._PYQT5:
				buttRow = self.view_buttons
				menuButt = self.view_buttons_menuButton
				if self.isVisible():
					##print 'vis r/m', buttRow.isVisible(), menuButt.isVisible()
					if buttRow.isVisible():# and not menuButt.isVisible():
						menuButt.setActive(False)
					else:
						menuButt.setActive(True)

	def gridSelectionChanged(self, sourceRows):
		self

	def refresh(self, sourceRows, selectedRows):
		pass
	_refreshAfterGridLoaded = refresh

	def mainWindow(self):
		# type: (None) -> qshot.gui.main.QshotWindow
		return self.config_global.mainwindow_instance


"""
def __wrapWidgetInWidget(parent, children, parentLayout):
	# show label above widget
	# eg: wrapWidgetInWidget(self, [QtGui.QLabel(''), self.w.showHidden], self.mainLayout)
	widget = QtGui.QWidget(parent)
	lay = QtGui.QVBoxLayout(widget)
	for c in children:
		lay.addWidget(c)
	widget.setLayout(lay)
	lay.setContentsMargins(0,0,0,0)
	widget.setContentsMargins(10,0,0,0)
	widget.setMaximumHeight(45)
	parentLayout.addWidget(widget)
"""