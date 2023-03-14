import qshot.icons2 as qicons
import qshot.gui.menus
from qshot.apps.qclock.config import constants
import qshot.gui.tooltips as qhelp
import qshot.apps.qclock.app

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	def add_items_first(self, *x, **xx):
		pass

	def add_items(self):
		if qshot._RUNNING_QCLOCK2:
			app = qshot.get_app(self)
			isinstance(app, qshot.apps.qclock.app.QClock)
			self.makeAction("Zero All",
							lambda: app.zero_rows(self.selectedEntities()), # Call qclock app directly. Signals are boring
							qicons.actions.kill,
							enabled = self.first.sourcedata['source']=='qshot')
			self.makeAction("Delete Row",
							lambda: app.delete_qclock_rows(self.selectedEntities()), # Call qclock app directly. Signals are boring
							qicons.actions.kill,
							enabled = self.first.sourcedata['source']=='qshot')

	def add_items_last(self, *x, **xx):
		pass