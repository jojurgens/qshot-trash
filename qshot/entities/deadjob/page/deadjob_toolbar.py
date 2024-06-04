from qshot import constants as c
import qshot.icons2 as qicons
from qshot.entities.shot.page.shot_toolbar import *
from qshot.entities.shot.page import shot_toolbar
import qshot.qt.qtwidgets as qtw
import qshot.qt.qtwidgets2 as qtw2
import qshot.gui.pages.playback as playback
from qshot.entities.deadjob import page

_DEFAULT_PLAYER = 'djv'

class ToolBar(shot_toolbar.ToolBar):
	page_type = 'Qube'
	def __init__(self, *args, **kwargs):
		super(ToolBar, self).__init__(*args, **kwargs)

		for b in ('setView_cards', 'setView_grid', 'setviewLayout_box'):
			self.view_buttons.buttons[b].hide()

	def _addToolBarItems(self):
		isRenderPage = self.config_page['is_subtab'] is False
		"""
		self.egoButton = qtw2.PushButton(
			self,
			text = '',
			icon = qicons.shotgun.User.getQIcon(),
			objectName = 'egocentricSort',
			flat = True,
			checkable=True,
			checked=page.EGO_SORTING_HACK,
			tip = 'Ego-Centric Sorting',
			clicked = self.toggleEgoCentricSort,
			parentLayout = self,
			styleSheet = ('QPushButton::hover {background: orange;}'
						  ' QPushButton::checked {background: green;}'))
		self.egoButton.setChecked(page.EGO_SORTING_HACK)
		self.egoButton.setContextMenuPolicy( Qt.CustomContextMenu )
		self.egoButton.customContextMenuRequested.connect( self._egoButtonContextMenu )
		qtw.Label('  ', parentLayout=self)
		"""

		self.playButton = qtw2.PushButton(
			self,
			text = '  Play' if isRenderPage else '',
			icon = qicons.film.play_smallArrow_darktheme.getQIcon(),
			objectName = 'qubePlay',
			flat = True,
			tip = 'Play in Rv',
			clicked = lambda x: self.signal_command.emit(c.deadline.play, {}),
			parentLayout = self)

		self.playbackMenuButton = qtw2.PushButton(
			self,
			text = '  Playback',
			tip = 'Playback settings',
			flat = True,
			minimumWidth = 90,
			parentLayout = self)

		self.playbackMenu = PlaybackSettingsMenu(self, self.config_page.project)
		self.playbackMenuButton.setMenu(self.playbackMenu)
		self.playbackMenu.settingChanged.connect(self._setPlayerIcon)
		self._setPlayerIcon()

		qtw2.PushButton(
			self,
			text = '  Batch',
			tip = 'Show selected batch group in Grafana',
			icon = qicons.logos.grafana.QIcon,
			flat = True,
			minimumWidth = 30,
			parentLayout = self,
			clicked = lambda x: self.signal_command.emit(c.deadline.show_batch_in_grafana, {}),
		)

		qtw2.PushButton(
			self,
			text = '  Job',
			tip = 'Show selected job in Grafana',
			icon = qicons.logos.grafana.QIcon,
			flat = True,
			minimumWidth = 30,
			parentLayout = self,
			clicked = lambda x: self.signal_command.emit(c.deadline.show_job_in_grafana, {}),
		)

		if self.project['code']=='sabeltann2':
			qtw2.PushButton(
				self,
				text = '  Buuuurn',
				tip = 'Show Render Burndown',
				icon = qicons.actions.render.QIcon,
				flat = True,
				minimumWidth = 30,
				parentLayout = self,
				clicked = lambda x: self.signal_command.emit('showBurndown', {'step': 'render'}),
			)


		def setGrouping(*x):
			from qshot.qgrid.grouping import GroupingDialog
			dlg = GroupingDialog(self, self.page._pageApp, self.page.pageGrid)
			dlg.show()

		self.openButton = qtw2.PushButton(
			self,
			text = 'Output Folder' if isRenderPage else '',
			icon = qicons.folder_open.getQIcon(),
			objectName = 'qubeOpenOutDir',
			flat = True,
			tip = 'Open output folder',
			clicked = lambda x: self.signal_command.emit(c.deadline.open_destdir, {}),
			parentLayout = self)

		self.groupingButton = qtw2.PushButton(
			self,
			text = '',
			icon = qicons.Icon(qshot.ROOT + '/qgrid2/icons/16/grouping-no-arrow.png').getQIcon(),
			objectName = 'qubePlay',
			flat = True,
			tip = 'Set grid grouping',
			minimumWidth = 50,
			clicked = setGrouping,
			parentLayout = self)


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

	def toggleEgoCentricSort(self):
		page.EGO_SORTING_HACK = not page.EGO_SORTING_HACK
		self.signal_reload_grid.emit()

	def _egoButtonContextMenu(self, position):
		def setUser(user):
			page.EGO_SORTING_HACK = user['login']
			self.signal_reload_grid.emit()
		if not hasattr(self, 'egoMenu'):
			from qshot.gui.widgets.loginWidget import UserListMenu
			self.egoMenu = UserListMenu(self)
			self.egoMenu.userSelectedSignal.connect(setUser)
		globalPosition = self.egoButton.mapToGlobal(position)
		self.egoMenu.exec_(globalPosition)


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

##from qshot.gui.widgets.loginWidget import UserListMenu
##class SecretUserMenu(QtGui.QMenu):
##	_users = None
##	def __init__(self):
