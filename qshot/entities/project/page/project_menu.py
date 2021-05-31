from qshot import loggers
from qshot.qt import QtCore
import qshot.icons2 as qicons
import qshot.gui.menus


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	signal_go_to_project = QtCore.Signal(object, bool)
	_log = loggers.getLogger(__name__)

	def add_items(self):
		super(ViewContextMenu, self).add_items()

		self.makeAction('Jump to Project',
				        lambda x, f=self.first: self.signal_go_to_project.emit(f, True),
				        qicons.arrow.thin_right_12,
				        enabled=self.single)