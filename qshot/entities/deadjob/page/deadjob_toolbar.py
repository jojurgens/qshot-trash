import os, time
import datetime as dt
from qshot import constants as c
from qshot.entities.shot.page.shot_toolbar import *
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2
import qshot.gui.pages.playback as playback

_DEFAULT_PLAYER = 'djv'

class ToolBar(ToolBar):
	page_type = 'Qube'
	def __init__(self, *args, **kwargs):
		super(ToolBar, self).__init__(*args, **kwargs)

		for b in ('setView_cards', 'setView_grid', 'setviewLayout_box'):
			self.view_buttons.buttons[b].hide()

	def _addToolBarItems(self):
		isRenderPage = self.config_page['is_subtab'] is False

		self.openButton = qtw2.PushButton(
			self,
			text = 'Output Folder' if isRenderPage else '',
			icon = qicons.folder_open.getQIcon(),
			objectName = 'qubeOpenOutDir',
			flat = True,
			tip = 'Open output folder',
			clicked = lambda x: self.signal_command.emit(c.deadline.open_destdir, {}),
			parentLayout = self)

		self.playButton = qtw2.PushButton(
			self,
			text = 'Play' if isRenderPage else '',
			icon = qicons.film.play_smallArrow_darktheme.getQIcon(),
			objectName = 'qubePlay',
			flat = True,
			tip = 'Play in Rv',
			clicked = lambda x: self.signal_command.emit(c.deadline.play, {}),
			parentLayout = self)

		def setGrouping(*x):
			from qshot.qgrid2.grouping import GroupingDialog
			dlg = GroupingDialog(self, self.page.app18, self.page.pageGrid)
			dlg.show()

		self.groupingButton = qtw2.PushButton(
			self,
			text = 'Grouping',
			icon = qicons.Icon(qshot.ROOT + '/qgrid2/icons/16/grouping-no-arrow.png').getQIcon(),
			objectName = 'qubePlay',
			flat = True,
			tip = 'Set grid grouping',
			clicked = setGrouping,
			parentLayout = self)

		self.playbackMenuButton = qtw2.PushButton(
			self,
			text = 'Playback',
			tip = 'Playback settings',
			flat = True,
			minimumWidth = 90,
			parentLayout = self)

		self.playbackMenu = PlaybackSettingsMenu(self, self.config_page.project)
		self.playbackMenuButton.setMenu(self.playbackMenu)
		self.playbackMenu.settingChanged.connect(self._setPlayerIcon)
		self._setPlayerIcon()

		if not isRenderPage:
			[b.setFixedSize(24,24) for b in (self.groupingButton,self.openButton, self.playButton)]

	def _setPlayerIcon(self, changedSettings=None):
		playWith = self.app18.preferences2018.playPrefs.get('deadjobs_player', _DEFAULT_PLAYER)
		if changedSettings:
			if 'deadjobs_player' in changedSettings:
				playWith = changedSettings['deadjobs_player']
		if 'djv' in playWith:
			self.playbackMenuButton.setIcon(qicons.apps.djv.getQIcon())
		else:
			self.playbackMenuButton.setIcon(qicons.apps.rv.getQIcon())

	@qshot.catch_errors
	def save_settings(self):
		return
		data = self.getFilters()
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self._settings_name, data)
		return qsettings, data


	@qshot.catch_errors
	def apply_settings(self):
		return

class PlaybackSettingsMenu(playback.PlaybackSettingsMenu):

	def build(self):
		app = qshot.get_app(self)
		settings = self._menuSettings()
		player = self._menuSettings().get('deadjobs_player') or 'djv'

		self._actionGroups['deadjobs_player'] = QtGui.QActionGroup(self, enabled=True)
		self._actionGroups['deadjobs_player'].setExclusive(True)

		self.createAction(
			'Play in Djv', 'deadjobs_player',
			lambda x: self.setSettingsValue('deadjobs_player', 'djv'),
			self._actionGroups['deadjobs_player'],
			checked = player=='djv',
			parent = self)
		self.createAction(
			'Play in Rv', 'deadjobs_player',
			lambda x: self.setSettingsValue('deadjobs_player', 'rv'),
			self._actionGroups['deadjobs_player'],
			checked = player=='rv',
			parent = self)


		self.addSeparator()
		self._actions_rvpush()
		self.addSeparator()