import qshot.icons2 as qicons
import qshot.gui.menus

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	def add_items_first(self):
		self.makeAction('Submit to Qore...',
						lambda *x: self.signal_command.emit('submit_to_qore', {}),
						icon = qicons.actions.sync.QIcon)

