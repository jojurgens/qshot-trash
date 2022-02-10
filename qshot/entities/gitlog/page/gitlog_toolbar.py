import qshot
import qshot.icons2 as qicons
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
##import qshot.qt.qtwidgets2 as qtw
import qshot.gui.toolbar3 as tb3
##import qshot.gui.pages.playback as playback
##import qshot.config.tasks as config_tasks
import qshot.gui.widgets.statusCombo as statusCombo
import qshot.entities.gitlog.page.gitlog_config as conf
from qshot import loggers

##PLAYBUTTONS = True

class ToolBar(tb3.ToolBar):

	toolbarFiltersChanged= QtCore.Signal()
	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
		self._log.debug('')
		qth.createSpacer(self.mainLayout, 10, 1, False)

		self.addWidget(QtGui.QLabel('   Repo: '))
		self.repoCombo = self.addRepoCombo()

		self.addWidget(QtGui.QLabel('   Author: '))
		self.authorCombo = self.addAuthorCombo()

	def addAuthorCombo(self):
		combo = statusCombo.IconCheckBoxCombo(self, conf.AUTHORS,
		                                      objectName2018=self.objectName()+'/AythorCombo')
		combo.finishedEditing.connect(lambda *x: self.toolbarFiltersChanged.emit())
		combo.setFixedWidth(150)
		combo.view().setMinimumWidth(140)
		self.addWidget(combo)
		self.authorCombo = combo

		previously_selected_steps = self.get_saved_settings()
		if previously_selected_steps:
			combo._setCheckboxComboValues(previously_selected_steps, blockSignals=True)
		return combo

	def addRepoCombo(self):
		combo = statusCombo.IconCheckBoxCombo(self, conf.REPOS,
		                                      objectName2018=self.objectName()+'/AythorCombo')
		combo.finishedEditing.connect(lambda *x: self.toolbarFiltersChanged.emit())
		combo.setFixedWidth(150)
		combo.view().setMinimumWidth(140)
		self.addWidget(combo)
		self.repoCombo = combo

		previously_selected_steps = self.get_saved_settings()
		if previously_selected_steps:
			combo._setCheckboxComboValues(previously_selected_steps, blockSignals=True)
		return combo


	def save_settings(self):
		settings = {}
		for thing in ('author', 'repo'):
			widget = getattr(self, thing+'Combo')
			values = [x['code'] for x in widget.getCheckedData()]
			settings[thing] = values
		qsettings = QtCore.QSettings(*qshot.__id__)
		qsettings.setValue('widgets///'+self.objectName(), settings)

	def get_saved_settings(self):
		qsettings = QtCore.QSettings(*qshot.__id__)
		return qsettings.value('widgets///'+self.objectName(), {})

if __name__=='__main__':
	qapp = QtGui.QApplication([])
	tb = ToolBar(None, None)
	tb.show()
	qapp.exec_()
