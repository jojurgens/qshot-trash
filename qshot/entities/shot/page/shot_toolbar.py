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
import qshot._config as CONFIG
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

TASKFILTERS = False



class ToolBar(tb3.ToolBar, playback.PlaybackButtons):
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
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn

	def add_items_first(self):
		# 2.3 / 2.4 incompatibility - was using EntityButtonMenu here; restored to 2.3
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
		STOP_MOTION = self.config_page['project'].get('technique') == 'Stop Motion'
		if not STOP_MOTION \
		   or self.config_page['page_type'] != 'Shot':
			# this is used by seq page etc as well, fix later
			# actually, the below code is sm only
			super(ToolBar, self).add_items_first()
			return
		if self.config_page['name'] == 'MovieDrop':
			return

		self.toolbutton = butt = qwidgets.FlatHoverButt(self,
		                        text = 'Shots ',
		                        #icon=qicons.icons.tango_preferences_system.getQIcon())
		                        icon=qicons.shotgun.Shot.getQIcon())
		#self.toolbutton = QtGui.QPushButton('Shots ')
		#self.toolbutton.setIcon(qicons.shotgun.Shot.getQIcon())
		self.toolbutton.setMaximumWidth(70)
		self.toolbutton.setStyleSheet('font-weight:bold;text-align:left;')
		self.mainLayout.addWidget(self.toolbutton)

		class Menu(QtGui.QMenu):
			def __init__(self, parent):
				super(Menu, self).__init__(parent)
				if STOP_MOTION:
					qth.makeAction(self, 'Qtake...',
				               lambda *x: parent.signal_command.emit('show_qtake__selected_shot',
				                                                     {'called_from': 'shot toolbar'}),
				               qicons.film.camera_negative)
					self.addSeparator()
	##				qth.makeAction(self, 'Open Shot Folder',
	##				               lambda *x: parent.signal_open_dir.emit(),
	##				               qicons.actions.nounproject_folder_open.getQIcon())
				qth.makeAction(self, 'Create Shots',
				               lambda *x: parent.signal_create.emit(),
				               qicons.actions.new.getQIcon())

##				#if os.getenv('USERNAME') in ('jo','joju', 'carl','hugo','martin.a','angel'): # user permissions
##				qth.makeAction(self, 'Move Shots',
##			                   lambda *x: parent.signal_command.emit('move_shots', {}),
##			                   qicons.view.stack_123.getQIcon())
##				qth.makeAction(self, 'Rename Shots',
##			                   lambda *x: parent.signal_command.emit('rename_shots', {}),
##			                   qicons.view.stack_123.getQIcon())

				if STOP_MOTION:
					self.addSeparator()
##					qth.makeAction(self, 'Schedule Editor...',
##						           self.show_schedule,
##						           qicons.view.calendar.getQIcon())
					qth.makeAction(self, 'Schedule Board',
						           self.show_schedule2,
						           qicons.view.calendar.getQIcon())
					qth.makeAction(self, 'Weekly Output...',
						           self.show_weekly_output,
						           qicons.view.bar_chart_grey.getQIcon())
##				qth.makeAction(self, 'Qshot Conform...',
##			                   self.show_cutpage,
##			                   qicons.launcher.conform.QIcon)

			def show_schedule(self):
				import qshot.programs.dragon._launch_schedule as _launch_schedule
				schedule = _launch_schedule.__file__.replace('.pyc','.pyw')
				os.startfile(schedule)

			def show_schedule2(self):
				import qshot.apps.sm_schedule.schedule_board as board
				window = self.parent().parent().topLevelWidget()
				window.setCursor(Qt.BusyCursor) # no workie
				QtGui.QApplication.processEvents()
				QtCore.QTimer.singleShot(5000, lambda: window.setCursor(Qt.ArrowCursor))

				schdboard = board.main()
				schdboard.shown.connect(lambda: window.setCursor(Qt.ArrowCursor))
				schdboard.signal_loadShot.connect(
				    lambda data: window._command_delegator(
				        'loadScheduleBoardClickBitch', data))

				child_guis = window.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT
				child_guis['sm_schedule_board'].append(schdboard)


			def show_weekly_output(self):
				os.startfile(qshot.rootdir+'/apps/task_status_solan.pyw')

			def show_cutpage(self):
				os.startfile(r"C:\qvisten_pipeline\qshot_beta\qshot\entities\cut\page\cut_window.pyw")

		self.toolbutton.setMenu(Menu(self))
##		self._add_create_button()
##		self._add_edit_button()
##		self._add_open_dir_button()
	def add_items(self):
		self.__debug('')
		#super(ToolBar, self).add_items()
		projectname = self.config_page['project']['code']

		if CONFIG.debug['show_layout_labels']:
			self.mainLayout.addWidget(QtGui.QLabel(self.page_type+'_toolbar.Entity2Toolbar'))

		qth.createSpacer(self.mainLayout, 10, 1, False)
		self.add_play_button(None, self.mainLayout, label='')
		self.add_play_selected_button(None, self.mainLayout, label='')

