from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.qthelpers import makeAction
import qshot.icons2 as qicons2
import qshot.gui.menus

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	__debug = qshot.loggers2.getLogger(qshot.loggers2.getLogName(__file__)).debug

	def add_items(self):
		self.__debug('')
		makeAction(self, 'Jump to ShotList',
		           callback=self._jump_to_shotlist,
		           icon=qicons2.arrow.thin_right_12)

	def _jump_to_shotlist(self, *x):
		self.signal_command.emit('setSelectedSequences',
		                         {'jumpToPage': 'Shot',
		                          'sequences': [q.sourcedata for q in self.selected]})