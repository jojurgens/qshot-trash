from qshot.qt import QtGui
import qshot.icons2 as qicons
import qshot.gui.menus

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	def _delete_or_purge(self, operation):
		self._log.debug(operation)

		slected = self._menuSelectedEntities()
		if any([sl['hours'] for sl in slected]):
			QtGui.QMessageBox.warning(
				self, 'Nope, sorry', 'Cannot delete entries that have hours'
			)
			return
		super(ViewContextMenu, self)._delete_or_purge(operation)