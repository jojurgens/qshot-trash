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
			tooltip = 'Update Layout & Anim bid days on selected sequences'
		)
		makeAction(
			self, 'Show Bid Calculations',
			callback = lambda: self._bidDaysCommand(get_calculations=True),
			icon = qta2.icon('ph.plus-minus-bold'),
			tooltip = (
				'Preview calculations that will be made when updating'
				'\nLayout & Anim bid days on selected sequences'
			)
		)
		self.addSeparator()

		makeAction(
			self, 'Set Layout Bid Days',
			callback = lambda: self._applyBid('layout'),
			icon = qta2.icon('ph.plus-minus-bold'),
			tooltip = '\n'.join([
				'Set a specific bid days value on the sequence.'
				'This will update the sec per day values on shots',
				'in order to reach the desired Bid Days value for',
				'the whole sequence'
			])
		)
		makeAction(
			self, 'Set Anim Bid Days',
			callback = lambda: self._applyBid('anim'),
			icon = qta2.icon('ph.plus-minus-bold'),
			tooltip = (
				'Update the sec per day values on shots in order to reach a specific'
				' Bid Days value for the whole sequence'
			)
		)

		makeAction(
			self, 'Transfer Bid Days',
			callback = lambda: self._transferBid(),
			icon = qta2.icon('ph.plus-minus-bold'),
			tooltip = 'Move bid days from one sequence to another'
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
		value, ok = qt.QInputDialog.getDouble(
			self, 'Bidarooni', (
				'Enter the total number of bid days gfor selected sequence.'
				'\nThis will update the `sec per day` values on all shots.'
			), 0, 0, 666, 0.1
		)
		if ok is True:
			"""from qshot.apps.bid_days import apply_bid
			new_bids = apply_bid.set_sec_per_day(
				self.selectedEntities()[0], step, value, apply=False
			)
			text = apply_bid.print_table(new_bids, step)

			from qshot.qt.widgets.dialogs import MegaDialog
			font = qt.QFont('courier')
			font.setPointSize(10)
			dlg = MegaDialog(
				parent = qshot.get_app(self).window,
				title = 'Updating Bid Days...',
				text='%s' % text,
				message = (
					'Enter the total number of days that work on this step should take.'
					'This will update the `sec per day` values on all shots in the sequence'
				),
				message2 = 'Apply changes?',
				showDetails=True,
				width = 600,
				height = 450,
				font = font,
				readOnly=True

			)
			def balls():
			"""
			if 1:
				seq = self.selectedEntities()[0]
				#self.setCursor(qt.Qt.BusyCursor)
				#qt.QApplication.processEvents()
				from qshot.actions.run_script import apply_bid_days_command
				apply_bid_days_command(
					projectcode = seq['project']['code'],
					sequence = seq['id'],
					sequence_code_oh_for_fucks_sake = seq['code'],
					step = step,
					value = value
				)
				#self.setCursor(qt.Qt.ArrowCursor)
				#qt.QApplication.processEvents()
				#self.parentPage.reloadGridFromPage()
			#dlg.gui.buttonBox.accepted.connect(balls)

	def _bidDaysCommand(self, get_calculations):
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

	def _jumpToShot(self, *x):
		window = qshot.get_app_strict(self).window # type: QshotWindow
		window.jumpToPage(
			'Shot', selectSequences = [q['id'] for q in self.selectedEntities()],
		)
