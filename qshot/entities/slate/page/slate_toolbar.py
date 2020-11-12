import os
import qshot
import qshot.entities.shot.page.shot_toolbar as shot_toolbar
import qshot.icons2 as qicons
import qshot.constants as c
from qshot.loggers2 import getLogger
import qshot.qt.widgets as widgets

class ToolBar(shot_toolbar.ToolBar):
	#page_type = 'Slate'

	__debug = getLogger(__file__+'.ToolBar').debug

	def _addToolBarItemsFirst(self):
		widgets.createCommandButton(self.mainLayout, "QTake",
									lambda x: self.signal_command.emit(c.CMD_SHOW_QTAKE2,
																	   {'caller': 'slate toolbar'}),
									qicons.film.camera_negative.QIcon,
									flat=False,
									objectName=self.objectName()+'/showQTakeButton')

		widgets.createCommandButton(self.mainLayout, "Add Shots",
									lambda *x: self.signal_command.emit('showAddEntitiesWindow',
																		{'entity_type': 'Shot'}),
									qicons.actions.link.QIcon,
									flat=False,
									objectName=self.objectName()+'/showShotsWindow')



		widgets.createCommandButton(self.mainLayout, "Cleanup",
									self.runMaintenance,
									qicons.icons.command_prompt_16.QIcon,
									flat=False,
									objectName=self.objectName()+'/runMaintenance')

		super(ToolBar, self)._addToolBarItemsFirst()

	def runMaintenance(self, *x):
		os.startfile(qshot.ROOT + '/projects/kardemommeby/slate_maintenance.py')

