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
			text = 'Update bid/status',
			icon = qicons.icons.command_prompt_16.getQIcon(),
			clicked = self.updateBid,
			parentLayout = self.mainLayout
		)

	def updateBid(self):
		command = os.path.normpath(
			'{python} {qshot_root}/sql/maintenance/_seq_status_bid_flow.py'
			' -project {project} -keep_open'
			.format(python=qshot._PYTHON, qshot_root=qshot.ROOT, project=self.project['code'])
		)
		run_script._run(command, start=True)
