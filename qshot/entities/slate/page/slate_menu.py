import qshot.gui.menus
import qshot.icons2 as qicons
import qshot.gui.tooltips as qhelp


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

	def mergeSlates(self):
		import qshot.api.slate as api_slate
		reload(api_slate)
		merged = api_slate.merge_slates(self.selectedEntities())
		self.reloadFromMenuSignal.emit({'include_ids': [merged['id']],
									   'select_rows': [merged['id']]})