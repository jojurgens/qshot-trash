import os, time
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
from qshot.qt.widgets.misc import FlatHoverButt
import qshot.loggers
import qshot.config as CONFIG
import qshot.configg.gui as config_gui
import qshot.qt.qtwidgets as qtw

if qshot.QGRID1:
	import qshot.qgrid.toolbar as qgrid_toolbar
else:
	import qshot.qgrid2.toolbar as qgrid_toolbar

class ToolBar(QtGui.QToolBar):
	signal_reload_grid = QtCore.pyqtSignal()
	signal_open_dir = QtCore.pyqtSignal()
	signal_create = QtCore.pyqtSignal()
	signal_command = QtCore.pyqtSignal(str, dict)
	signal_command2 = QtCore.pyqtSignal(str)

	_buttonStyleSheet = """
	QPushButton {
	        padding-left:    7px;
	        padding-right:  10px;
	        padding-top:     4px;
	        padding-bottom:  4px;
	        font-weight: bold;
	        /*background: #4479BA;*/
	        background: rgb(100,100,100);
	        color:  white;
	        border: 1px solid rgb(40,40,40);
	        border-radius: 4px;
	    }
	    QPushButton::hover {
	        background: rgb(130,130,130);
	    }
	    QPushButton::disabled {
	        background:  rgb(85,85,85);
	        color:  rgb(125,125,125);
	    }
	    QPushButton::menu-indicator {
	        subcontrol-origin: padding;
	        subcontrol-position: right center;
	        left:0px;
	        right:4px;
	    }"""
	_buttonMenuStyle = _buttonStyleSheet.replace('padding-right:  10px;',
	                                             'padding-right:  7px;')\
	                                    .replace('left:    7px;',
	                                             'left:    3px;')

	def __init__(self, parent, page,
	             page_type = '',
	             project = '',
	             MEGA = None,
	             config_global = None,
	             config_page = None,
	             view_controller = None,
	             toolbarParentPage = None, # 2016-01-23 # e38378973
	             ):#, projectname_deprecate=''):
		super(ToolBar, self).__init__(parent)
		self.APP = MEGA or qshot._get_app_from_parent(parent)

		self.DICT = self.__dict__
		self.view_controller = view_controller
		self.page_type = page_type
		self.page = page
		if page.config_page is not config_page:
			raise TypeError(str(page))

		self.config_global = config_global
		self.config_page = config_page or {'page_type':''}
		self.project = project
		self._WIDGET_NAME = config_page['name'] + '/ToolBar'
		self.setObjectName(self._WIDGET_NAME)

		qsettings = QtCore.QSettings(*qshot.__id__)
		self.saved_settings = qsettings.value('widgets///'+self._WIDGET_NAME, {})

		self.mainLayout = self
		self.setContentsMargins(0,0,0,0)
		self.add_items_first()
		self.add_items()
		self.add_last()
		self.add_spacer(1,1,True)
		self.add_view_buttons()

		for widget in self.__dict__.values():
			if hasattr(widget, 'setFocusPolicy') and not isinstance(widget, QtGui.QLineEdit):
				widget.setFocusPolicy(Qt.NoFocus)

		# apply gui state settings if they have been saved (not sure which toolbas use this)
		self.apply_settings()


	def add_spacer(self, width, height, expanding):
		qth.createSpacer(self.mainLayout, width, height, expanding)

	def apply_settings(self):
		pass

	def add_items_first(self):
		self._addTitleLabel()
		if self.config_page['name'] == 'MovieDrop':
			return
		self._add_create_button()
		self._add_edit_button()
		self._add_open_dir_button()

	def pageIsSubtab(self):
		return hasattr(self.page, 'HACKSHIT_EntityTab')

	@qshot.catch_errors
	def _addTitleLabel(self):
		if 'page_type' in self.config_page and not self.pageIsSubtab():
			pagetype = self.config_page['page_type']

			if pagetype in ('Take', 'Movie', 'Version', qshot.ASSETFILE,
			                'Playlist','PublishEvent','ProjectFile','PublishFile'):
				if pagetype=='PublishEvents':
					pagetype = 'Snapshots/Publishes '
				elif pagetype==qshot.ASSETFILE:
					pagetype = 'Gallery '
				else:
					pagetype += 's '
				lab = QtGui.QLabel(pagetype)
				lab.setStyleSheet('font-weight:bold')
				self.mainLayout.addWidget(lab)

	def add_items(self):
		pass

	def add_last(self):
		self._debugButton = qtw.FlatHoverButt2(self, icon=qicons.icons.firebug_16.QIcon,
		                                       fixedSize=(20,20))
		self._debugButton._debugMenu = DebugMenu(self._debugButton, self.page)
		self._debugButton.setMenu(self._debugButton._debugMenu)
		self.addWidget(self._debugButton)

		project = self.config_page.get('project', {})
		# MovieDrop has no project
		if 'config' not in project:
			print "BUG 2015-04-12 - project['config'] MISSING!!\n"
			project['config'] = {}

		# show button for opening TaskStatus window (deprecating)
		show_taskstatus_button = project['config'].get('toolbar_task_status_button', [])
		if self.page_type in show_taskstatus_button\
		   and not self.config_page['is_subtab']:
			import qshot.gui.actions as actions
			self.status_gui_button = actions._show_task_status_action(
			    self.topLevelWidget(), 'button', 'Asset', project['code'])
			self.addWidget(self.status_gui_button)


	def topLevelWidget(self):
		widget = self
		for i in range(100):
			widget = self.parent()
			if isinstance(widget, QtGui.QMainWindow):
				return widget


	def _add_create_button(self, force=False):
		if not self.pageIsSubtab():
			if force or self.config_page['page_type'] in config_gui.pages['has_add_entity']:
				self.createButton = butt = QtGui.QPushButton(self)
				self.createButton.setObjectName('createButton-'+self.config_page['page_type'])
				butt.setText('Add '+self.config_page['page_type'])
				butt.setIcon(qicons.actions.new.getQIcon())
				butt.clicked[bool].connect(lambda *x: self.signal_create.emit())
				self.mainLayout.addWidget(butt)

				self.createButton.setStyleSheet(self._buttonStyleSheet)


	def _add_edit_button(self, force=False):
		if not self.pageIsSubtab() \
		   and (force or self.config_page['page_type'] in config_gui.pages['has_edit_entity']):
			butt = qtw.FlatHoverButt2(self,
			                          icon=qicons.actions.edit_document.getQIcon())
			butt.clicked.connect(lambda *x: self.signal_command.emit('edit', {}))
			self.mainLayout.addWidget(butt)


	def _add_open_dir_button(self, force=False):
		# Todo: Perhaps have our own class for FolderButton, that is passed
		# entitytype, project etc and selects which menu to show
		if force or self.config_page['page_type'] in config_gui.pages['has_open_dir']:
			butt = qtw.FlatHoverButt2(self, 'Folders',
			                          tip = 'Open folder(s) - Control+O',
			                          icon=qicons.actions.nounproject_folder_open.getQIcon())
			#butt.clicked[bool].connect(self.signal_open_dir)

			if self.config_page['page_type']=='Shot':
				import qshot.entities.shot.page.shot_menu as shot_menu
				if self.config_page['project']['technique'] == 'Stop Motion':
					self.folderMenu = shot_menu.SmFolderButtonMenu(self)
				else:
					self.folderMenu = shot_menu.FolderButtonMenu(self)
				butt.setMenu(self.folderMenu)
				butt.setFixedWidth(80)
			else:
				butt.clicked[bool].connect(self.signal_open_dir)
			self.mainLayout.addWidget(butt)


	def addPlaybackOptionsButton(self):
		from qshot.gui.pages.playback import PlaybackOptionsMenu
		self.playback_menu_button = butt = \
		    qtw.FlatHoverButt2(self, 'Playback',
		                       tip='Rv playback settings',
		                       minimumWidth=90)
		self.setPlayerIcon()

		self.playbackMenu = PlaybackOptionsMenu(self, self.config_global, self.config_page)
		self.playback_menu_button.setMenu(self.playbackMenu)
		self.mainLayout.addWidget(self.playback_menu_button)
		self.playbackMenu.playbackMenuChanged.connect(self.setPlayerIcon)

		return self.playback_menu_button

	def setPlayerIcon(self, *x):
		b = self.playback_menu_button
		if 'djv' in self.config_global['playback'].get('play_with'):
			b.setIcon(qicons.apps.djv.getQIcon())
		elif self.config_global['playback'].get('play_with') != 'rv':
			b.setIcon(qicons.apps.quicktime.getQIcon())
		else:
			b.setIcon(qicons.apps.rv.getQIcon())

	def add_view_buttons(self):
		if not self.view_controller:
			raise Exception('Cannot add view buttons unless view instance is passed to constructor')
		self.add_spacer(1,1,True)
		gridViews = self.config_page.get('gridViews-2017',
		                                 ['grid','box','card'])
		v = self.view_buttons_controller = \
	        qgrid_toolbar.ViewButtonsController(self, self.view_controller, gridViews)
		self.view_buttons = v.buttonWidget
		self.view_buttons_menuButton = v.menuButton
		self.mainLayout.addWidget(v.menuButton)
		self.mainLayout.addWidget(v.buttonWidget)


	def resizeEvent(self, event):
		super(ToolBar, self).resizeEvent(event)
		if hasattr(self, 'view_buttons'):#CONFIG.VIEWBUTTONS_VERSION > 0 and self.view_buttons:
			if 1:#not qshot._PYQT5:
				buttRow = self.view_buttons
				menuButt = self.view_buttons_menuButton
