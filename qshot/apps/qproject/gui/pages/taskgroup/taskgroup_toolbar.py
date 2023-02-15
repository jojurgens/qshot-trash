from __future__ import print_function

import os
import qshot
import qshot.qt.qtwidgets as qtw
from qshot import loggers2 as loggers
from qshot.gui import toolbar3

class ToolBar(toolbar3.ToolBar):
	page_type = 'whatevva'
	_sync_script = qshot._PYTHON + ' %s/apps/qproject/qore_sync/main.py -sleep 5' % qshot.ROOT
	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
		b = qtw.PushButton(self, '  Sync with Filemaker  ', clicked=self.sync)
		self.mainLayout.addWidget(b)

		l = qtw.Label("  This page shows Qshot's cached copy of Filemaker's data")
		self.mainLayout.addWidget(l)

	def sync(self):
		cmd = self._sync_script
		print(cmd)
		os.system('start '+cmd)

