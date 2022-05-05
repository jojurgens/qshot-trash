import qshot
from qshot import loggers
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qtwidgets2 as qtw
from qshot.entities.shot.page.shot_toolbar import *
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.icons2 as qicons
import qshot.lib.debug as debug
import qshot.qgrid.menus as qgrid_menus
import qshot.qgrid.toolbar as qgrid_toolbar
import qshot.entities.computer.page.computer_actions as actions

qb_hostState_str = {
            0 : 'none',
            1 : 'active',
            2 : 'panic',
            257 : 'down',
    }

class ToolBar(ToolBar):
	page_type = 'Computer'
	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItemsFirst(self):
		pass

	def _addToolBarItems(self):
		if qshot.DEBUGMODE:
			debug.build_reload_button(self, self.mainLayout)
			debug.build_wing_button(self, self.mainLayout)