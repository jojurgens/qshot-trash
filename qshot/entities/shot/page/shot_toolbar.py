import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
from qshot.qt.widgets import busySpinner
from qshot.lib.qpath import Path
#from qshot.gui.toolbar import *
import qshot.gui.toolbar3 as tb3
import qshot.gui.widgets as qwidgets
from qshot.gui.widgets import RotatedLabel
import qshot.gui.actions as actions
import qshot.config as CONFIG
from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)


TASKFILTERS = False

class _ToolbarButtons(object):
	__debug = register_logger(_LOGNAME+'._ToolbarButtons').debug
	__signal = register_logger(_LOGNAME+'._ToolbarButtons.signals').warn

	def add_play_button(self, owner, layout, label='Play', w=25, h=20): # w 60
		self.play_button = tb3.make_iconbutton(
		                                owner, layout, label,
		                                qicons2.film.play_darktheme,
		                                self._emit_play,
		                                #iconWidth=18, iconHeight=18,
		                                tooltip = 'Play Sequence in Rv (Control+Spacebar)')
		return self.play_button


	def add_play_selected_button(self, owner, layout, label='Play Selected', w=25, h=20):
		self.play_selected_button = tb3.make_iconbutton(
		                                owner, layout, label,
		                                qicons2.film.play_smallArrow_darktheme,
		                                self._emit_play_selected,
		                                tooltip = 'Play Selected Shots in Rv (Spacebar)')
		return self.play_selected_button


	def add_play_both_button(self, owner, layout, label='Play Selected', w=25, h=20):
		self.play_selected_button = tb3.make_iconbutton(
		                                owner, layout, label,
		                                qicons2.film.play_versions_darktheme_16,
		                                self._emit_play_both_solan_hack,
		                                tooltip = 'Play Selected Shots in Rv (Spacebar)')
		return self.play_selected_button

	def _emit_play(self, *x):
		self.__signal('emit play')
		self.play.emit()

	def _emit_play_selected(self, *x):
		self.__signal('emit play_selected')
		self.play_selected.emit()

	def _emit_play_both_solan_hack(self, *x):
		self.__signal('emit play_both_solan_hack')
		self.play_both_solan_hack.emit()



class ToolBar(tb3.ToolBar, _ToolbarButtons):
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

	def add_items(self):
		self.__debug('')
		super(ToolBar, self).add_items()
		projectname = self.config_page['project']['code']

		if CONFIG.debug['show_layout_labels']:
			self.mainLayout.addWidget(QtGui.QLabel(self.page_type+'_toolbar.Entity2Toolbar'))

		#tb3.add_spacer(self.mainLayout, 10, 1, False)

		if CONFIG.SHOT_TOOLBAR_SEQCOMBO:
			seq = self.add_sequence_combo()
			self.mainLayout.addWidget(seq)

		tb3.add_spacer(self.mainLayout, 10, 1, False)
		self.add_play_button(None, self.mainLayout, label='')
		self.add_play_selected_button(None, self.mainLayout, label='')

		if projectname in ('solan2','solan2_animatic3'):
			self.add_play_both_button(None, self.mainLayout, label='')

		#self.add_play_options_button(None, self.mainLayout, label='')

		tb3.add_spacer(self.mainLayout, 1, 1, False)
		self.add_step_combo(None, self.mainLayout)
		tb3.add_spacer(self.mainLayout, 10, 1, False)

		self.mainLayout.addWidget(QtGui.QLabel('  '))

		self.add_playback_menu()
		self.addWidget(QtGui.QLabel('    '))

		if projectname=='knutsen':
			self.status_gui_button = actions._show_task_status_action(
			    self, 'button', 'Shot', projectname)
			self.addWidget(self.status_gui_button)

		super(ToolBar, self).add_items()

		tb3.add_spacer(self.mainLayout, 10, 1, True)

	def _RULLETRAPPEN_export_qucktime(self):
		tb3.add_spacer(self.mainLayout, 20, 1, False)
		def export_sequences(*x):
			import qshot.projects.rulletrappen.rvio_seq_export as ex
			gui = ex.ExportGui(self)
			gui.show()

		def export_shots(*x):
			import os
			os.startfile(qshot.rootdir + '/projects/rulletrappen/export_quicktime.pyw')

		def merge_sequences(*x):
			import qshot.projects.rulletrappen.merge_sequences as merge
			merge.merge_sequences()

		butt = QtGui.QPushButton('Export')
		menu = QtGui.QMenu(self)
		qth.makeAction(menu, 'Export Shots...', export_shots)
		qth.makeAction(menu, 'Export Sequences...', export_sequences)
		qth.makeAction(menu, 'Merge Sequences', merge_sequences)
		butt.setMenu(menu)
		self.mainLayout.addWidget(butt)

	def set_rv_option(self, key, value):
		print 'set_rv_option', key, value
		self.config_global['playback'][key] = value


	def add_step_combo(self, owner, layout):
		self.__debug('')
		import qshot.config_tasks
		steps = qshot.config_tasks.get_steps3(self.page_type, self.project['code'],
		                                     playable=True)

