from qshot import loggers
from qshot.qt.qthelpers import makeAction
import qshot.icons2 as qicons2
import qshot.gui.menus
import qshot.qt.spyder.icon_manager as ima
import qshot.qt.spyder.qtawesome as qta
import qshot.qt.qtawesome as qta2
from qshot.qt.QtGui import QColor
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__)

	def add_items(self):
		self._log.debug('')
		makeAction(
			self, 'Jump to ShotList',
			callback = self._jump_to_shotlist,
			icon = qicons2.arrow.thin_right_12,
		)
		makeAction(
			self, 'Show Bid Calculations',
			callback = self.showBidCalculations,
			icon = qta2.icon('ph.plus-minus-bold')
		)

	def _jump_to_shotlist(self, *x):
		self.signal_command.emit(
			'setSelectedSequences',
			{'jumpToPage': 'Shot', 'sequences': [q.sourcedata for q in self.selected]},
		)

	def showBidCalculations(self):
		seqs = self.selectedEntities()
		from qshot.sql.maintenance.sequence_bid_days import update_bid_days
		text = update_bid_days(seqs[0]['project'], seqs, get_calculations=True)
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
