import sys
import qshot
from qshot import loggers
import qshot.qt.all as qt
from qshot.qt.qthelpers import makeAction
import qshot.icons2 as qicons2
import qshot.gui.menus
import qshot.qt.qtawesome as qta2

if qshot.TYPE_CHECKING:
	from qshot.gui.main import QshotWindow


class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__)

	def add_items(self):
		self._log.debug('')
		showDebugTooltip = False
		makeAction(
			self, 'Jump to ShotList',
			callback = self._jumpToShot,
			icon = qicons2.arrow.thin_right_12,
		)
		self.addSeparator()

		makeAction(
			self, 'Update Sequence Bids',
			callback = lambda: self._bidDaysCommand(get_calculations=False),
			icon = qta2.icon('ph.plus-minus-bold'),
			tooltip = (
				'Update Layout & Anim bid days on selected sequences %s' % (
					'<br><br><tt>sequence_bid_days.py -project -sequences -steps</tt>'
					if showDebugTooltip else ''
				))
			)

		makeAction(
			self, 'Show Bid Calculations',
			callback = lambda: self._bidDaysCommand(get_calculations=True),
			icon = qta2.icon('ph.plus-minus-bold'),
			tooltip = (
				'Preview calculations that will be made when updating'
				' Layout & Anim bid days on selected sequences. %s' % (
					'<br><br><tt>sequence_bid_days.py -project -sequences -steps -get_calculations/tt>'
					if showDebugTooltip else ''
				))
			)

		self.addSeparator()

		bidDaysToolTip = (
			'<br><tt>apply_bid.py -step:str -sequence:int -value:float</tt>'
			if showDebugTooltip else ''
		)
		bidDaysToolTip = ('<br>' if showDebugTooltip else '\n').join([
			'Set a specific bid days value on the sequence.',
			'This will update the `sec per day` values on shots',
			'in order to reach the desired Bid Days value for',
			'the whole sequence.',
			bidDaysToolTip
		]).strip()

		makeAction(
			self, 'Set Layout Bid Days',
			callback = lambda: self._applyBid('layout'),
			icon = qta2.icon('ph.plus-minus-bold'),
			tooltip = bidDaysToolTip
		)
		makeAction(
			self, 'Set Anim Bid Days',
			callback = lambda: self._applyBid('anim'),
			icon = qta2.icon('ph.plus-minus-bold'),
			tooltip = bidDaysToolTip
		)

		makeAction(
			self, 'Transfer Bid Days',
			callback = lambda: self._transferBid(),
			icon = qta2.icon('ph.plus-minus-bold'),
			tooltip = 'Move bid days from one sequence to another %s' % (
				'<br><br><tt>transfer_bid.py -step:str -seq1:int -seq2:int -value:float</tt>'
				 if showDebugTooltip else ''
			)
		)
		self.addSeparator()


	def _transferBid(self):
		from qshot.apps.bid_days.gui import TransferBidDialog
		dlg = TransferBidDialog(
			parent = qshot.get_app(self).window,
			project_id = self.entities()[0]['project_id'],
			test_db = '-testdb' in sys.argv
		)
		dlg.show()

	def _applyBid(self, step):
		seq = self.selectedEntities()[0]
		try:
			task = next(t for t in seq['_tasks'] if t['step']==step)
			default = task.get('bid_days', 0.0)
		except:
			default = 0.0

		value, ok = qt.QInputDialog.getDouble(
			self, 'Bidarooni', (
				'Enter the total number of bid days for <b>{seq[code]} {step}</b>.'
				'<br>This will update the `sec per day` values on all shots.'
				.format(**locals())
			), # label
			default, # value
			0.0, # min
			666.0, # max
			2, # decimals
		)
		if ok is True:
			self.setCursor(qt.Qt.BusyCursor)
			qt.QApplication.processEvents()

			from qshot.actions.run_script import apply_bid_days_command
			apply_bid_days_command(
				projectcode = seq['project']['code'],
				sequence = seq['id'],
				sequence_code_oh_for_fucks_sake = seq['code'],
				step = step,
				value = value
			)
			qt.QTimer.singleShot(1000, lambda: self.setCursor(qt.Qt.ArrowCursor))

			#self.parentPage.reloadGridFromPage()
		#dlg.gui.buttonBox.accepted.connect(balls)

	def _bidDaysCommand(self, get_calculations):
		seqs = self.selectedEntities()
		from qshot.actions.run_script import bid_days_command
		bid_days_command(
			projectcode = seqs[0]['project']['code'],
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

	def _jumpToShot(self, *x):
		window = qshot.get_app_strict(self).window # type: QshotWindow
		window.jumpToPage(
			'Shot', selectSequences = [q['id'] for q in self.selectedEntities()],
		)
