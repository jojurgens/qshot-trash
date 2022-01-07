import os
import qshot
import qshot.actions
import qshot.entities.shot.page.shot_toolbar as shot_toolbar
import qshot.icons2 as qicons
import qshot.constants as c
from qshot import loggers
import qshot.qt.widgets as widgets

class ToolBar(shot_toolbar.ToolBar):
	#page_type = 'Slate'

	_log = loggers.getLogger(__file__+'.ToolBar')

	def _addToolBarItemsFirst(self):
		widgets.createCommandButton(self.mainLayout, " QTake",
									lambda *x: self.signal_command.emit(c.CMD_SHOW_QTAKE2,
																	   {'caller': 'slate toolbar'}),
									qicons.film.camera_negative.QIcon,
									flat=False,
									objectName=self.objectName()+'/showQTakeButton')

		widgets.createCommandButton(self.mainLayout, "Add Shots",
									lambda *x: self.signal_command.emit('showAddEntitiesWindow',
																		{'entity_type': 'Shot',
																		 'guiMessage': 'Drag shots from this window and drop on the slate you want to add it to'}),
									qicons.actions.link.QIcon,
									flat=False,
									objectName=self.objectName()+'/showShotsWindow')

		if qshot.DEBUGMODE:
			# Link entities command - new and funky
			qshot.actions.experimental.ShowLinkEntitiesWindow\
				 .happyAction(self, entity_type='Shot', dragWhat='shots', dropOn='assets')

		widgets.createCommandButton(self.mainLayout, "Open Slate Folder",
									self.openSlateFolder,
									icon=qicons.actions.nounproject_folder_open.QIcon,
									flat=False,
									objectName=self.objectName()+'/openSlateFolder')

		widgets.createCommandButton(self.mainLayout, "Convert",
									lambda: self.signal_command.emit('submitSlate', {}),
									icon=qicons.apps.nuke.QIcon,
									flat=False,
									objectName=self.objectName()+'/openSlateFolder')


	def openSlateFolder(self):
		if self.page.selectedEntities():
			import qshot.sm.slatepaths as slatepaths
			slp = slatepaths.get_paths(self.page.selectedEntities()[0])
			slp.scene_dir.startfile()

	def submitConformJob(self):
		if self.page.selectedEntities():
			import qshot.sm.slatepaths as slatepaths
			slp = slatepaths.get_paths(self.page.selectedEntities()[0])
			slp.scene_dir.startfile()
