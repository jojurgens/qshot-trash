from qshot.qt.widgets import busySpinner
from qshot.lib.qpath import Path
from qshot.gui.toolbar import *
import qshot.gui.toolbar2 as tb2
import qshot.gui.menus2 as menus2
from qshot.gui.widgets import RotatedLabel
import qshot.config as CONFIG


TASKFILTERS = False
PLAYBUTTONS = True

class _ToolbarButtons(object):
	__logname = 'qgui.toolbars._ToolbarButtons'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def add_play_button(self, owner, layout, label='Play', w=25, h=20): # w 60
		return tb2.make_iconbutton(owner, layout, label,
		                            qicons.film.play_darktheme,
		                            self._emit_play,
		                            #iconWidth=18, iconHeight=18,
		                            tooltip = 'Play Sequence in Rv (Control+Spacebar)'
		                            )


	def add_play_selected_button(self, owner, layout, label='Play Selected', w=25, h=20):
		return tb2.make_iconbutton(owner, layout, label,
		                            qicons.film.play_smallArrow_darktheme,
		                            self._emit_play_selected,
		                            tooltip = 'Play Selected Shots in Rv (Spacebar)')


	def add_play_options_button(self, owner, layout, label='Playback Options', w=25, h=20):
		button = tb2.make_iconbutton(owner, layout, label,
		                              qicons.film.playback_config,
		                              iconWidth=21, iconHeight=17,
		                              tooltip = 'Playback options')
		menu = menus2.PlaybackOptionsMenu(self, self.DADDY.globalGridConfig)
		button.setMenu(menu)

		menu.set_playback_option.connect(self.set_playback_option)
		return button, menu


	def _emit_play(self, *x):
		self.__signal('emit play')
		self.play.emit()


	def _emit_play_selected(self, *x):
		self.__signal('emit play_selected')
		self.play_selected.emit()


	def add_export_button(self, owner, layout):
		return tb2.make_iconbutton(owner, layout, '',
		                       qicons.film.film_grey,
		                       self.export,
		                       tooltip = 'Export shots to Quicktime with Rvio')


	def setup_folder_button(self):
		self.__debug('')
		button = \
		    tb2.make_iconbutton(None, self.layout, '',
		                     qicons.actions.nounproject_folder_open,
	        #lambda x: self.show_panel.emit('take'),
		    )

		menu = qshot.gui.menus2.FolderMenu(button, self.DADDY)
		button.setMenu(menu)

		return button, menu

	def setup_maya_mega_button(self, owner, layout):
		import qshot.programs.maya.menus2 as maya_menus#import MayaCommandsMenu
		reload(maya_menus)

		button = tb2.make_iconbutton(owner, layout, '',
		                         qicons.maya_logo,
		                         None,
		                         tooltip = 'Maya Commands',
		                         flat = True)

		if 'maya' not in sys.executable and not 'jj' in __file__:
			self.maya_commands_button.hide()

		menu = maya_menus.MayaCommandsMenu(self, all_items=False)

		menu.cmd_submit_playblast()
		menu.cmd_playblast_cleanup()
		menu.addSeparator()

		menu.cmd_show_playlist()
		menu.cmd_show_playlist_editor()
		menu.addSeparator()


		menu.camera_menu(menu)
		menu.addSeparator()
		menu.imageplane_menu(menu)
		menu.addSeparator()

		menu.cmd_set_shot_handles()
		menu.cmd_fix_audio_bug()
		menu.addSeparator()

		menu.cmd_publish_shotlist()

		button.setMenu(menu)

		return button, menu



	def setup_maya_button(self, owner, layout):
		import qshot.programs.maya.menus2 as maya_menus#import MayaCommandsMenu
		reload(maya_menus)

		button = tb2.make_iconbutton(owner, layout, '',
		                         qicons.maya_logo,
		                         None,
		                         tooltip = 'Maya Commands',
		                         flat = True)

		if 'maya' not in sys.executable and not 'jj' in __file__:
			self.maya_commands_button.hide()

		menu = maya_menus.MayaCommandsMenu(self, all_items=False)

		menu.cmd_submit_playblast()
		menu.cmd_playblast_cleanup()
		menu.addSeparator()

		menu.cmd_show_playlist()
		menu.cmd_show_playlist_editor()
		menu.addSeparator()

		menu.cmd_publish_shotlist()

		button.setMenu(menu)

		return button, menu


	def setup_maya_scenes_button(self, layout, owner):
		import qshot.programs.maya.menus2 as maya_menus#import MayaCommandsMenu
		reload(maya_menus)

		button = \
	        tb2.make_iconbutton(owner, layout, '',
	                             qicons.filetypes.ma,
	                             None,
	                             tooltip = 'Open Maya Scenes',
	                             flat = True)
		menu = maya_menus.MayaScenesMenu(self)
		button.setMenu(menu)

		return button, menu


	def setup_maya_camera_button(self):
		self.__debug('')
		button = \
	    tb2.make_iconbutton(None, self.layout, '', qicons.maya.camera,
	        #lambda x: self.show_panel.emit('take'),
	        tooltip = 'Show Take Info panel')

		import qshot.programs.maya.menus2 as maya_menus#import MayaCommandsMenu
		reload(maya_menus)

		menu = maya_menus.MayaCommandsMenu(self, all_items=False)
		menu.camera_menu(menu)
		menu.addSeparator()
		menu.imageplane_menu(menu)

		button.setMenu(menu)

		return button, menu


	def setup_maya_sequencer_button(self):
		self.__debug('')
		button = \
	    tb2.make_iconbutton(None, self.layout, '',
		                     qicons.maya.camera_sequencer)

		import qshot.programs.maya.menus2 as maya_menus#import MayaCommandsMenu
		reload(maya_menus)

		menu = maya_menus.MayaCommandsMenu(self, all_items=False)
		menu.cmd_set_shot_handles()
		menu.cmd_fix_audio_bug()

		button.setMenu(menu)

		return button, menu

	def setup_nuke_button(self):
		self.__debug('')
		button = tb2.make_iconbutton(None, self.layout, '', qicons.apps.nuke_bw,
	        #lambda x: self.show_panel.emit('take'),
	        tooltip = 'Show Take Info panel')

		menu = QtGui.QMenu(self)
		button.setMenu(menu)
		button.setStyleSheet(tb2.stylesheet_button)

		action = QtGui.QAction(self)
		action.setText('Create comp files/folders')
		action.triggered.connect(self.emit_submit_setup_shot)
		menu.addAction(action)

		action = QtGui.QAction(self)
		action.setText('Submit Render')
		action.setEnabled(False)
		menu.addAction(action)

		action = QtGui.QAction(self)
		action.setText('Do some shit')
		action.setEnabled(False)
		menu.addAction(action)

		return button, menu



	def emit_submit_setup_shot(self, *x):
		self.__signal('')
		rows = self.DADDY.view().getSelected()
		seqs_shots = [(row.item.getValue('seqname'), row.item.getValue('shotname')) \
		              for row in rows]

		import projects.solan.setup_shot as setup_shot
		reload(setup_shot)
		compfiles = []
		for seq, shot in seqs_shots:
			setup_shot.setup_shot(seq, shot, test=True)


