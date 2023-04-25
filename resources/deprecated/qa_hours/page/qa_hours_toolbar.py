from __future__ import absolute_import

import os
import qshot
from qshot.qt import QtCore
import qshot.qt.qtwidgets as qtw
from qshot import loggers2 as loggers
import qshot.entities.work.page.work_toolbar

class ToolBar(qshot.entities.work.page.work_toolbar.ToolBar):
	page_type = 'Qa_hours'
	shitHackSignal = QtCore.Signal()
	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
		self.mainLayout.addWidget(qtw.Label('                             '))
		self.buildDateWidgets()

		qtw.Label(self,
	              "This page shows Qshot's cached copy of Qore's data",
	              styleSheet='color:rgb(180,180,180)',
	              parentLayout=self.mainLayout)

		#b = qtw.PushButton(self, '  Sync from Filemaker  ', clicked=self.sync,
		#				   parentLayout=self.mainLayout)
		#
		#l = qtw.Label("  This page shows Qshot's cached copy of Filemaker's data",
		#			  parentLayout=self.mainLayout)#. It is safe to edit stuff here")

	def sync(self):
		cmd = qshot._PYTHON + ' %s/apps/fmsync/mirror_fm_tables/mirror_qa_hours.py -sleep 5' % qshot.ROOT
		os.system('start '+cmd)
