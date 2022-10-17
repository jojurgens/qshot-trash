# -*- coding: utf-

from functools import partial
from qshot import constants as c
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.gui.menus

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

	def add_items_first(self):
		return
		ic =  qicons
		s = 's' if len(self._menuSelectedEntities()) > 1 else ''
		dead = qicons.apps.deadline
		self._actions = {}
		dc = qshot.constants.deadline
		for menu, operation, label, icon, args in [
			#      operation          label                    icon              args
		    (self, dc.play,           'Play',                  ic.film.play_smallArrow_darktheme, {}),
		    (self, dc.open_destdir,   'Open Output Folder',    ic.folder_open,   {}),
		    (self, '','','',''),

			(self, dc.command,       'Suspend Job',            dead, {'operation': 'SuspendJob', 'confirm': True}),
			(self, dc.command,       'Suspend Queued',         dead, {'operation': 'SuspendJobNonRenderingTasks', 'confirm': True}),
			(self, dc.command,       'Resume Job',             dead, {'operation': 'ResumeJob', 'confirm': True}),
			(self, dc.command,       'Requeue Job',            dead, {'operation': 'RequeueJob', 'confirm': True}),
			(self, dc.command,       'Release Pending Job',    dead, {'operation': 'ReleasePendingJob', 'confirm': True, 'enable': True}),
			(self, dc.command,       'Pend Job',               dead, {'operation': 'PendJob', 'confirm': True, 'enable': True}),
			(self, dc.command,       'Complete Job',           dead, {'operation': 'CompleteJob', 'confirm': True, 'enable': True}),
			(self, dc.command,       'Delete Job',             dead, {'operation': 'DeleteJob', 'confirm': True, 'enable': True}),
			#(self, dc.command,       'Resume Failed Job',      dead, {'operation': 'ResumeJob', 'confirm': True}),

		    (self, '','','',''),
		    (self, dc.set_clipboard, 'Copy Job Id'+s,          ic.actions.paste, {'what': '_id'}),
		    (self, dc.set_clipboard, 'Copy Job Name'+s,        ic.actions.paste, {'what': 'Name'}),
		    (self, dc.set_clipboard, 'Copy Batch Name'+s,      ic.actions.paste, {'what': 'Batch'}),
		    (self, dc.set_clipboard, 'Copy Output Path'+s,     ic.actions.paste, {'what': 'OutDir'}),
		    ]:
			if operation=='':
				self.addSeparator()
			else:
				enabled = args.get('enabled', True)
				callback = partial(self.signal_command.emit, operation, args)
				action = qth.makeAction(menu, label, callback, icon,
										enabled = enabled,
										tooltip=_TOOLTIPS.get(args.get('operation'), ''))
				self._actions[operation] = action

	def add_items(self):
		pass

	def add_items_last(self):
		pass	def viewTaskReports(self):
		reports = deadtask_queries.get_reports(self.first.sourcedata['JobID'],
											   self.first.sourcedata['TaskID'])
		if not self._reportDialog:
			from qshot.qt.widgets.dialogs import TextDialog
			self._reportDialog = TextDialog(self, title='Report', text=reports)
			self._reportDialog.resize(1600, 1000)
		else:
			self._reportDialog.textEdit.setPlainText(reports)
		self._reportDialog.show()