# -*- coding: utf-

from functools import partial
from qshot import constants as c
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.menus
from qshot.entities.deadtask import deadtask_queries

from qshot import loggers

_TOOLTIPS = {
	'SuspendJob': 'Suspend a queued, rendering, or pending job.',
	'SuspendJobNonRenderingTasks': 'Suspends the Tasks for a Job that are not in the rendering state',
	'RequeueJob':'Requeues a Job. All rendering and completed Tasks for the Job will be requeued.',
	'PendJob': 'Place a Job with dependencies in the pending state',
	'ReleasePendingJob': 'Releases a pending Job',
	'CompleteJob': 'Completes a Job. All incomplete Tasks for the Job will be marked as complete',
	'FailJob': 'Fails a Job. All incomplete Tasks for the Job will be marked as failed',
	'DeleteJob': 'Stupid job, go away'
}

class ViewContextMenu(qshot.gui.menus.ViewContextMenu):
	_log = loggers.getLogger(__name__+'.ViewContextMenu')
	_qubePlugins = {}
	_reportDialog = None

	def add_items_first(self):
		self.addAction('View Task Reports', self.viewTaskReports)


	def add_items(self):
		pass

	def add_items_last(self):
		pass

	def viewTaskReports(self):
		reports = deadtask_queries.get_reports(self.first.sourcedata['JobID'],
											   self.first.sourcedata['TaskID'])
		if not self._reportDialog:
			from qshot.qt.widgets.dialogs import TextDialog
			self._reportDialog = TextDialog(self, title='Report', text=reports)
			self._reportDialog.resize(1600, 1000)
		else:
			self._reportDialog.textEdit.setPlainText(reports)
		self._reportDialog.show()