##		if projectname in ('solan2','solan2_animatic3') and self.page_type=='Shot':
##			self.add_play_both_button(None, self.mainLayout, label='')

		#self.add_play_options_button(None, self.mainLayout, label='')

		qth.createSpacer(self.mainLayout, 1, 1, False)
		self.add_step_combo(None, self.mainLayout)
		qth.createSpacer(self.mainLayout, 10, 1, False)

		self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.add_playback_menu()
		self.addWidget(QtGui.QLabel('    '))

##		if projectname=='knutsen':
##			self.status_gui_button = actions._show_task_status_action(
##			    self.topLevelWidget(), 'button', 'Shot', projectname)
##			self.addWidget(self.status_gui_button)

		super(ToolBar, self).add_items()

		#qth.createSpacer(self.mainLayout, 10, 1, True)

	def set_rv_option(self, key, value):
		print 'set_rv_option', key, value
		self.config_global['playback'][key] = value


	def add_step_combo(self, owner, layout):
		self.__debug('')
		import qshot.config_tasks
		steps = qshot.config_tasks.get_steps3(self.page_type, self.project['code'],
		                                     playable=True)

		if self.project['code']=='rulletrappen' and 'light' in steps:
			steps.pop(steps.index('layout'))
			steps.pop(steps.index('block'))
			steps.pop(steps.index('light'))

		self.stepCombo = playback.StepCombo(owner, layout, steps=steps,
		                                    page_type=self.page_type)
		self.__signal('connect StepCombo.currentIndexChanged > ToolBar._emit_step_selected')
		self.stepCombo.currentIndexChanged.connect(self._emit_step_selected)


	def _emit_step_selected(self, *x):
		self.__signal('emit toolbar_step_selected')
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



class EntityButtonMenu(QtGui.QMenu):
	def __init__(self, parent):
		super(EntityButtonMenu, self).__init__(parent)
		STOP_MOTION = parent.config_page['project']['technique'] == 'Stop Motion'
		if STOP_MOTION:
			qth.makeAction(self, 'Qtake...',
		               lambda *x: parent.signal_command.emit('show_qtake__selected_shot',
		                                                     {'caller': 'shot toolbar'}),
		               qicons.film.camera_negative)
			self.addSeparator()
			#qth.makeAction(self, 'Open Shot Folder',
			#               lambda *x: parent.signal_open_dir.emit(),
			#               qicons.actions.nounproject_folder_open.getQIcon())
		qth.makeAction(self, 'Create Shots',
	                   lambda *x: parent.signal_create.emit(),
	                   qicons.actions.new.getQIcon())
		#if os.getenv('USERNAME') in ('jo','joju'):
		#	qth.makeAction(self, 'Rename Shots',
		#			       lambda *x: parent.signal_command.emit('rename_shots', {}),
		#			       qicons.view.stack_123.getQIcon())
		if STOP_MOTION:
			self.addSeparator()
			#qth.makeAction(self, 'Schedule Editor...',
			#	           self.show_schedule,
			#	           qicons.view.calendar.getQIcon())
			qth.makeAction(self, 'Schedule Board',
		                   self.show_schedule2,
		                   qicons.view.calendar.getQIcon())
			qth.makeAction(self, 'Weekly Output...',
		                   self.show_weekly_output,
		                   qicons.view.bar_chart_grey.getQIcon())
		qth.makeAction(self, 'Qshot Conform...',
	                   self.show_cutpage,
	                   qicons.launcher.conform.QIcon)

	def show_schedule(self):
		import qshot.programs.dragon._launch_schedule as _launch_schedule
		schedule = _launch_schedule.__file__.replace('.pyc','.pyw')
		os.startfile(schedule)

	def show_schedule2(self):
		import qshot.apps.sm_schedule.schedule_board as board
		window = self.parent().parent().topLevelWidget()
		window.setCursor(Qt.BusyCursor) # no workie
		QtGui.QApplication.processEvents()
		QtCore.QTimer.singleShot(5000, lambda: window.setCursor(Qt.ArrowCursor))

		schdboard = board.main()
		schdboard.shown.connect(lambda: window.setCursor(Qt.ArrowCursor))
		schdboard.signal_loadShot.connect(
	        lambda data: window._command_delegator(
	            'loadScheduleBoardClickBitch', data))

		child_guis = window.CHILD_WINDOWS_this_is_it_FUCK_YEAH_dictDAMNIT
		child_guis['sm_schedule_board'].append(schdboard)


	def show_weekly_output(self):
		os.startfile(qshot.rootdir+'/apps/task_status_solan.pyw')

	def show_cutpage(self):
		os.startfile(r"C:\qvisten_pipeline\qshot_beta\qshot\entities\cut\page\cut_window.pyw")
