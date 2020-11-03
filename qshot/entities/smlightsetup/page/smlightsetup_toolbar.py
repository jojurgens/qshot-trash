import sys
from qshot import api
import qshot.api.sm_setup as sm_setup
from qshot.qt import QtGui, QtCore
import qshot.gui.toolbar3 as tb3
import qshot.icons2 as qicons
import qshot.loggers2
import qshot.entities.smlightsetup.page.smlightsetup_actions as smlightsetup_actions

class ToolBar(tb3.ToolBar):
	page_type = 'SmLightSetup'

	__debug = qshot.loggers2.getLogger(__name__+'.ToolBar').debug

	def _addToolBarItems(self):
		butt = QtGui.QPushButton('Create Light Setup')
		butt.setIcon(qicons.tasks.light_12.getQIcon())
		butt.clicked.connect(self.showCreateDialog)
		butt.setToolTip(qshot.ROOT + '/api/movie.py ' + self.config_page['projectname'])
		self.addWidget(butt)

	def showCreateDialog(self):
		dlg = smlightsetup_actions.CreateLightSetupDialog(self)
		dlg.setupCreated.connect(
			lambda setup: self.reloadFromToolbarSignal.emit({'include_ids': [setup['id']],
															 'select_rows':  [setup['id']]}))
		dlg.exec_()