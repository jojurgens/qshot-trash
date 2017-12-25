import os
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
from qshot.lib.qpath import Path
import qshot.gui.toolbar3 as tb3
import qshot.gui.pages.playback as playback
from qshot.qt.widgets.misc import FlatHoverButt
from qshot.qt.widgets.misc import RotatedLabel
import qshot.gui.actions as actions
import qshot.entities.shot.page.shot_actions as shot_actions
import qshot.config as CONFIG
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

TASKFILTERS = False



class ToolBar(tb3.ToolBar,
              playback.PlaybackButtons):
	page_type = 'Shot'
	toolbar_sequence_selected = QtCore.pyqtSignal(str)
	toolbar_step_selected = QtCore.pyqtSignal(str)

	play          = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	play_both_solan_hack = QtCore.pyqtSignal()
	export        = QtCore.pyqtSignal()
	show_panel    = QtCore.pyqtSignal(str)
	set_playback_option = QtCore.pyqtSignal(str, str)


	if TASKFILTERS:
		toolbar_filters_changed = QtCore.pyqtSignal()

	__debug = register_logger(_LOGNAME+'.ToolBar').debug

	def add_items_first(self):
		self._addTitleLabel()
		"""
		if self.config_page['name'] == 'MovieDrop':
			return

		self.entityButton = FlatHoverButt(self,
		                        text = 'Shots ',
		                        icon=qicons.shotgun.Shot.getQIcon())

		self.entityButton.setMaximumWidth(70)
		self.entityButton.setStyleSheet('font-weight:bold;text-align:left;')
		self.mainLayout.addWidget(self.entityButton)

		self.entityButtonMenu = EntityButtonMenu(self)
		self.entityButton.setMenu(self.entityButtonMenu)

		qth.makeAction(self, 'Create Shots',
	                   lambda *x: self.signal_create.emit(),
	                   qicons.actions.new.getQIcon())
		"""
		stop_motion = (self.config_page['project']
		               and self.config_page['project'].get('technique') == 'Stop Motion')
		if not stop_motion \
		   or self.config_page['page_type'] != 'Shot':
			# this is used by seq page etc as well, fix later
			# actually, the below code is sm only
			super(ToolBar, self).add_items_first()
			return

		if self.config_page['name'] == 'MovieDrop':
			return

		self.toolbutton = butt = FlatHoverButt(self,
		                        text = 'Shot Commands',
		                        #icon=qicons.icons.tango_preferences_system.getQIcon())
		                        icon=qicons.shotgun.Shot.getQIcon())
		#self.toolbutton.setFixedWidth(85)
		self.toolbutton.setStyleSheet('font-weight:bold;text-align:left;')
		self.mainLayout.addWidget(self.toolbutton)
##			self.toolbutton.setStyleSheet(self._buttonMenuStyle)

		self.toolbutton.setMenu(EntityCommandsMenu(self, stop_motion))

		if stop_motion and self.config_page['page_type'] == 'Shot':
			self._add_open_dir_button()