class ShotToolbar(tb2.ToolBar, _ToolbarButtons):
	toolbar_sequence_selected = QtCore.pyqtSignal(str)
	toolbar_step_selected = QtCore.pyqtSignal(str)

	play          = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export        = QtCore.pyqtSignal()
	show_panel    = QtCore.pyqtSignal(str)
	set_playback_option = QtCore.pyqtSignal(str, str)


	if TASKFILTERS:
		toolbar_filters_changed = QtCore.pyqtSignal()

	__logname = 'qgui.toolbars.ShotToolbar'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	steps = ('anim','light','render','vfx','comp')

	def __init__(self, parent, owner, width=None, height=None, color=None,
	             horizontal=True, view_controller=None, DADDY=None,
	             ENTITY_TYPE='', PROJECTNAME='', STEPS=None, APP_ID=None):
		self.entity_type = ENTITY_TYPE
		self.projectname = PROJECTNAME
		self.steps = STEPS
		self._app_id = APP_ID
		self.DADDY = DADDY
		self.owner = owner

		super(ShotToolbar, self).__init__(parent, width, height, color,
		                                  horizontal, view_controller)

		#self.mainLayout.setContentsMargins(0,10,0,0)#ltrb


	def add_items(self):
		self.__debug('')

		if CONFIG.debug['show_layout_labels']:
			self.mainLayout.addWidget(QtGui.QLabel('shot_toolbar.ShotToolbar'))

		#tb2.add_spacer(self.mainLayout, 10, 1, False)

		seq = self.add_sequence_combo()
		self.mainLayout.addWidget(seq)

		if PLAYBUTTONS:
			tb2.add_spacer(self.mainLayout, 10, 1, False)
			self.add_play_button(None, self.mainLayout, label='')
			self.add_play_selected_button(None, self.mainLayout, label='')
			self.add_play_options_button(None, self.mainLayout, label='')

		tb2.add_spacer(self.mainLayout, 1, 1, False)
		self.add_step_combo(None, self.mainLayout)
		tb2.add_spacer(self.mainLayout, 10, 1, True)

		if TASKFILTERS:
			self.taskfilters = TaskFilters(self, None,
		                               self._app_id, projectname=self.projectname)
			self.mainLayout.addWidget(self.taskfilters)

			self.taskfilters.hide()

			for step, widgets in self.taskfilters.things.items():
				widgets['artist_combo'].currentIndexChanged.connect(
					self._emit_filters_changed)
				#    lambda x: self.toolbar_filters_changed.emit())
				widgets['status_combo'].currentIndexChanged.connect(
					self._emit_filters_changed)

			self.taskfilters.comments.changed.connect(
				    self._emit_filters_changed)
			self.taskfilters.cleared.connect(
				    self._emit_filters_changed)




		#tb2.add_spacer(self.mainLayout, 1, 1, True)
		#self.view_buttons = tb2.ViewButtons(self)
		#self.mainLayout.addWidget(self.view_buttons)
		#self.mainLayout.insertWidget(0, self.view_buttons.button_setSidebar)



