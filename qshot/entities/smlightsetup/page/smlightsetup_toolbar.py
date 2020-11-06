import sys
from qshot import api
import qshot.api.sm_setup as sm_setup
from qshot.qt import QtGui, QtCore
import qshot.gui.toolbar3 as tb3
import qshot.icons2 as qicons
import qshot.loggers2
import qshot.qt.qtwidgets2 as qtw
import qshot.entities.smlightsetup.page.smlightsetup_actions as smlightsetup_actions

class ToolBar(tb3.ToolBar):
	page_type = 'SmLightSetup'

	__debug = qshot.loggers2.getLogger(__name__+'.ToolBar').debug

	def _addToolBarItems(self):
		qtw.PushButton(self, 'Create Light Setup',
					   parentLayout = self,
					   flatHover = True,
					   icon = qicons.tasks.light_12.getQIcon(),
					   clicked = self.showCreateDialog,
					   toolTip = 'Create a Qshot LightSetup entry and a HRDI output folder')

		butt = qtw.PushButton(self, 'Open HDRI Folder',
							  parentLayout = self,
							  flatHover = True,
							  clicked = self.signal_open_dir,
							  icon=qicons.actions.nounproject_folder_open.getQIcon())
		#self.addWidget

	def showCreateDialog(self):
		dlg = smlightsetup_actions.CreateLightSetupDialog(self)
		dlg.setupCreated.connect(
			lambda setup: self.reloadFromToolbarSignal.emit({'include_ids': [setup['id']],
															 'select_rows':  [setup['id']]}))
		dlg.exec_()