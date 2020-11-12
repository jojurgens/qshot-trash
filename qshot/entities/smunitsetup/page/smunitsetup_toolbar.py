import sys
from qshot import api
import qshot.api.sm_setup as sm_setup
from qshot.qt import QtGui, QtCore
import qshot.gui.toolbar3 as tb3
import qshot.icons2 as qicons
import qshot.loggers2
import qshot.entities.smunitsetup.page.smunitsetup_actions as smunitsetup_actions

class ToolBar(tb3.ToolBar):
	page_type = 'SmUnitSetup'

	__debug = qshot.loggers2.getLogger(__name__+'.ToolBar').debug

	def _addToolBarItems(self):
		butt = QtGui.QPushButton('Create Unit Setup')
		butt.setIcon(qicons.tasks.light_12.getQIcon())
		butt.clicked.connect(self.showCreateDialog)
		self.addWidget(butt)

	def showCreateDialog(self):
		dlg = smunitsetup_actions.CreateUnitSetupDialog(self)
		dlg.setupCreated.connect(
			lambda setup: self.reloadFromToolbarSignal.emit({'include_ids': [setup['id']],
															 'select_rows':  [setup['id']]}))
		dlg.exec_()