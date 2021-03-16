from __future__ import print_function
import os
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
from qshot.lib.qpath import Path
import qshot.gui.toolbar3 as tb3
import qshot.gui.pages.playback as playback
import qshot.qt.widgets as widgets
import qshot.actions.dialogs as acdialogs
import qshot.actions.run_script as acrun
import qshot.entities.shot.page.shot_actions as shot_actions
import qshot.config as CONFIG
from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)


class ToolBar(tb3.ToolBar,
              playback.PlaybackButtons):
	toolbar_step_selected = QtCore.Signal(str)

	play          = QtCore.Signal()
	play_selected = QtCore.Signal()
	set_playback_option = QtCore.Signal(str, str)

	__debug = getLogger(_LOGNAME+'.ToolBar').debug

	def _addToolBarItemsFirst(self):
		if (self.page.gui.isSubTab()
			and hasattr(self.page, 'HACKSHIT_EntityTabWidget_Page')
			and self.page.HACKSHIT_EntityTabWidget_Page.page_type=='Slate'):
			self._add_open_dir_button()
			return
		if self.config_page['projectname']==qshot.KARDEMOMMEBY and self.page_type=='Shot':
			butt =  widgets.FlatHoverButt(self,
										  text = 'Go to Slates',
										  tip = 'Show slates connected to selected shots',
										  icon = qicons.arrow.thin_left_12.getQIcon())
			butt.clicked.connect(self.jumpToSlate)
			self.mainLayout.addWidget(butt)

		stop_motion = (self.config_page['project']
		               and self.config_page['project'].get('technique') == 'Stop Motion')

		if self.config_page['page_type'] == 'Shot': # stop_motion and
			self.toolbutton = butt = widgets.FlatHoverButt(self,
														   text = 'Shot Commands',
														   icon=qicons.shotgun.Shot.getQIcon())
			self.toolbutton.setStyleSheet('font-weight:bold;text-align:left;')
			self.mainLayout.addWidget(self.toolbutton)

			self_entityCommandMenu = EntityCommandsMenu(self, stop_motion)
			self.toolbutton.setMenu(self_entityCommandMenu)
			self._add_open_dir_button()
		else:
			super(ToolBar, self)._addToolBarItemsFirst()

	def _addToolBarItems(self):
		self.__debug('')
		projectname = self.config_page['project']['code']

		qth.createSpacer(self.mainLayout, 10, 1, False)
		self.add_play_button(None, self.mainLayout, label='')
		self.add_play_selected_button(None, self.mainLayout, label='')

		qth.createSpacer(self.mainLayout, 1, 1, False)
		self.add_step_combo(None, self.mainLayout)
		qth.createSpacer(self.mainLayout, 10, 1, False)

		self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.addPlaybackOptionsButton()
		self.addWidget(QtGui.QLabel('    '))
		if qshot.config.beta.PLAYLISTS:
			self._addPlaylistButton()

		if projectname == 'sabeltann': # dbconfig
			self._addSetSailsButton()

	def set_rv_option(self, key, value):
		self.app18.preferences2018.playPrefs[key] = value

	def add_step_combo(self, owner, layout):
		self.__debug('')
		import qshot.config.tasks as config_tasks
		steps = config_tasks.get_steps(self.page_type, self.project['code'],
		                                playable=True)

		if self.project['code']=='rulletrappen' and 'light' in steps:
			steps.pop(steps.index('layout'))
			steps.pop(steps.index('block'))
			steps.pop(steps.index('light'))

		self.stepCombo = playback.PlaybackStepCombo(owner, layout, steps=steps,
		                                            page_type=self.page_type)
		self.stepCombo.currentIndexChanged.connect(self._emit_step_selected)

	def _emit_step_selected(self, *x):
		self.__debug('emit toolbar_step_selected')
		self.toolbar_step_selected.emit(self.stepCombo.getValue())

	@qshot.catch_errors
	def set_step(self, step, blockSignals):
		self.__debug(step)
		self.stepCombo.setValue(step, blockSignals)

	def _addPlaylistButton(self):
		b = widgets.createCommandButton(self.mainLayout, 'Playlists',
		                                lambda *x: self.signal_showDialog.emit('playlistEditor'),
		                                qicons.shotgun.MocapSetup.QIcon, flat=False,
		                                objectName=self.objectName()+'/PlaylistButton')
		self.playlistButton = b

	def _addSetSailsButton(self): # sabeltann specific
		import qshot.projects.sabeltann as sabeltann
		b = widgets.createCommandButton(self.mainLayout, 'Set Sails',
		                                lambda: self.signal_showDialog.emit('setSails'),
		                                qicons.icons.sailboat.QIcon, flat=False,
		                                objectName=self.objectName()+'/TaskStatusButton')
		self.setSailsButton = b

	def _angelsPlayInVlcCommand(self):
		seq = self.page.ENTITY_LIST2[0]['seqname']
		tpl = (r'N:\kardemommeby\feature\editorial\qshot_import\animatic00'
			   r'\{0}_animatic00_v00%i\{0}_animatic00_v00%i_h264.mov').format(seq)
		for i in [5,4,3,2,1]:
			pth = tpl % (i, i)
			if Path(pth).exists():
				cmd = r'"C:\Program Files\VideoLAN\VLC\vlc.exe" %s' % pth
				print(cmd)
				os.system(cmd)
				return
		raise OSError(pth)

	def jumpToSlate(self):
		slected = self.page.selectedEntities()
		if not slected:
			QtGui.QMessageBox.warning(self, 'Show what?', 'Nothing selected', QtGui.QMessageBox.Ok)
			return
		shotnames = [s['code'] for s in slected]
		self.signal_command.emit('goToPage', {'page': 'Slate',
											  'project': slected[0]['project'],
											  'textSearch': ' '.join(shotnames)})


