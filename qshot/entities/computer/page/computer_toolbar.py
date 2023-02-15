import logging
import qshot

from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qtwidgets2 as qtw
from qshot.entities.shot.page.shot_toolbar import *
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.icons2 as qicons
import qshot.qgrid.menus as qgrid_menus
import qshot.qgrid.toolbar as qgrid_toolbar
import qshot.entities.computer.page.computer_actions as actions
from qshot.lib.qdebug import widgets as qdebug_widgets

qb_hostState_str = {
            0 : 'none',
            1 : 'active',
            2 : 'panic',
            257 : 'down',
    }

class ToolBar(ToolBar):
	page_type = 'Computer'
	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
		b = qtw.PushButton(self, '  Sync with Filemaker  ', clicked=self.sync)
		self.mainLayout.addWidget(b)

		l = qtw.Label("  This page shows Qshot's cached copy of Filemaker's data")#. It is safe to edit stuff here")
		self.mainLayout.addWidget(l)

	def sync(self):
		cmd = qshot._PYTHON + ' %s/apps/fmsync/sync_entity_types/sync_computers.py -sleep 5' % qshot.ROOT
		print(cmd)
		os.system('start '+cmd)

	def _addToolBarItems(self):
		if qshot.DEBUGMODE:
			qdebug_widgets.makeReloadButton(self, self.mainLayout)
			qdebug_widgets.makeWingButton(self, self.mainLayout)