import os
import qshot
import qshot.entities.shot.page.shot_toolbar as shot_toolbar
import qshot.qt.qtwidgets2 as qtw
import qshot.icons2 as qicons
from qshot.actions import run_script

class ToolBar(shot_toolbar.ToolBar):

	def _addToolBarItemsLast(self):
		super(ToolBar, self)._addToolBarItemsLast()
		qtw.PushButton(
			self,
			objectName = self.objectName()+'/updateBidButton',
			text = ' Update bid/status',
			icon = qicons.icons.command_prompt_16.getQIcon(),
			clicked = self.updateBid,
			parentLayout = self.mainLayout,
			toolTip = 'Update Layout & Anim bid days on selected sequences'
		)

	def updateBid(self):
		if not self.page.selectedEntities():
			self.page.showAppMessage('warning', 'No', 'Nothing selected')
		else:
			run_script.bid_days_command(
				projectcode = self.project['code'],
				sequences = ','.join([q['code'] for q in self.page.selectedEntities()])
			)