##		self._add_create_button()
##		self._add_edit_button()
##		self._add_open_dir_button()



	def addExportMenu(self):
		import qshot.gui.menus as menus
		self.exportMenu	= \
		    menus.ExportMenuController(self, tb.appx, self.config_page['page_type'], 'toolbar')
		self.exportMenu.menu.signal_command.connect(
		    lambda *x: self.signal_command.emit(*x))
		#self.addMenu(self.exportMenu)
		self.addSeparator()
		for ac in self.exportMenu.actions:
			self.addAction(ac)


	def add_items(self):
		self.__debug('')
		#super(ToolBar, self).add_items()
		projectname = self.config_page['project']['code']

		if CONFIG.debug['show_layout_labels']:
			self.mainLayout.addWidget(QtGui.QLabel(self.page_type+'_toolbar.Entity2Toolbar'))

		qth.createSpacer(self.mainLayout, 10, 1, False)
		self.add_play_button(None, self.mainLayout, label='')
		self.add_play_selected_button(None, self.mainLayout, label='')

		qth.createSpacer(self.mainLayout, 1, 1, False)
		self.add_step_combo(None, self.mainLayout)
		qth.createSpacer(self.mainLayout, 10, 1, False)

		self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.addPlaybackOptionsButton()
		self.addWidget(QtGui.QLabel('    '))

		if projectname in ('elias', 'kutoppen') \
		   or (projectname=='hakkebakke' and self.page_type=='Sequence'):
			def callback():
				if hasattr(self, 'scheduleWindow'):
					self.scheduleWindow.window.show()
				else:
					self.scheduleWindow = actions.showScheduleWindow(self.mainWindow(),
						                                             entity_type='Shot',
						                                             projectname=projectname,
						                                             forceTab = True)
			self.status_gui_button = \
			    actions.makeCommandButton(self.mainLayout, 'Task Status', callback,
			                              qicons2.view.bar_chart_grey.QIcon, flat=False,
			                              objectName=self.objectName()+'/TaskStatusButton')
			self.appx.gui.set_widget_stylesheet('greyButton2', self.status_gui_button)
		super(ToolBar, self).add_items()


	def set_rv_option(self, key, value):
		print 'set_rv_option', key, value
		self.config_global['playback'][key] = value


	def add_step_combo(self, owner, layout):
		self.__debug('')
		import qshot.config_tasks as config_tasks
		steps = config_tasks.get_steps3(self.page_type, self.project['code'],
		                                     playable=True)

		if self.project['code']=='rulletrappen' and 'light' in steps:
			steps.pop(steps.index('layout'))
			steps.pop(steps.index('block'))
			steps.pop(steps.index('light'))

		self.stepCombo = playback.StepCombo(owner, layout, steps=steps,
		                                    page_type=self.page_type)
		self.stepCombo.currentIndexChanged.connect(self._emit_step_selected)


	def _emit_step_selected(self, *x):
		self.__debug('emit toolbar_step_selected')
		self.toolbar_step_selected.emit(self.stepCombo.getValue())


	def set_step(self, step, blockSignals):
		self.__debug(step)
		if CONFIG.IS_DEV:
			self.stepCombo.setValue(step, blockSignals)
		else:
			try:
				self.stepCombo.setValue(step, blockSignals)
			except:
				self.__debug('stepCombo error')


class EntityCommandsMenu(QtGui.QMenu):
	def __init__(self, parent, stop_motion):
		super(EntityCommandsMenu, self).__init__(parent)
		window = self.parent().parent().topLevelWidget()

		if stop_motion:
			qth.makeAction(self, 'Qtake...',
				       lambda *x: parent.signal_command.emit('show_qtake__selected_shot',
				                                             {'caller': 'shot toolbar'}),
				       qicons.film.camera_negative)
			self.addSeparator()
		##	qth.makeAction(self, 'Open Shot Folder',
		##	               lambda *x: parent.signal_open_dir.emit(),
		##	               qicons.actions.nounproject_folder_open.getQIcon())
		qth.makeAction(self, 'Create Shots',
                       lambda *x: parent.signal_create.emit(),
                       qicons.actions.new.getQIcon())

		###if qshot.USERNAME in ('jo','joju', 'carl','hugo','martin.a','angel'): # user permissions
		##qth.makeAction(self, 'Move Shots',
		##              lambda *x: parent.signal_command.emit('move_shots', {}),
		##              qicons.view.stack_123.getQIcon())
		##qth.makeAction(self, 'Rename Shots',
		##              lambda *x: parent.signal_command.emit('rename_shots', {}),
		##              qicons.view.stack_123.getQIcon())

		if stop_motion:
			self.addSeparator()
			mainWindow = parent.config_global.mainwindow_instance

			qth.makeAction(self, 'Show Schedule/Status',
	                       lambda: actions.showScheduleWindow(
	                                          window, entity_type='Weekly',
	                                          projectname='hakkebakke'),
	                       qicons.view.calendar.getQIcon())

			qth.makeAction(self, "Carlos' Window",
	                       lambda: actions.showCarlosWindow(window),
	                       qicons.icons.very_happy.getQIcon())

			qth.makeAction(self, "Extract Xsheet Dialogue",
		                   lambda: actions.extractXsheetDialogue(),
		                   qicons.filetypes.xml.getQIcon())

			##qth.makeAction(self, 'Schedule Board',
			##	           lambda: shot_actions.showScheduleBoard(window),
			##	           qicons.view.calendar.getQIcon())
			##actions._showTaskStatusAction(self, 'menu',
			##                                 'Shot', 'hakkebakke',
			##                                 text='Task Status',
			##                                 mainWindow=mainWindow)
			##actions._showTaskStatusAction(self, 'menu',
			##                                 'Weekly', 'hakkebakke',
			##                                 text='Weekly Output',
			##                                 mainWindow=mainWindow)

		self.addExportMenu()


	def addExportMenu(self):
		import qshot.gui.menus as menus
		tb = self.parent()
		self.exportMenu	= menus.ExportMenuController(self, tb.appx,
		                                tb.config_page['page_type'], 'toolbar')
		def dang(*x):
			tb.signal_command.emit(*x)
		self.exportMenu.signal_command.connect(
            lambda *x: dang(*x))
		self.addMenu(self.exportMenu.menu)
		#self.addSeparator()
		#for ac in self.exportMenu.actions:
		#	self.addAction(ac)

