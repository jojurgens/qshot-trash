import datetime as dt
import qshot.qt.all as qt
import qshot.icons2 as qicons
from qshot.qt import qtawesome
import qshot.apps.qclock.app as qclock_app
import qshot.gui.menus

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	setStatusSignal = qt.Signal(str)

	def add_items_first(self, *x, **xx):
		pass

	def add_items(self):
		can_approve = qshot.LoggedInUser.shortname in qshot.config.Permissions.approve_hours
		#if qshot._RUNNING_QCLOCK:
		app = qshot.get_app(self)  # type: qclock_app.QClock

		grid = self.parent()
		#cell = grid.cellUnderMouse()
		cellData = grid._underCursor
		try:
			colConfig = cellData['column']
			daySelected = colConfig.code in ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']
			if daySelected:
				dayData = cellData['rowData'].qr_days[colConfig.code]
			else:
				dayData = {}
		except:
			print('Stupid grid.cellUnderMouse() bug')
			daySelected = dayData = None

		# Call qclock app directly. Signals are boring
		self.makeAction(
			"Batch Set Value (day)...",
			lambda: app.batch_set_value(
				self.selectedEntities(),
				gui = True,
				day = dayData
			),
			enabled=daySelected,
			icon=qtawesome.icon('ri.arrow-up-down-fill')
		)

		self.makeAction(
			"Zero All",
			lambda: app.zero_rows(self.selectedEntities()),
			qicons.actions.kill
		)
		self.makeAction(
			"Delete Row%s" % ('s' if len(self.selectedEntities()) > 1 else ''),
			lambda: app.delete_qclock_rows(self.selectedEntities()),
			qicons.actions.kill
		)
		self.addSeparator()
		self.makeAction(
			"Force TidsBanken Sync",
			lambda: app.message_from_child(
				'force_tidsbanken_sync',
				row = cellData['rowData'],
				day = dayData
				),
			enabled = daySelected
		)
		self.addSeparator()
		for label, value, show in (
			('Submit to Approval', 'rev', True),
			('Revoke Submit', '', True),
			('Start Reviewing', 'chk', not dayData),
			('Reject', 'rej', can_approve),
			('Approve', 'apr', can_approve),
		):
			#row, day = None, None
			if dayData:
				label += ' (%s)' % dayData.tw_date.strftime('%A, %b %d')
				#row = cellData['rowData']
			else:
				label += ' (Whole Week)'
				#day = dayData

			self.makeAction(
				label,
				lambda x, v=value: self.signal_command.emit(
					'setTaskWorkStatus2', {
						'value': v,
						'row': cellData['rowData'],
						'day': dayData
					}
				)
			)

	def add_items_last(self, *x, **xx):
		pass