##		# hack schmack, insert sim as playable step
##		if self.project['code']=='knutsen':
##			steps.insert(3, qshot.config_tasks.STEPS['sim'])

		if self.project['code']=='rulletrappen' and 'light' in steps:
			steps.pop(steps.index('layout'))
			steps.pop(steps.index('block'))
			steps.pop(steps.index('light'))

		self.stepCombo = qwidgets.StepCombo(owner, layout, steps=steps,
		                                    page_type=self.page_type)
		#if not CONFIG.DOUBLE_TOOLBAR:
		#	self.stepCombo.setMaximumWidth(40)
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


	if CONFIG.SHOT_TOOLBAR_SEQCOMBO:
		def add_sequence_combo(self):
			self.__debug('')
			self.seqCombo = qwidgets.SequenceComboLayout(self)
			self.seqCombo.build()
			self.seqCombo.combo.currentIndexChanged.connect(self.on_sequence_selected)
			self.seqCombo.combo.completed.connect(self.on_sequence_selected)
			self.seqCombo.setVisible(CONFIG.DEMO)
			#self.seqCombo.setEnabled(CONFIG.DEMO)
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



class ToolButtonBar(QtGui.QFrame, _ToolbarButtons):
	__logname = 'qgui.pages.shot.toolbar.ToolButtonBar'
	__debug  = register_logger(__logname).debug
	__signal = register_logger(__logname+'.signals').warn

	play          = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export        = QtCore.pyqtSignal()
	show_panel    = QtCore.pyqtSignal(str)
	set_playback_option = QtCore.pyqtSignal(str, str)

	def __init__(self, parent=None, DADDY=None, project=None, width=45, *args, **kwargs):
		super(ToolButtonBar, self).__init__(parent)

		self.DADDY = DADDY
		#self.project = project

		self.setFixedWidth(40)
		try:
			if QtGui.QApplication.instance().DARK_SCHEME:
				self.setStyleSheet("background-color: rgb(60,60,60);")
		except:
			# maybe inside maya or something
			self.setStyleSheet("background-color: rgb(60,60,60);")

		self.setFrameShape(QtGui.QFrame.NoFrame)
		self.setFrameShadow(QtGui.QFrame.Raised)

		self.layout = QtGui.QVBoxLayout(self)
		self.layout.setMargin(0)
		self.layout.setSpacing(15)

		if CONFIG.debug['show_layout_labels']:
			self.layout.addWidget(RotatedLabel('shot_toolbar.ToolButtonBar', 90))

		# empty top area - height is toolbar.height - layout.spacing
		tb3.add_spacer(self.layout, 1, 40, False)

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

	def add_items(self):

		self.play_button = \
		    self.add_play_button(None, self.layout)
		self.play_selected_button = \
		    self.add_play_selected_button(None, self.layout)
##		self.playOptionsButton, self.playOptionsMenu = \
##		    self.add_play_options_button(None, self.layout)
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
		    tb3.make_iconbutton(None, self.layout, '',
		                         qicons2.view.thumb_and_text_grey,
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
		self.nukeMenuButton.setIcon(qicons2.apps.nuke_bw.getQIcon())
		self.layout.addWidget(self.nukeMenuButton)
		self.nukeMenuButton.clicked[bool].connect(nukeWiNdoWShiT)

		self.mayaMenuButton = QtGui.QPushButton('')
		self.mayaMenuButton.setFlat(True)
		self.mayaMenuButton.setIcon(qicons2.apps.qube_grey.getQIcon())
		self.layout.addWidget(self.mayaMenuButton)

		self.mayaMenuButton = QtGui.QPushButton('')
		self.mayaMenuButton.setFlat(True)
		self.mayaMenuButton.setIcon(qicons2.apps.rv_bw.getQIcon())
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
##			prinxt "goddamn retarded linux can't import pyw"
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