##	def __add_play_button(self, owner, layout, label='Play', w=60, h=20):
##		#label = ''
##		return tb2.make_iconbutton(owner, layout, label,
##		                       qicons.film.play_darktheme,
##		                       #self._emit_play,
##		                       #iconWidth=18, iconHeight=18,
##		                       height=h, width=w,
##		                       tooltip = 'Play Sequence in Rv (Control+Spacebar)'
##		                       )
##
##
##	def __add_play_selected_button(self, owner, layout, label='Play Selected', w=100, h=20):
##		return tb2.make_iconbutton(owner, layout, label,
##		                            qicons.film.play_smallArrow_darktheme,
##		                            #self._emit_play_selected,
##		                            height=h, width=w,
##		                            tooltip = 'Play Selected Shots in Rv (Spacebar)')
##
##
##	def __add_play_options_button(self, owner, layout, label='', w=25, h=20):
##		button = tb2.make_iconbutton(owner, layout, label,
##		                              qicons.film.playback_config,
##		                              height=h, width=w,
##		                              #iconWidth=21, iconHeight=17,
##		                              tooltip = 'Playback options')
##		menu = menus2.PlaybackOptionsMenu(self, self.owner.globalGridConfig)
##		button.setMenu(menu)
##
##		#menu.set_playback_option.connect(self.set_playback_option)
##		return button, menu


	if TASKFILTERS:
		def _emit_filters_changed(self, *x):
			self.__signal('_emit_filters_changed')
			self.toolbar_filters_changed.emit()


	def add_sequence_combo(self):
		self.__debug('')
		self.seqCombo = SequenceComboLayout(self)
		self.seqCombo.build()
		self.seqCombo.combo.currentIndexChanged.connect(self.on_sequence_selected)
		self.seqCombo.combo.completed.connect(self.on_sequence_selected)
		return self.seqCombo

	def fill_seqlist(self, sequences):
		self.__debug('')
		self.seqCombo.fill_seqcombo(sequences)


	def set_seqname(self, seqname, blockSignals):
		self.__debug(seqname)
		self.seqCombo.setValue(seqname)


	def on_sequence_selected(self, *x): # signal
		self.__signal('emit toolbar_sequence_selected')
		self.toolbar_sequence_selected.emit(self.seqCombo.getValue())


	def add_step_combo(self, owner, layout):
		self.__debug('')
		steps = ('block','light','comp')
		self.stepCombo = StepCombo(owner, layout, steps=steps)
		#if not CONFIG.DOUBLE_TOOLBAR:
		#	self.stepCombo.setMaximumWidth(40)
		self.__signal('connect StepCombo.currentIndexChanged > ToolBar._emit_step_selected')
		self.stepCombo.currentIndexChanged.connect(self._emit_step_selected)


	def _emit_step_selected(self, *x):
		self.__signal('emit toolbar_step_selected')
		self.toolbar_step_selected.emit(self.stepCombo.getValue())


	def set_step(self, step, blockSignals):
		self.__debug(step)
		try:
			self.stepCombo.setValue(step, blockSignals)
		except:
			self.__debug('stepCombo error')


