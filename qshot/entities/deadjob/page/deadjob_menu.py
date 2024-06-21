# -*- coding: utf-

from functools import partial
from qshot import constants as c
import qshot.icons2 as qicons
from qshot.qt import QtGui, Qt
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
		ic =  qicons
		s = 's' if len(self._menuSelectedEntities()) > 1 else ''
		dead = qicons.apps.deadline
		self._actions = {}
		dc = qshot.constants.deadline

		actions = []
		if not QtGui.QApplication.keyboardModifiers() == Qt.ControlModifier:
			actions.extend([
				#      operation          label                    icon              args
				(self, dc.play,           'Play',                  ic.film.play_smallArrow_darktheme, {}),
				(self, dc.go_to_shot,     '&Go to Shot',           qicons.arrow.thin_left_12, {}),

				(self, dc.open_destdir,   '&Open Output Folder',    ic.folder_open,   {}),
				(self, '','','',''),

				(self, dc.command,        'S&uspend Job',            dead, {'operation': 'SuspendJob', 'confirm': True}),
				(self, dc.command,        'Suspend Queued',          dead, {'operation': 'SuspendJobNonRenderingTasks', 'confirm': True}),
				(self, dc.command,        '&Resume Job',             dead, {'operation': 'ResumeJob', 'confirm': True}),
				(self, dc.command,        'Requeue Job',             dead, {'operation': 'RequeueJob', 'confirm': True}),
				(self, dc.command,        'Release &Pending Job',    dead, {'operation': 'ReleasePendingJob', 'confirm': True, 'enable': True}),
				(self, dc.command,        'Pend Job',                dead, {'operation': 'PendJob', 'confirm': True, 'enable': True}),
				(self, dc.command,        '&Complete Job',           dead, {'operation': 'CompleteJob', 'confirm': True, 'enable': True}),
				(self, dc.command,        'Delete Job',              dead, {'operation': 'DeleteJob', 'confirm': True, 'enable': True}),
				#(self, dc.command,       'Resume Failed Job',      dead, {'operation': 'ResumeJob', 'confirm': True}),

				(self, '','','',''),
				])
		actions.extend([
			(self, dc.set_clipboard, 'Copy Job &Id'+s,          ic.actions.paste, {'what': '_id'}),
			(self, dc.set_clipboard, 'Copy Batch &Name'+s,      ic.actions.paste, {'what': 'Batch'}),
			(self, dc.set_clipboard, 'Copy Job Name'+s,        ic.actions.paste, {'what': 'code'}),
			(self, dc.set_clipboard, 'Copy Shot Name'+s,        ic.actions.paste, {'what': 'shotname'}),
			(self, dc.set_clipboard, 'Copy Output Path'+s,      ic.actions.paste, {'what': 'OutDir'}),

			(self, '','','',''),
			(self, dc.show_batch_in_grafana,
			 'Show &Batch Group%s in Grafana' % s,
			 ic.logos.grafana, {}),
			(self, dc.show_job_in_grafana,
			 'Show &Job%s in Grafana' % s,
			 ic.logos.grafana, {}),
		])

		for menu, operation, label, icon, args in actions:
			if operation=='':
				self.addSeparator()
				continue
			elif isinstance(operation, str):
				enabled = args.get('enabled', True)
				def goob(operation, args):
					self.signal_command.emit(operation, args)
				callback = lambda x, o=operation, a=args: goob(o, a)
			else:
				callback = operation

			action = qth.makeAction(
				menu, label, callback, icon,
				enabled = self.actionEnablers(label),
				tooltip=_TOOLTIPS.get(args.get('operation'), '')
			)
			self._actions[operation] = action

		#if self.first.kolumnConfig.code.startswith('task_'):
		self.makeAction('Show Qshot Task History',
						self.showHistoryWindow)

		"""
		'Suspend Job',
		'Suspend Queued',
		'Resume Job',
		'Requeue Job',
		'Release Pending Job',
		'Pend Job',
		'Complete Job',
		'Delete Job',
		"""

	def actionEnablers(self, label):
		label = label.replace('&', '')
		jobs = self.selectedEntities()
		if label.endswith('s'):
			label = label[:-1]

		if label in ('Go to Shot', 'Copy Shot Name'):
			return any([j['shotname'] for j in jobs])

		if label in ('Play', 'Open Output Folder', 'Copy Output Path'):
			return any([j['OutDir'] for j in jobs])

		#    [j['status'] for j in jobs]
		all_running = all([j['status']=='running' for j in jobs])
		all_suspended = all([j['status']=='suspended' for j in jobs])
		all_completed = all([j['status']=='complete' for j in jobs])

		if all_suspended and label in ('Suspend Job', 'Suspend Queued'):
			return False

		if all_running and label in ('Release Pending Job', 'Resume Job'):
			return False

		if all_completed and label in (
			'Suspend Job', 'Suspend Queued', 'Release Pending Job', 'Pend Job', 'Complete Job'
			):
			return False

		return True

	def add_items(self):
		pass

	def add_items_last(self):
		pass

	def showHistoryWindow(self):
		from qshot.apps.history import showEntityHistoryDialog
		showEntityHistoryDialog(self.parent(), 'Task',
								self.first.sourcedata['task_id'])

##	def goToShotPage(self, *x):
##		self.signal_command.emit(
##			dc.go_to_shot,
##			{'jumpToPage': 'Shot',
##			 'projectname':  self.selected[0].sourcedata['projectname'],
##			 'seqnames': [job.sourcedata['seqname'] for job in self.selected],
##			 'shotnames': [job.sourcedata['shotname'] for job in self.selected]
##			 }
##		)