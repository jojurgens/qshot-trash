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
	page_type = 'Shot'
	toolbar_step_selected = QtCore.Signal(str)

	play          = QtCore.Signal()
	play_selected = QtCore.Signal()
	set_playback_option = QtCore.Signal(str, str)

	__debug = getLogger(_LOGNAME+'.ToolBar').debug

	def _addToolBarItemsFirst(self):
		self._addTitleLabel()
		stop_motion = (self.config_page['project']
		               and self.config_page['project'].get('technique') == 'Stop Motion')
		if not stop_motion \
		   or self.config_page['page_type'] != 'Shot':
			# this is used by seq page etc as well, fix later
			# actually, the below code is sm only
			super(ToolBar, self)._addToolBarItemsFirst()
			return

		if self.config_page['objectName2018'] == 'MovieDrop':
			return

		self.toolbutton = butt = widgets.FlatHoverButt(self,
		                        text = 'Shot Commands',
		                        icon=qicons.shotgun.Shot.getQIcon())
		self.toolbutton.setStyleSheet('font-weight:bold;text-align:left;')
		self.mainLayout.addWidget(self.toolbutton)

		self.toolbutton.setMenu(EntityCommandsMenu(self, stop_motion))

		if stop_motion and self.config_page['page_type'] == 'Shot':
			self._add_open_dir_button()

	#def addExportMenu(self):                 #
	#	import qshot.gui.menus as menus       #
	#	self.exportMenu	= \                   #
	#	    menus.ExportMenuController(self,  # tb.appx, self.config_page['page_type'], 'toolbar')
	#	self.exportMenu.menu.signal_command.c # onnect(
	#	    lambda *x: self.signal_command.em # it(*x))
	#	self.addSeparator()                   #
	#	for ac in self.exportMenu.actions:    #
	#		self.addAction(ac)                #

	def _addToolBarItems(self):
		self.__debug('')
		#super(ToolBar, self)._addToolBarItems()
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

		if projectname == 'kardemommeby': # dbconfig
			self._addAngelsVlcButton()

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

	def _addAngelsVlcButton(self): # kardemomme temphack
		b = widgets.createCommandButton(self.mainLayout, "Angel's VLC Button",
		                                self._angelsPlayInVlcCommand,
		                                qicons.apps.vlc.QIcon, flat=False,
		                                objectName=self.objectName()+'/angelsVlcButton')
		self.angelButton = b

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


class EntityCommandsMenu(QtGui.QMenu):
	def __init__(self, parent, stop_motion):
		super(EntityCommandsMenu, self).__init__(parent)
		window = self.parent().parent().topLevelWidget()

		if stop_motion:
			qth.makeAction(self, 'Qtake...',
				       lambda *x: parent.signal_command.emit('show_qtake__selected_shot',
				                                             {'caller': 'shot toolbar'}),
				       qicons.film.camera_negative)
			qth.makeAction(self, 'Qtake 2 beta...',
				       lambda *x: parent.signal_command.emit('show_qtake2__selected_shot',
				                                             {'caller': 'shot toolbar'}),
				       qicons.film.camera_negative)
			self.addSeparator()
		qth.makeAction(self, 'Create Shots',
                       lambda *x: parent.signal_create.emit(),
                       qicons.actions.new.getQIcon())

		if stop_motion:
			self.addSeparator()
			mainWindow = parent.config_global.mainwindow_instance

			qth.makeAction(self, 'Show Schedule/Status',
	                       lambda: acdialogs.showScheduleWindow(
	                                          window, entity_type='Weekly',
	                                          projectname='hakkebakke'),
	                       qicons.view.calendar.getQIcon())

			qth.makeAction(self, "Carlos' Window",
	                       lambda: acdialogs.showCarlosWindow(window),
	                       qicons.icons.very_happy.getQIcon())

			qth.makeAction(self, "Extract Xsheet Dialogue",
		                   lambda: acrun.extractXsheetDialogue(),
		                   qicons.filetypes.xml.getQIcon())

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
