from qshot.qt import QtGui, QtCore, Qt
from qshot import constants as c
from qshot.lib.qpath import pathstr
import qshot.gui.pages.entity_page as entity_page
from qshot import loggers
from qshot.entities.deadlinetask.page import deadlinetask_menu
from qshot.entities.deadlinetask import deadlinetask_queries
from qshot.entities.deadlinetask import deadlinetask_actions as render_actions


class Page(entity_page.EntityPage):
	page_type = 'DeadlineTask'

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: deadlinetask_menu.ViewContextMenu
	    },
	    'pageConfig2017': {
	        'sidebar_width': 300
	    },
	    'gridConfig2017': {
	        'thumbnailRatio': 1.77777777,
	        'defaultGrouping': 'Batch',
	        'gridConfig (page) hello': 989711
	    }
	}
	_log = loggers.getLogger(__name__+'.Page')

	def _command_delegator(self, what, args):
		entities = self._pageSelectedEntities()
		job_ids = [x['_id'] for x in entities]
		dc = c.deadline

		if what==c.grSave_saveTask:
			from qshot.entities.deadline.page import scratch
			scratch.saveTask(self, args)

		elif what==dc.open_destdir:
			render_actions.open_dir('destpath', entities, self.widget)

		elif what==dc.play:
			self.cmd_play()

		elif what == dc.command:
			"""
			SuspendJob -  Suspend a queued, rendering, or pending job.
			SuspendJobNonRenderingTasks - Suspends the Tasks for a Job that are not in the rendering state
			ResumeJob
			ResumeFailedJob
			DeleteJob
			RequeueJob - Requeues a Job. All rendering and completed Tasks for the Job will be requeued
			PendJob - Place a Job with dependencies in the pending state
			ReleasePendingJob - Releases a pending Job
			CompleteJob - Completes a Job. All incomplete Tasks for the Job will be marked as complete
			FailJob - Fails a Job. All incomplete Tasks for the Job will be marked as failed
			UpdateJobSubmissionDate - Sets the Job's submission date to the current time
			"""
			if args.get('confirm'):
				doWhat = args['operation']
				if doWhat=='SuspendJobNonRenderingTasks':
					doWhat = 'suspend none rendering tasks'
				elif doWhat=='ResumeFailedJob':
					doWhat = 'resume failed job'
				elif doWhat=='ReleasePendingJob':
					doWhat = 'release pending'
				else:
					doWhat = doWhat.replace('Job', '').lower()

				reply = QtGui.QMessageBox.question(
					self.widget, 'Deadline Command',
					('Are you sure you want to %s selected job%s'
					 % (doWhat, '' if len(entities)==1 else '')),
					QtGui.QMessageBox.Yes | QtGui.QMessageBox.No,
					QtGui.QMessageBox.Yes)
				if reply== QtGui.QMessageBox.No:
					return
			result = render_actions.deadline_command(args['operation'], self.selectedEntities(),
													 self.entities(), self.widget)
			#self.reloadGridFromPage(clear=True)

		elif what==c.deadline.set_clipboard:
			render_actions.copy_to_clipboard(jobs=entities, **args)

		else:
			super(Page, self)._command_delegator(what, args)