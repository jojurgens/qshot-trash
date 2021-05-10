from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth

from qshot import loggers
debug = loggers.getLogger(__name__).debug

import qshot.gui.menus
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__)

	def add_items(self):
		self._log.debug('')
		self.addSeparator()
		qth.makeAction(self, 'Duplicate Entry',
		               lambda: self.signal_command.emit('duplicate_entry',
		                                {'firstSelected': self.first.sourcedata,
		                                 'selected': [x.sourcedata for x in self.selected]}),
		               enabled = False)
		qth.makeAction(self, 'Delete Entry',
		               lambda: self.signal_command.emit('delete_entry',
		                                {'firstSelected': self.first.sourcedata,
		                                 'selected': [x.sourcedata for x in self.selected]}))
		self.addSeparator()