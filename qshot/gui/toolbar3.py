import os, time
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qgrid.toolbar as qgrid_toolbar
import qshot.gui.widgets as widgets

import qshot.loggers
import qshot.config as CONFIG
import qshot.configg.gui as config_gui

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

	def __init__(self, parent,
	             page_type = '',
	             project = '',
	             DADDY_DEPRECATE  =  None,
	             config_global = None,
	             config_page = None,
	             view_controller = None,
	             toolbarParentPage = None, # 2016-01-23 # e38378973
	             MEGA = None
	             ):#, projectname_deprecate=''):
		super(ToolBar, self).__init__(parent)

		self.DICT = self.__dict__
		self.APP = MEGA
		self.view_controller = view_controller
		self.page_type = page_type
		self.config_global = config_global
		self.config_page = config_page or {'page_type':''}
		self.project = project
		self.DADDY = DADDY_DEPRECATE
		self._WIDGET_NAME = config_page['name'] + '/ToolBar'
		self.subtabLabel = None
		self.toolbarParentPage = toolbarParentPage

		qsettings = QtCore.QSettings(*qshot.__id__)
		self.saved_settings = qsettings.value('widgets///'+self._WIDGET_NAME, {})

		self.mainLayout = self
		self.setContentsMargins(0,0,0,0)
		self.add_items_first()
		self.add_items()
		self.add_items_last()
		self.add_spacer(1,1,True)
		self.add_view_buttons()

		for widget in self.__dict__.values():
			if hasattr(widget, 'setFocusPolicy') and not isinstance(widget, QtGui.QLineEdit):
				widget.setFocusPolicy(Qt.NoFocus)

		# apply gui state settings if they have been saved
		if 'qshot-dev' in __file__:
			self.apply_settings()
		else:
			try:
				self.apply_settings()
			except Exception as err:
				print 'Failed to apply toolbar settings:', repr(err)

	def add_spacer(self, width, height, expanding):
		qth.createSpacer(self.mainLayout, width, height, expanding)

	def apply_settings(self):
		pass

	def add_items_first(self):
		#self._addDebugLabel()
		self._addTitleLabel()
		if self.config_page['name'] == 'MovieDrop':
			return
		self._add_create_button()
		self._add_edit_button()
		self._add_open_dir_button()

	def add_items_last(self):
		pass

	def pageIsSubtab(self):
		return hasattr(self.toolbarParentPage, 'HACKSHIT_EntityTab')

	@qshot.catch_errors
	def _addTitleLabel(self):
		if 'page_type' in self.config_page and not self.pageIsSubtab():
			pagetype = self.config_page['page_type']
			if pagetype in ('Take', 'Movie', 'Version', 'Assetfile', 'Playlist',):
				if pagetype=='Assetfile':
					pagetype = 'Gallery '
				else:
					pagetype += 's '
				lab = QtGui.QLabel(pagetype)
				lab.setStyleSheet('font-weight:bold')
				self.mainLayout.addWidget(lab)

	@qshot.catch_errors
	def _addDebugLabel(self): # not in use
		return
		if self.config_page.get('is_subtab'):
			self.subtabLabel = QtGui.QLabel('subtab: '+self.page_type)
			self.mainLayout.addWidget(self.subtabLabel)
			#if not 'qshot-dev' not in __file__:
			#	self.subtabLabel.hide()
			self.subtabLabel.hide()

	def add_items(self):
		pass

	def _add_create_button(self, force=False):
		if not self.pageIsSubtab():
			if force or self.config_page['page_type'] in config_gui.pages['has_add_entity']:
				self.createButton = butt = QtGui.QPushButton(self)
				self.createButton.setObjectName('createButton-'+self.config_page['page_type'])
				butt.setText('Add '+self.config_page['page_type'])
				butt.setIcon(qicons.actions.new.getQIcon())
				butt.clicked[bool].connect(lambda *x: self.signal_create.emit())
				self.mainLayout.addWidget(butt)

				#if 'qshot-dev' in __file__:
				self.createButton.setStyleSheet(self._buttonStyleSheet)


	def _add_edit_button(self, force=False):
		if not self.pageIsSubtab() \
		   and (force or self.config_page['page_type'] in config_gui.pages['has_edit_entity']):
			butt = widgets.FlatHoverButt(self,
				                         icon=qicons.actions.edit_document.getQIcon())
			butt.clicked.connect(lambda *x: self.signal_command.emit('edit', {}))
			self.mainLayout.addWidget(butt)


	def _add_open_dir_button(self, force=False):
		# Todo: Perhaps have our own class for FolderButton, that is passed
		# entitytype, project etc and selects which menu to show
		if force or self.config_page['page_type'] in config_gui.pages['has_open_dir']:
			butt = self.folderButton = \
			    widgets.FlatHoverButt(self, 'Folders',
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
				butt.clicked[bool].connect(lambda: self.signal_open_dir.emit())
			self.mainLayout.addWidget(butt)


	def add_playback_menu(self):
		from qshot.gui.pages.playback import PlaybackOptionsMenu
##		self.playback_menu_button = butt = widgets.FlatHoverButt(self, 'Playback',
##		                                                   tip='Rv playback settings')
		b = self.playback_menu_button = QtGui.QPushButton(self)
		CONFIG._set_tooltip(b, 'playback_menu_button 38920')
		b.setText('Playback')
		b.setToolTip('Rv playback settings')
		b.setStatusTip('Rv playback settings')
		self.playbackMenu = PlaybackOptionsMenu(self, self.config_global, self.config_page)
		self.playback_menu_button.setMenu(self.playbackMenu)
		self.mainLayout.addWidget(self.playback_menu_button)
##		#butt.setFlat(True)
		b.setMinimumWidth(90)
		self.setPlayerIcon()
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
			if self.config_page.get('debug') is True:
				self.view_buttons = None
				return
			raise Exception('Cannot add view buttons unless view instance is passed to constructor')
		self.add_spacer(1,1,True)
		if 1:#CONFIG.VIEWBUTTONS_VERSION == 3:
			v = self.view_buttons_controller = \
			    qgrid_toolbar.ViewButtonsController(self, self.view_controller)
			self.view_buttons = v.buttonWidget
			self.view_buttons_menuButton = v.menuButton
			self.mainLayout.addWidget(v.menuButton)
			self.mainLayout.addWidget(v.buttonWidget)
##		else:
##			self.view_buttons = qgrid_toolbar.ViewButtonRow(self)
##
##			if CONFIG.VIEWBUTTONS_VERSION == 1:
##				self.view_buttons_menuButton = \
##					qgrid_toolbar.ViewMenuButton(self, self.view_buttons)
##				self.mainLayout.addWidget(self.view_buttons_menuButton)
##			elif CONFIG.VIEWBUTTONS_VERSION == 2:
##				self.view_buttons_menuButton = \
##					qgrid_toolbar.ViewMenuButton2(self, self.view_buttons)
##				self.mainLayout.addWidget(self.view_buttons_menuButton)
##
##			self.view_buttons.blockSignals(True)
##			self.mainLayout.addWidget(self.view_buttons)
##			self.view_buttons.blockSignals(False)
##
##			BUTTONS = self.view_buttons.buttons # oh dear
##			self.view_controller.setupViewButtons(self,
##				button_grid       = BUTTONS['setView_grid'],
##				button_thumbnails = BUTTONS['setviewLayout_box'],
##				button_cards      = BUTTONS['setView_cards'],
##				button_visibility = BUTTONS['setColumnVisibility'],
##				button_grouping   = BUTTONS['setGrouping'],
##				thumbSlider       = self.view_buttons.viewSlider_thumbnails)

	def resizeEvent(self, event):
		super(ToolBar, self).resizeEvent(event)
		if hasattr(self, 'view_buttons'): # why wouldnt it, but got this error on some machines
			if not QtGui.qt5:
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
                    width=None, height=None, focusPolicy=Qt.NoFocus):
	#self.__debug('')
	button = widgets.FlatHoverButt(owner)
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