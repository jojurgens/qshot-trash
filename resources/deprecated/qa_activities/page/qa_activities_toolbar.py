from __future__ import print_function

import os
import qshot
import qshot.qt.qtwidgets as qtw
from qshot import loggers2 as loggers
from qshot.gui import toolbar3
from qshot.entities.taskwork.page.taskwork_create import MegaNiceToolbar

class ToolBar(toolbar3.ToolBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
		b = qtw.PushButton(self, '  Sync with Filemaker  ', clicked=self.sync)
		self.mainLayout.addWidget(b)

		l = qtw.Label("  This page shows Qshot's cached copy of Filemaker's data")#. It is safe to edit stuff here")
		self.mainLayout.addWidget(l)

	def sync(self):
		cmd = qshot._PYTHON + ' %s/apps/fmsync/mirror_fm_tables/mirror_qa_activities.py -sleep 5' % qshot.ROOT
		print(cmd)
		os.system('start '+cmd)

