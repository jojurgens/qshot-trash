import qshot.icons2 as qicons
import qshot.gui.menus
from qshot.apps.qclock.config import constants, SHOW_COMMENT_CONTEXTMENU

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	pass
	##def add_items_first(self):
	##	if SHOW_COMMENT_CONTEXTMENU:
	##		self.makeAction('Add Comment...', self._emitAddComment)
    ##
	##def _emitAddComment(self):
	##	self.signal_command.emit(constants.ADD_COMMENT,
	##							 {'day': self.first.kolumnConfig.code,
	##							  'entry': self.first.sourcedata})
