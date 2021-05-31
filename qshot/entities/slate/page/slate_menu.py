from qshot import loggers
import qshot.gui.menus
import qshot.icons2 as qicons
import qshot.gui.tooltips as qhelp
from qshot.qt import QtGui
import qshot.entities.slate.page.slate_actions as ac


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__)

	def add_items_last(self):
		qshot.gui.menus.ViewContextMenu.add_items_last(self)
		self.makeAction("Merge Slates",
						lambda *x: self.signal_command.emit('mergeSlates', {}),
						icon = qicons.qshot.shot_merge,
						tooltip = qhelp.slate_merge,
						enabled = len(self.selected)>1)
		self.makeAction("Rename Slate",
						lambda *x: self.signal_command.emit('renameSlate', {}),
						enabled = len(self.selected)==1)

		self.addSeparator()
		self.makeAction("Rotate Slate 0",
						lambda *x: self.signal_command.emit('rotateGoddamnSlate', {'direction': 0}),
						checkable = True,
						checked = not self.first.sourcedata['rotate'])
		self.makeAction("Rotate Slate 180",
						lambda *x: self.signal_command.emit('rotateGoddamnSlate', {'direction': 180}),
						checkable = True,
						checked = self.first.sourcedata['rotate'])