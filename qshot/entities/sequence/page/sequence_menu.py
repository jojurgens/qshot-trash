from qshot.qt import QtCore, QtGui, Qt
from qshot import loggers
from qshot.qt.qthelpers import makeAction
import qshot.icons2 as qicons2
import qshot.gui.menus

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__)

	def add_items(self):
		self._log.debug('')
		makeAction(self, 'Jump to ShotList',
		           callback=self._jump_to_shotlist,
		           icon=qicons2.arrow.thin_right_12)

	def _jump_to_shotlist(self, *x):
		self.signal_command.emit('setSelectedSequences',
		                         {'jumpToPage': 'Shot',
		                          'sequences': [q.sourcedata for q in self.selected]})