from __future__ import print_function
import os
import qshot
from qshot import Path, constants
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.toolbar3 as tb3
import qshot.gui.pages.playback as playback
import qshot.qt.widgets as widgets
import qshot.actions.dialogs as acdialogs
import qshot.actions.run_script as acrun
import qshot.entities.shot.page.shot_actions as shot_actions
import qshot.config as CONFIG
from qshot import loggers
import qshot.actions

class ToolBar(tb3.ToolBar,
			  playback.PlaybackButtons):
	toolbar_step_selected = QtCore.Signal(str)

	play          = QtCore.Signal()
	play_selected = QtCore.Signal()
	quickPlay     = QtCore.Signal()
	set_playback_option = QtCore.Signal(str, str)

	_log = loggers.getLogger(__name__+'.ToolBar')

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

			if qshot.DEBUGMODE:
				self.shotCommandsMenu = ShotCommandsMenuFunkyBeta(self, stop_motion)
			else:
				self.shotCommandsMenu = ShotCommandsMenu(self, stop_motion,
														 self._commandCallback)
				self.shotCommandsMenu.runCommandSignal.connect(self.runCommandSignal)
				def fuck(*args):
					self.signal_command.emit(*args)
				self.shotCommandsMenu.signal_command_from_ShotCommandsMenu.connect(self.signal_command)
			self.toolbutton.setMenu(self.shotCommandsMenu)
			self._add_open_dir_button()
		else:
			super(ToolBar, self)._addToolBarItemsFirst()

	def _addToolBarItems(self):
		self._log.debug('')
		projectname = self.config_page['project']['code']

		qth.createSpacer(self.mainLayout, 10, 1, False)
		self.addPlayButton(None, self.mainLayout, label='')
		self.addPlaySelectedButton(None, self.mainLayout, label='')
		if self.page_type in ('Shot', 'Versoon'):
			self.addQuickPlayButton(None, self.mainLayout, label='')

		qth.createSpacer(self.mainLayout, 1, 1, False)
		self.add_step_combo(None, self.mainLayout)
		qth.createSpacer(self.mainLayout, 10, 1, False)

		self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.addPlaybackOptionsButton()
		self.addWidget(QtGui.QLabel('    '))

		if projectname == 'sabeltann': # dbconfig
			self._addSetSailsButton()

	def set_rv_option(self, key, value):
		self.app18.preferences2018.playPrefs[key] = value

	def add_step_combo(self, owner, layout):
		self._log.debug('')
		import qshot.config.tasks as config_tasks
		steps = config_tasks.get_steps(self.page_type,
									   self.project['code'], playable=True)

		self.stepCombo = playback.PlaybackStepCombo(owner, layout, steps=steps,
													page_type=self.page_type)
		def emit(step):
			self._log.debug('emit toolbar_step_selected')
			self.toolbar_step_selected.emit(step)
		self.stepCombo.selectedStepSignal.connect(emit)

	@qshot.catch_errors
	def set_step(self, step, blockSignals):
		if self.stepCombo.getValue() != step:
			self._log.debug(step)
			self.stepCombo.setValue(step, blockSignals)

	def _addPlaylistButton(self):
		# Not in use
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

class ShotCommandsMenu(QtGui.QMenu):
	runCommandSignal = QtCore.Signal(str, dict)
	signal_command_from_ShotCommandsMenu = QtCore.Signal(str, dict)

	def __init__(self, parent, stop_motion):
		super(ShotCommandsMenu, self).__init__(parent)
		mainWindow = parent.config_global.mainwindow_instance

		qth.makeAction(self, 'Create Shots',
					   lambda *x: self.runCommandSignal.emit(
						   qshot.actions.show_shot_editor.__name__, {}),
					   qicons.actions.new.getQIcon())
		#qth.makeAction(self, 'Create Shots (old)',
		#               lambda *x: parent.signal_create.emit(),
		#               qicons.actions.new.getQIcon())

		self.addSeparator()

		def emitShowAddEntitiesWindow():
			self.signal_command_from_ShotCommandsMenu.emit(
				'showAddEntitiesWindow',
				{'entity_type': 'Asset',
				 'guiMessage': 'Drag assets from this window and drop on the shot you want to add it to'}),
		qth.makeAction(self, 'Add Assets',
					   emitShowAddEntitiesWindow,
					   qicons.actions.link.QIcon,
					   objectName=self.objectName()+'/showAddEntitiesWindow')

		if stop_motion:
			self.addSeparator()

			qth.makeAction(self, "Carlos' Window",
						   lambda: acdialogs.showCarlosWindow(mainWindow),
						   qicons.icons.very_happy.getQIcon())

		qth.makeAction(self, 'Show Schedule/Status',
					   lambda: acdialogs.showScheduleWindow(
						   mainWindow, entity_type='Weekly',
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


class ShotCommandsMenuFunkyBeta(ShotCommandsMenu):
	def __init__(self, parent):
		super(ShotCommandsMenu, self).__init__(parent)
		ex = qshot.actions.experimental
		self._commandCallback = ex.findCallback(parent)

		# Create shots command, simple way
		qth.makeAction(self, 'Create Shots (old signal style)',
					   lambda *x: self._commandCallback(constants.DLG_SHOT_EDITOR),
					   qicons.actions.new.getQIcon(),
					   objectName=self.objectName()+'/'+constants.DLG_SHOT_EDITOR)

		ex.ShowShotEditorDialog.happyAction(self, label='Create Shots (funky new way)')

		# Link entities command - new and funky
		ex.ShowLinkEntitiesWindow.happyAction(self, entity_type='Asset',
											  dragWhat='assets', dropOn='shots')

		self.addSeparator()
		# old school
		qth.makeAction(self, "Carlos' Window (old style)",
					   lambda: self._commandCallback('dialogs.showCarlosWindow'),
					   qicons.icons.very_happy.getQIcon())

		# the new wine
		ex.ShowCarlosWindow.happyAction(self, label="Carlos' Window (new style)",
										icon=qicons.icons.very_happy.getQIcon())

		# and then class-less factory style
		def funkyCarlos(parent, entities):
			import qshot.projects.solan3.carlos_thumbnails as carlos
			shots = [x['id'] for x in entities]
			parent._carlosWindow = carlos._showInQshot(parent, shots)

		ex.actionFactory(parent = self,
						 label = "Carlos' Window (factory)",
						 icon = qicons.icons.very_happy.QIcon,
						 commandCallback = self._commandCallback,
						 function = funkyCarlos)

		self.addExportMenu()