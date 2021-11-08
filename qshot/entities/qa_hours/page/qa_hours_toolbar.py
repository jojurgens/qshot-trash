import os
import qshot
from qshot.qt import QtCore
import qshot.qt.qtwidgets as qtw
from qshot import loggers2 as loggers
from qshot.gui import toolbar3
import qshot.entities.work.page.work_toolbar

class ToolBar(qshot.entities.work.page.work_toolbar.ToolBar):
	page_type = 'Qa_hours'
	shitHackSignal = QtCore.Signal()
	_log = loggers.getLogger(__name__+'.ToolBar')

	def _addToolBarItems(self):
		lab = qtw.Label(self, 'Qore Calendar    ',
		                styleSheet='color:rgb(200,200,200);font-weight:bold; font-size:14px',
						parentLayout=self.mainLayout)
		self.mainLayout.addWidget(lab)
		self.buildDateWidgets()

		qtw.Label(self,
	              "This page shows Qshot's cached copy of Filemaker's data",
	              styleSheet='color:rgb(180,180,180)',
	              parentLayout=self.mainLayout)

		b = qtw.PushButton(self, '  Sync from Filemaker  ', clicked=self.sync,
						   parentLayout=self.mainLayout)

		l = qtw.Label("  This page shows Qshot's cached copy of Filemaker's data",
					  parentLayout=self.mainLayout)#. It is safe to edit stuff here")
		#self.mainLayout.addWidget(l)

	def sync(self):
		cmd = qshot._PYTHON + ' %s/apps/fmsync/mirror_fm_tables/mirror_qa_hours.py -sleep 5' % qshot.ROOT
		os.system('start '+cmd)
