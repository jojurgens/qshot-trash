import qshot.gui.menus
import qshot.icons2 as qicons
import qshot.gui.tooltips as qhelp
from qshot.qt import QtGui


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
		try:
			merged = api_slate.merge_slates(self.selectedEntities())
		except Exception as err:
			if 'Cannot merge slates' in str(err):
				QtGui.QMessageBox.warning(self, 'Error', str(err), QtGui.QMessageBox.Ok)
			else:
				app = qshot.core.get_app_from_parent(self)
				app.gui.show_traceback(err, raise_exception=True)
			return

		self.reloadFromMenuSignal.emit({'include_ids': [merged['id']],
									   'select_rows': [merged['id']]})