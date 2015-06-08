from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
#import qshot.entities.config.config_actions as config_actions

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
debug = register_logger(_LOGNAME).debug

import qshot.gui.menus
class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__debug = register_logger(_LOGNAME+'.ViewContextMenu').debug

	def add_items(self):
		self.__debug('')
		self.addSeparator()
		qth.makeAction(self, 'Duplicate Entry',
		               lambda: self.signal_command.emit('duplicate_entry',
		                                {'firstSelected': self.first.sourcedata,
		                                 'selected': [x.sourcedata for x in self.selected]}))
		qth.makeAction(self, 'Delete Entry',
		               lambda: self.signal_command.emit('delete_entry',
		                                {'firstSelected': self.first.sourcedata,
		                                 'selected': [x.sourcedata for x in self.selected]}))
		self.addSeparator()