class ToolButtonBar(QtGui.QFrame, _ToolbarButtons):
	#button_size = (,30)
	__logname = 'qgui.pages.shot.toolbar.ToolButtonBar'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	play          = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export        = QtCore.pyqtSignal()
	show_panel    = QtCore.pyqtSignal(str)
	set_playback_option = QtCore.pyqtSignal(str, str)

	def __init__(self, parent=None, DADDY=None, projectname='', width=45, *args, **kwargs):
		super(ToolButtonBar, self).__init__(parent)

		self.DADDY = DADDY
		self.projectname = projectname

		self.setFixedWidth(40)
		if QtGui.QApplication.instance().DARK_SCHEME:
			self.setStyleSheet("background-color: rgb(60,60,60);")

		self.setFrameShape(QtGui.QFrame.NoFrame)
		self.setFrameShadow(QtGui.QFrame.Raised)

		self.layout = QtGui.QVBoxLayout(self)
		self.layout.setMargin(0)
		self.layout.setSpacing(15)

		if CONFIG.debug['show_layout_labels']:
			self.layout.addWidget(RotatedLabel('shot_toolbar.ToolButtonBar', 90))

		# empty top area - height is toolbar.height - layout.spacing
		tb2.add_spacer(self.layout, 1, 40, False)

		self.setLayout(self.layout)

		self.add_items()

		for thing in self.__dict__.values():
			if isinstance(thing, QtGui.QPushButton):
				thing.setStyleSheet(tb2.stylesheet_button)
			if isinstance(thing, QtGui.QMenu):
				thing.setStyleSheet(tb2.stylesheet_menu)

		self.add_spinner()

	def add_spinner(self):
		layout = QtGui.QHBoxLayout(self)
		self.counter = QtGui.QLabel(self)

		self.counter.setText('1')
		self.counter.setStyleSheet('{font-color:grey}')
		self.spinner = Spinner(self, self.counter)

		layout.addWidget(self.spinner)
		layout.addWidget(self.counter)
		#layout.setContentsMargins(0)#ltrb
		layout.setMargin(6)#ltrb
		layout.setSpacing(5)
		self.layout.addLayout(layout)

		import sqlalchemy.log
		if hasattr(sqlalchemy.log.InstanceLogger, 'CUNT'):
			self.query_counter = QtGui.QLabel(self)
			layout.addWidget(self.query_counter)
			def count_queries(*x):
				self.query_counter.setText(str(sqlalchemy.log.InstanceLogger.CUNT))

			timer = QtCore.QTimer()
			timer.timeout.connect(count_queries)
			timer.start(1000) # every 1 seconds

		self.spinner.hide()
		self.counter.hide()

		return layout

		#self.spinner.hide()



	def add_items(self):

		self.play_button = \
		    self.add_play_button(None, self.layout)
		self.play_selected_button = \
		    self.add_play_selected_button(None, self.layout)
		self.playOptionsButton, self.playOptionsMenu = \
		    self.add_play_options_button(None, self.layout)
		self.export_button = \
		    self.add_export_button(None, self.layout)

		if PLAYBUTTONS:
			self.play_button.hide()
			self.play_selected_button.hide()
			self.playOptionsButton.hide()

		self.play_button.setText('')
		self.play_selected_button.setText('')
		self.export_button.setText('')

		self.showPanelButton = \
		    tb2.make_iconbutton(None, self.layout, '',
		                         qicons.view.thumb_and_text_grey,
		                         lambda x: self.show_panel.emit('take'),
		                         tooltip = 'Show Take Info panel')

		self.folder_button, self.folder_menu = self.setup_folder_button()

