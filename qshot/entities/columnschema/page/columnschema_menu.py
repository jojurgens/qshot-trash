from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth

from qshot.loggers2 import getLogName, getLogger
_LOGNAME = getLogName(__file__)
debug = getLogger(_LOGNAME).debug

import qshot.gui.menus
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__debug = getLogger(_LOGNAME+'.ViewContextMenu').debug

	def add_items(self):
		self.__debug('')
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