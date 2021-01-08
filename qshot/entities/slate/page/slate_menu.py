import qshot.gui.menus
import qshot.icons2 as qicons
import qshot.gui.tooltips as qhelp
from qshot.qt import QtGui
import qshot.entities.slate.page.slate_actions as ac


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__logname = 'qgui.menus.ViewContextMenu'
	__debug = qshot.loggers2.getLogger(__logname).debug


	def add_items_last(self):
		qshot.gui.menus.ViewContextMenu.add_items_last(self)
		self.makeAction("Merge Slates",
						self.mergeSlates,
						icon = qicons.qshot.shot_merge,
						tooltip = qhelp.slate_merge,
						enabled = len(self.selected)>1)
		self.makeAction("Rename Slate",
						self.renameSlate,
						enabled = len(self.selected)==1)

	def mergeSlates(self):
		merged = ac.merge_slates(self, self.selectedEntities())
		if merged:
			self.reloadFromMenuSignal.emit({'include_ids': [merged['id']],
											'select_rows': [merged['id']]})

	def renameSlate(self):
		import qshot.entities.slate.page.slate_actions as slate_actions
		slate_actions.rename_slate_dialog(parent = self,
										  slate = self.selectedEntities()[0],
										  callback = lambda sl: self.signal_reloadData.emit())