import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.toolbar3 as tb3
import qshot.gui.pages.playback as playback
import qshot.gui.widgets as entity_widgets
import qshot.config as qshconfig
import qshot.config_tasks as config_tasks
import qshot.gui.widgets.statusCombo as statusCombo

from qshot.loggers import register_logger, get_logname
_LOGNAME = get_logname(__file__)

PLAYBUTTONS = True

class ToolBar(tb3.ToolBar,
              playback.PlaybackButtons):

	play          = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	export        = QtCore.pyqtSignal()
	signal_toolbar_step_selected = QtCore.pyqtSignal(list)
	#set_playback_option = QtCore.pyqtSignal(str, str)

	#_steps = config_tasks.Steps()

	__debug = register_logger(_LOGNAME+'.ToolBar').debug
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn

	def add_items(self):
		self.__debug('')
		qth.createSpacer(self.mainLayout, 10, 1, False)
		self.add_play_button(None, self.mainLayout, label='')
		self.add_play_selected_button(None, self.mainLayout, label='')
		self.addPlaybackOptionsButton()

		if self.config_page['is_subtab']:
			self.addWidget(QtGui.QLabel('   Step: '))
			self.stepCombo = self.addStepCombo()
		else:
			self.stepCombo = None

		qth.createSpacer(self.mainLayout, 10, 1, True)


	def addStepCombo(self):
		self.__debug('')
		steps = config_tasks.get_steps3('Shot', self.config_page['projectname'], playable=True)
		combo = statusCombo.IconCheckBoxCombo(self, steps)
		combo.finishedEditing.connect(lambda *x: self._onStepsSelected())
		combo.setFixedWidth(70)
		combo.view().setMinimumWidth(140)
##		combo.view().setMinimumHeight(len(statuses)*16)
##		combo.setEnabled(len(statuses)>0)
		self.addWidget(combo)

		previously_selected_steps = self.get_saved_settings()
		if previously_selected_steps:
			combo.setValues3(previously_selected_steps)
		return combo


	def _onStepsSelected(self, *x):
		values = self.stepCombo.getCheckedData()
		self.signal_toolbar_step_selected.emit(values)

	def save_settings(self):
		if self.stepCombo:
			values = self.stepCombo.getCheckedData()
			values = [x['code'] for x in values]

			qsettings = QtCore.QSettings(*qshot.__id__)
			qsettings.setValue('widgets///'+self._WIDGET_NAME+'/steps', values)

	def get_saved_settings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///'+self._WIDGET_NAME+'/steps', [])

##	def _emit_step_selected(self, *x):
##		self.__signal('emit signal_toolbar_step_selected')
##		self.signal_toolbar_step_selected.emit(self.stepCombo.getValue())
##
##
##	def set_step(self, step, blockSignals):
##		self.__debug(step)
##		try:
##			self.stepCombo.setValue(step, blockSignals)
##		except:
##			self.__debug('stepCombo error')


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	tb = ToolBar(None, None)
	tb.show()
	qapp.exec_()