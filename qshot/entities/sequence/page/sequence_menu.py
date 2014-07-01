#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot.qt import QtCore, QtGui, Qt
from qshot.qt.qthelpers import makeAction
import qshot.icons2 as qicons2
import qshot.gui.menus

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):

	__logname = 'PIKKEN'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	#def add_column_specific_actions(self):
	#	'''Show extra menu items if it is defined for selected column'''


	def add_items(self):
		self.__debug('')
		makeAction(self, 'Jump to ShotList',
		           callback=self._jump_to_shotlist,
		           icon=qicons2.arrow.thin_right_12)

	def _jump_to_shotlist(self, *x):
		self.signal_command.emit('jump_to', {'what': 'Shot',
		                                     'sequences': [q.sourcedata for q in self.selected]})