##				print 'self.isVisible()', self.isVisible()
				if self.isVisible():
##					print 'vis r/m', buttRow.isVisible(), menuButt.isVisible()
					if buttRow.isVisible():# and not menuButt.isVisible():
##						print 'HIDE'
##						menuButt.setVisible(True)
						menuButt.setActive(False)
					else:
##						print 'SHOW'
##						menuButt.setStyleSheet('background-color:fuchsia')
						menuButt.setActive(True)

	def gridSelectionChanged(self, sourceRows):
		pass

	def gridLoaded(self, sourceRows):
		pass

	def mainWindow(self):
		return self.config_global.mainwindow_instance


class TripleTexLabel(QtGui.QPushButton):

	class TripletexThread(QtCore.QThread):
		got_date = QtCore.Signal(str, unicode)
		def run(self):
			import qshot.lib.helpers as h
			import qshot.api.db as db
			while 1:
				trip = db.execute("SELECT * FROM Activity"
					              " WHERE `code` LIKE 'tripletex_update_task%'"
				                  " ORDER BY id DESC LIMIT 1")
				if not trip:
					return
				import cPickle
				data = cPickle.loads(trip[0]['data'])
				changes = []
				for line in data['changes']:
					splat = line.split(':')
					changes.append('<b>%s:</b> %s' % (splat[0],splat[1]))
				text = ('%s<br>Saved %s<br><br>Last changes imported from Tripletex:<br>%s' \
			            % (data['source'], data['source_date'], '<br>'.join(changes)))
				date = h.time_ago(trip[0]['created_at'], show_hours_today=True)

				self.got_date.emit('Synced '+date, text)
				time.sleep(600)

	def __init__(self, parent):
		super(TripleTexLabel, self).__init__(parent)
		self.setText('')
		self.setFixedHeight(20)
		self.setFlat(True)
		#self.hide()

		self.thread = self.TripletexThread(self)
		self.thread.start()
		self.thread.got_date.connect(lambda *x: self.update(*x))

	def update(self, title, tooltip):
		self.setIcon(qicons.logos.tripletex_16.QIcon)
		self.setText(title)
		self.setToolTip(tooltip)



