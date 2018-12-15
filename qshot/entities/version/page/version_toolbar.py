import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets as qtw
import qshot.gui.toolbar3 as tb3
import qshot.gui.pages.playback as playback
import qshot.gui.widgets as entity_widgets
import qshot.config as qshconfig
import qshot.config.tasks as config_tasks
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

	#_steps = config_tasks.Steps()

	__debug = register_logger(_LOGNAME+'.ToolBar').debug


# gonna put a button in Version toolbar, but screw it for now
##	def addToolMenuButton(self):
##		self.toolbutton = qtw.FlatHoverButt2(self,
##		                                    text = 'Versions ',
##		                                    #icon=qicons.icons.tango_preferences_system.getQIcon())
##		                                    icon=qicons.shotgun.Version.getQIcon())
##		self.toolbutton.setFixedWidth(85)
##		self.toolbutton.setStyleSheet('font-weight:bold;text-align:left;')
##		self.mainLayout.insertWidget(0, self.toolbutton)
##
##
##		class Menu(QtGui.QMenu):
##			def __init__(self, parent):
##				super(Menu, self).__init__(parent)
##				window = self.parent().parent().topLevelWidget()
##
##				qth.makeAction(self, 'Qtake...',
##			               lambda *x: parent.signal_command.emit('show_qtake__selected_shot',
##			                                                     {'caller': 'shot toolbar'}),
##			               qicons.film.camera_negative)
##
##		self.toolbutton.setMenu(Menu(self))
##		super(ToolBar, self).add_items_first()



	def add_items(self):
		self.__debug('')
		#self.addToolMenuButton()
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
		steps = config_tasks.get_steps3('Shot',
		                                self.config_page['projectname'],
		                                playable=True)
		combo = statusCombo.IconCheckBoxCombo(self, steps,
		                                      objectName2018=self.objectName()+'/StatusCombo')
		combo.finishedEditing.connect(lambda *x: self._onStepsSelected())
		combo.setFixedWidth(70)
		combo.view().setMinimumWidth(140)
##		combo.view().setMinimumHeight(len(statuses)*16)
##		combo.setEnabled(len(statuses)>0)
		self.addWidget(combo)

		previously_selected_steps = self.get_saved_settings()
		if previously_selected_steps:
			combo.setValues3(previously_selected_steps, blockSignals=True)
		return combo


	def _onStepsSelected(self, *x):
		values = self.stepCombo.getCheckedData()
		if not values and self.stepCombo.text():
			# hack @982392 - checkBoxes are broken
			values = [self.stepCombo.text()]
		self.signal_toolbar_step_selected.emit(values)

	def save_settings(self):
		##if getattr(self, 'stepCombo', None) is not None:
		##	qshot.RAISE_HELL('save stepcombo')
		##return
		if getattr(self, 'stepCombo', None) is not None:
			values = self.stepCombo.getCheckedData()
			values = [x['code'] for x in values]

			qsettings = QtCore.QSettings(*qshot.__id__)
			qsettings.setValue('widgets///'+self._WIDGET_NAME+'/steps', values)

	def get_saved_settings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///'+self._WIDGET_NAME+'/steps', [])

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	tb = ToolBar(None, None)
	tb.show()
	qapp.exec_()
