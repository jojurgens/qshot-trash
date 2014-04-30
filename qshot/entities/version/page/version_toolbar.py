#from qshot.qt.widgets import busySpinner
#from qshot.lib.qpath import Path
#from qshot.gui.toolbar import *
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.icons as qicons
import qshot.gui.toolbar3 as tb3
import qshot.gui.widgets as entity_widgets
import qshot.config as qshconfig
import qshot.config_tasks as config_tasks

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

PLAYBUTTONS = True

class _ToolbarButtons(object):
	__debug = register_logger(_LOGNAME+'._ToolbarButtons').debug
	__signal = register_logger(_LOGNAME+'._ToolbarButtons.signals').warn

	def add_play_button(self, owner, layout, label='Play', w=25, h=20): # w 60
		return tb3.make_iconbutton(owner, layout, label,
		                            qicons.film.play_darktheme,
		                            self._emit_play,
		                            #iconWidth=18, iconHeight=18,
		                            tooltip = 'Play Sequence in Rv (Control+Spacebar)'
		                            )


	def add_play_selected_button(self, owner, layout, label='Play Selected', w=25, h=20):
		return tb3.make_iconbutton(owner, layout, label,
		                            qicons.film.play_smallArrow_darktheme,
		                            self._emit_play_selected,
		                            tooltip = 'Play Selected Shots in Rv (Spacebar)')


	def _emit_play(self, *x):
		self.__signal('emit play')
		self.play.emit()


	def _emit_play_selected(self, *x):
		self.__signal('emit play_selected')
		self.play_selected.emit()


	def add_export_button(self, owner, layout):
		return tb3.make_iconbutton(owner, layout, '',
		                       qicons.film.film_grey,
		                       self.export,
		                       tooltip = 'Export shots to Quicktime with Rvio')




class ToolBar(tb3.ToolBar, _ToolbarButtons):

	play          = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export        = QtCore.pyqtSignal()
	toolbar_step_selected = QtCore.pyqtSignal()
	#set_playback_option = QtCore.pyqtSignal(str, str)

	_steps = config_tasks.Steps()

	__debug = register_logger(_LOGNAME+'.ToolBar').debug
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn

##	def __init__(self, *args, **kwargs):
##		super(ToolBar, self).__init__(*args, **kwargs)
##		self._show_step_buttons = show_step_buttons

	def add_items(self):
		self.__debug('')
		tb3.add_spacer(self.mainLayout, 10, 1, False)
		self.add_play_button(None, self.mainLayout, label='')
		self.add_play_selected_button(None, self.mainLayout, label='')
		self.add_playback_menu()
		#self.add_play_selected_button(None, self.mainLayout, label='')
		#self.add_play_options_button(None, self.mainLayout, label='')

##		if kwargs.get('show_step_buttons'):
##			#tb3.add_spacer(self.mainLayout, 20, 1, False)
##			self.addWidget(QtGui.QLabel(' '))
##			butt = QtGui.QPushButton('Playback...')
##			#butt.setIcon(qicons.film.playback_config.getQIcon())
##			self.addWidget(butt)
##			self.addWidget(QtGui.QLabel('  '))
##			self.addWidget(QtGui.QLabel('   Steps: '))
##			self.step_buttons = self.add_step_buttons()
##			self.addWidget(QtGui.QLabel(' '))
##			self.addWidget(QtGui.QPushButton('Filter...'))

		tb3.add_spacer(self.mainLayout, 10, 1, True)


	def add_step_buttons(self):
		self.__debug('')
		steps = ('anim','light','render','vfx','comp','other')
		step_buttons = {}
		#layout = QtGui.QHBoxLayout(self)
		for step in steps:
			butt = QtGui.QPushButton(step.capitalize())
			step_buttons[step] = butt
			if step in self._steps:
				icon = self._steps[step].icon
				butt = QtGui.QPushButton(step.capitalize())
				butt.setIcon(icon.getQIcon())
			butt.setCheckable(True)
			butt.setChecked(True)
			butt.setFlat(True)
			butt.setMinimumWidth(55)
			butt.setMaximumWidth(55)
			butt.setMaximumHeight(23)
			self.addWidget(butt)
			self.addWidget(QtGui.QLabel(''))
		self.addWidget(QtGui.QLabel('  '))
		return step_buttons
		#self.mainLayout.addLayout(layout)
		#return layout
##		self.stepCombo = entity_widgets.StepCombo(owner, layout, steps=steps)
##		#if not CONFIG.DOUBLE_TOOLBAR:
##		#	self.stepCombo.setMaximumWidth(40)
##		self.__signal('connect StepCombo.currentIndexChanged > ToolBar._emit_step_selected')
##		self.stepCombo.currentIndexChanged.connect(self._emit_step_selected)


	def _emit_step_selected(self, *x):
		self.__signal('emit toolbar_step_selected')
		self.toolbar_step_selected.emit(self.stepCombo.getValue())


	def set_step(self, step, blockSignals):
		self.__debug(step)
		try:
			self.stepCombo.setValue(step, blockSignals)
		except:
			self.__debug('stepCombo error')


if __name__=='__main__':
	app = QtGui.QApplication([])
	tb = ToolBar(None, None)
	tb.show()
	app.exec_()