##class EntityButtonMenu(QtGui.QMenu):
##	def __init__(self, parent):
##		super(EntityButtonMenu, self).__init__(parent)
##		stop_motion = parent.config_page['project']['technique'] == 'Stop Motion'
##		if stop_motion:
##			qth.makeAction(self, 'Qtake...',
##		               lambda *x: parent.signal_command.emit('show_qtake__selected_shot',
##		                                                     {'caller': 'shot toolbar'}),
##		               qicons.film.camera_negative)
##			self.addSeparator()
##			#qth.makeAction(self, 'Open Shot Folder',
##			#               lambda *x: parent.signal_open_dir.emit(),
##			#               qicons.actions.nounproject_folder_open.getQIcon())
##		qth.makeAction(self, 'Create Shots',
##	                   lambda *x: parent.signal_create.emit(),
##	                   qicons.actions.new.getQIcon())
##		#if qshot.USERNAME in ('jo','joju'):
##		#	qth.makeAction(self, 'Rename Shots',
##		#			       lambda *x: parent.signal_command.emit('rename_shots', {}),
##		#			       qicons.view.stack_123.getQIcon())
##		if stop_motion:
##			self.addSeparator()
##			#qth.makeAction(self, 'Schedule Editor...',
##			#	           self.show_schedule,
##			#	           qicons.view.calendar.getQIcon())
##			qth.makeAction(self, 'Schedule Board',
##		                   self.show_schedule2,
##		                   qicons.view.calendar.getQIcon())
##			qth.makeAction(self, 'Weekly Output...',
##		                   self.show_weekly_output,
##		                   qicons.view.bar_chart_grey.getQIcon())
##		qth.makeAction(self, 'Qshot Conform...',
##	                   self.show_cutpage,
##	                   qicons.launcher.conform.QIcon)
##
##	def show_schedule(self):
##		import qshot.programs.dragon._launch_schedule as _launch_schedule
##		schedule = _launch_schedule.__file__.replace('.pyc','.pyw')
##		os.startfile(schedule)
##
##	def show_schedule2(self):
##		import qshot.apps.sm_schedule.schedule_board as board
##		window = self.parent().parent().topLevelWidget()
##		window.setCursor(Qt.BusyCursor) # no workie
##		QtGui.QApplication.processEvents()
##		QtCore.QTimer.singleShot(5000, lambda: window.setCursor(Qt.ArrowCursor))
##
##		schdboard = board.main()
##		schdboard.shown.connect(lambda: window.setCursor(Qt.ArrowCursor))
##		schdboard.signal_loadShot.connect(
##	        lambda data: window._command_delegator(
##	            'loadScheduleBoardClickBitch', data))
##
##		child_guis = window.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT
##		child_guis['sm_schedule_board'].append(schdboard)
##
##
##	def show_weekly_output(self):
##		os.startfile(qshot.ROOT+'/apps/task_status_solan.pyw')
##
##	def show_cutpage(self):
##		os.startfile(r"C:\qvisten_pipeline\qshot_beta\qshot\entities\cut\page\cut_window.pyw")