##		self.nuke_button, self.nuke_menu = \
##		    self.setup_nuke_button()

##		#if 'maya' in sys.executable:
##		self.maya_button, self.maya_menu = \
##	        self.setup_maya_button(None, self.layout)
##		self.maya_camera_button, self.maya_camera_menu = \
##	        self.setup_maya_camera_button()
##		self.maya_button, self.maya_menu = self.setup_maya_sequencer_button()
##
##

		self.maya_mega_button, self.maya_mega_menu = \
	        self.setup_maya_mega_button(None, self.layout)

		self.maya_scenes_button, self.maya_scenes_menu = \
			    self.setup_maya_scenes_button(self.layout, None)

		def nukeWiNdoWShiT():
			import qshot.programs.nuke.gui.load_shot as load_shot
			gui = load_shot.QreadGui()
			gui.show()

		self.nukeMenuButton = QtGui.QPushButton('')
		self.nukeMenuButton.setFlat(True)
		self.nukeMenuButton.setIcon(qicons.apps.nuke_bw.getQIcon())
		self.layout.addWidget(self.nukeMenuButton)
		self.nukeMenuButton.clicked.connect(nukeWiNdoWShiT)

		self.mayaMenuButton = QtGui.QPushButton('')
		self.mayaMenuButton.setFlat(True)
		self.mayaMenuButton.setIcon(qicons.apps.qube_grey.getQIcon())
		self.layout.addWidget(self.mayaMenuButton)

		self.mayaMenuButton = QtGui.QPushButton('')
		self.mayaMenuButton.setFlat(True)
		self.mayaMenuButton.setIcon(qicons.apps.rv_bw.getQIcon())
		self.layout.addWidget(self.mayaMenuButton)

		self.qtrayButton = QtGui.QPushButton('')
		self.qtrayButton.setFlat(True)
		self.layout.addWidget(self.qtrayButton)
		#try:
		import qtools.systray
		menu = qtools.systray.StandaloneMenu(self)
		self.qtrayButton.setMenu(menu)
		self.qtrayButton.setIcon(QtGui.QIcon(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\gui\resources\icons\qvisten\qvisten_bw.png"))
		self.qtrayButton.setStyleSheet('''QPushButton::menu-indicator {
				subcontrol-origin: padding;
				subcontrol-position: right bottom;
				left: 896px;
			}''')

##		except:
##			print "goddamn retarded linux can't import pyw"
##			#sys.path.append(__file__.split('qshot')[0])
##			#import qtools.systray


		self.layout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Minimum,
		                                      QtGui.QSizePolicy.Expanding))





class Spinner(busySpinner.Busy_Indicator_Widget):
	def __init__(self, parent, label):
		super(Spinner, self).__init__(parent)
		self._label = label
		#self.thread_manager = None

	def on_thread_started(self, thread_manager):
		self.startAnimation()
		self.show()
		if len(thread_manager.running_threads)>1:
			self._label.show()
		self.set_label_and_tooltip(thread_manager)
		#QtGui.QApplication.processEvents()
		#self.thread_manager = thread_manager

	def on_thread_stopped(self, thread_manager):
		thread_count = len(thread_manager.running_threads)
		if thread_count == 0:
			self.hide()
			self._label.hide()
			self.stopAnimation()
		self.set_label_and_tooltip(thread_manager)
		#self.set_thread_counter(thread_manager)

	def set_label_and_tooltip(self, thread_manager):
		running_threads = thread_manager.running_threads.values()
		count = len(running_threads)
		self._label.setText(['',str(count)][count>1])

		#thread_descriptions = []
		#for t in running_threads
		# round(time.time()-t.time_started, 3)
		tooltip = '\n'.join(sorted([t.description for t in running_threads]))
		#    ['%s - %s' % (t.description, round(time.time()-t.time_started, 3))\
		#               for t in running_threads]))
		self.setToolTip('<font color=white>'+tooltip)
		self._label.setToolTip('<font color=white>'+tooltip)

##	def set_thread_counter(self, thread_manager):
##		running_threads = thread_manager.running_threads
##		count = len(thread_manager.running_threads)
##		self._label.setText(str(count))