class EntityCommandsMenu(QtGui.QMenu):
	def __init__(self, parent, stop_motion):
		super(EntityCommandsMenu, self).__init__(parent)
		window = self.parent().parent().topLevelWidget()

		if stop_motion:
			qth.makeAction(self, 'Qtake 2 beta...',
				       lambda *x: parent.signal_command.emit('show_qtake2__selected_shot',
				                                             {'caller': 'shot toolbar menu'}),
				       qicons.film.camera_negative,
					   enabled=False)
			self.addSeparator()

		qth.makeAction(self, 'Create Shots',
                       lambda *x: parent.signal_create.emit(),
                       qicons.actions.new.getQIcon())
		self.addSeparator()

		qth.makeAction(self, 'Add Assets',
					   lambda *x: parent.signal_command.emit('showAddEntitiesWindow',
														 {'entity_type': 'Asset'}),
                       qicons.actions.link.getQIcon())
		if stop_motion:
			self.addSeparator()
			mainWindow = parent.config_global.mainwindow_instance


			qth.makeAction(self, "Carlos' Window",
	                       lambda: acdialogs.showCarlosWindow(window),
	                       qicons.icons.very_happy.getQIcon())

		qth.makeAction(self, 'Show Schedule/Status',
					   lambda: acdialogs.showScheduleWindow(
										  window, entity_type='Weekly',
										  projectname=self.parent().project['code']),
					   qicons.view.calendar.getQIcon())

		self.addExportMenu()


	def addExportMenu(self):
		import qshot.gui.menus as menus
		tb = self.parent()
		self.exportMenu	= menus.ExportMenuController(self, tb.app18,
		                                                tb.config_page['page_type'],
		                                                'toolbar')
		def dang(*x):
			tb.signal_command.emit(*x)
		self.exportMenu.signal_command.connect(
            lambda *x: dang(*x))
		self.addMenu(self.exportMenu.menu)