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
			parentLayout = self.mainLayout
		)

	def updateBid(self):
		run_script.update_bid_days(self.project['code'])