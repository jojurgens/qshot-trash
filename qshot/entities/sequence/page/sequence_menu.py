from qshot import loggers
from qshot.qt.qthelpers import makeAction
import qshot.icons2 as qicons2
import qshot.gui.menus
import qshot.qt.qtawesome as qta2


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__)

	def add_items(self):
		self._log.debug('')
		makeAction(
			self, 'Jump to ShotList',
			callback = self._jump_to_shotlist,
			icon = qicons2.arrow.thin_right_12,
		)
		self.addSeparator()
		makeAction(
			self, 'Show Bid Calculations',
			callback = lambda: self.bid_days_command(get_calculations=True),
			icon = qta2.icon('ph.plus-minus-bold')
		)
		makeAction(
			self, 'Update Bid',
			callback = lambda: self.bid_days_command(get_calculations=False),
			icon = qta2.icon('ph.plus-minus-bold')
		)
		self.addSeparator()

	def _jump_to_shotlist(self, *x):
		self.signal_command.emit(
			'setSelectedSequences',
			{'jumpToPage': 'Shot', 'sequences': [q.sourcedata for q in self.selected]},
		)

	def bid_days_command(self, get_calculations):
		seqs = self.selectedEntities()
		from qshot.actions.run_script import bid_days_command
		bid_days_command(
			projectcode=seqs[0]['project']['code'],
			sequences = ','.join([q['code'] for q in seqs]),
			get_calculations = get_calculations
		)
		"""
		# apps/bid_days/sequence_bid_days.py is py3 only, so cant run in gui yet

		from qshot.apps.bid_days.sequence_bid_days import update_bid_days
		text = update_bid_days(seqs[0]['project'], seqs, get_calculations=True, dry_run=True)
		from qshot.qt.widgets.dialogs import TextDialog2
		dlg = TextDialog2(
			self.parent(),
			text = text,
			title = 'Calculations',
			textStyleSheet = 'font: 9pt "courier"; color: rgb(220, 220, 220); background-color: rgb(55, 55, 55)',
			width = 730,
			height = 900
		)
		dlg.exec_()
		"""
