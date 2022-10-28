import qshot
import qshot.icons2 as qicons
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.qt.qtwidgets2 as qtw
import qshot.qt.style.config.color as qtcolors
import qshot.gui.toolbar3 as tb3
import qshot.gui.pages.playback as playback
import qshot.config.tasks as config_tasks
import qshot.gui.widgets.statusCombo as statusCombo
import qshot.config.dbconfig as dbconfig
from qshot import loggers

PLAYBUTTONS = True
_BUTTON_CSS = """
    QPushButton {border: 1px solid rgb(54,54,54);
                 border-radius: 6px;
                 background-color: rgb(77,77,77);}
     QPushButton:hover {background-color: rgb(99,99,99);}
     QPushButton:pressed {background-color: rgb(99,99,99));}"""

class ToolBar(tb3.ToolBar,
              playback.PlaybackButtons):

	play          = QtCore.pyqtSignal()
	play_selected = QtCore.pyqtSignal()
	signal_toolbar_step_selected = QtCore.pyqtSignal(list)

	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
		self._log.debug('')
		qth.createSpacer(self.mainLayout, 10, 1, False)

		if self.project['code']=='all_versions':
			for label, dateRange, color in (
				(' This Month ', 'this_month', 'grey'),
				(' This Week ', 'this_week', 'grey'),
				(' Today ', 'today', 'grey'),):
				qtw.PushButton(self, label,
							   parentLayout = self.mainLayout,
							   styleSheet = qtcolors.BUTTON_CSS[color],
							   clicked=lambda dateRange: \
							   self.runCommandSignal.emit('allVersionsToolbar',
														  {'what': dateRange}))
				qth.createSpacer(self.mainLayout, 10, 1, False)
			qth.createSpacer(self.mainLayout, 10, 1, False)

		self.addPlayButton(None, self.mainLayout, label='')
		self.addPlaySelectedButton(None, self.mainLayout, label='')
		self.addQuickPlayButton(None, self.mainLayout, label='')
		self.addPlaybackOptionsButton()

		if self.config_page['is_subtab']:
			self.addWidget(QtGui.QLabel('   Step: '))
			self.stepCombo = self.addStepCombo()

			self.addWidget(QtGui.QLabel(' '))
			self.skipPurged = QtGui.QCheckBox('Hide Purged')
			self.skipPurged.setChecked(True)
			self.skipPurged.clicked.connect(lambda *x: self._onStepsSelected())
			self.addWidget(self.skipPurged)
		else:
			self.stepCombo = None

		if dbconfig.show_qube_page.getbool(self.config_page.project['id']):
			qth.createSpacer(self.mainLayout, 10, 1, False)
			self.renderDialogButton = \
				qtw.PushButton(self, 'Renders',
							   icon=qicons.apps.qube,
							   clicked = lambda *x: self.signal_command.emit('showRenderDialog', {}),
							   parentLayout=self)
		qth.createSpacer(self.mainLayout, 10, 1, True)

	def addStepCombo(self):
		steps = config_tasks.get_steps('Shot',
		                                self.config_page['projectname'],
		                                playable=True)
		combo = statusCombo.IconCheckBoxCombo(self, steps,
		                                      objectName2018=self.objectName()+'/StatusCombo')
		combo.finishedEditing.connect(lambda *x: self._onStepsSelected())
		combo.setFixedWidth(70)
		combo.view().setMinimumWidth(140)
		self.addWidget(combo)

		previously_selected_steps = self.get_saved_settings()
		if previously_selected_steps:
			combo._setCheckboxComboValues(previously_selected_steps, blockSignals=True)
		return combo

	def _onStepsSelected(self, *x):
		values = self.stepCombo.getCheckedData()
		if not values and self.stepCombo.text():
			# hack @982392 - checkBoxes are broken
			values = [self.stepCombo.text()]
		self.signal_toolbar_step_selected.emit(values)

	def save_settings(self):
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
