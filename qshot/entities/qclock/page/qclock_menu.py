import qshot.icons2 as qicons
import qshot.gui.menus

if qshot._QCLOCK_VERSION==2:
	import qshot.apps.qclock_qore.app as qclock_app
	from qshot.apps.qclock_qore.config import constants
else:
	import qshot.apps.qclock.app as qclock_app
	from qshot.apps.qclock.config import constants

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	def add_items_first(self, *x, **xx):
		pass

	def add_items(self):
		if qshot._RUNNING_QCLOCK:
			app = qshot.get_app(self)  # type: qclock_app.QClock

			grid = self.parent()
			cell = grid.cellUnderMouse()
			try:
				colConfig = cell['columnConfig']
				daySelected = colConfig.code in ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']
				if daySelected:
					dayData = cell['rowData']['qr_days'][colConfig.code]
				else:
					dayData = {}
			except:
				print('Stupid grid.cellUnderMouse() bug')
				daySelected = dayData = None

			def faen(*x):
				app.batch_set_value(self.selectedEntities(),
									gui=True,
									day = dayData)
			# Call qclock app directly. Signals are boring
			self.makeAction("Batch Set Value...", faen,
							enabled = daySelected)
			self.makeAction("Zero All",
							lambda: app.zero_rows(self.selectedEntities()),
							qicons.actions.kill)
			self.makeAction("Delete Row",
							lambda: app.delete_qclock_rows(self.selectedEntities()),
							qicons.actions.kill)

	def add_items_last(self, *x, **xx):
		pass