if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = TripleTexLabel(None)
	widget.show()
	app.exec_()

def make_iconbutton(owner, layout, text, iconPath, signal=None,
                    flat=True, iconWidth=16, iconHeight=16, enabled=True, tooltip='',
                    width=None, height=None, focusPolicy=Qt.NoFocus, objectName=''):
	#self.__debug('')
	button = FlatHoverButt(owner)
	button.setText(text)

	if iconPath:
		button.setIcon(QtGui.QIcon(iconPath))
		button.setIconSize(QtCore.QSize(iconWidth, iconHeight))

	if layout is not None:
		layout.addWidget(button)

	if signal is not None:
		button.clicked[bool].connect(signal)

	button.setFlat(flat)
	button.setEnabled(enabled)


	button.setObjectName(objectName)

	if width:
		button.setMinimumWidth(width)
		button.setMaximumWidth(width)
	if height:
		button.setMinimumHeight(height)
		button.setMaximumHeight(height)

	if tooltip:
		button.setToolTip(tooltip)
		button.setStatusTip(tooltip)

	return button


class DebugMenu(QtGui.QMenu):
	#----------------------------------------------------------------------
	def __init__(self, parent, page):
		super(DebugMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self.page = page
		from  pages.entity_page_gui import EntityPage_Gui
		isinstance(page.gui, EntityPage_Gui)
		if hasattr(self.page, '_NAME'):
			qth.makeAction(self, self.page._NAME)
		else:
			qth.makeAction(self, str(self.page.__class__))
		self.addSeparator()
		if hasattr(page.gui, 'hasPane'):
			if page.gui.hasPane(sideBarX=True):
				qth.makeAction(self, 'Toggle SideBar',
					           lambda: page.gui.togglePane(sideBarX=True))

				qth.makeAction(self, 'Toggle Right Pane',
					           lambda: page.gui.togglePane(editPaneX=True))

				qth.makeAction(self, 'Toggle Bottom Pane',
					           lambda: page.gui.togglePane(subTabsX=True))

				qth.makeAction(self, 'Toggle All Panes',
					           lambda: page.gui.toggleAllPanes())
