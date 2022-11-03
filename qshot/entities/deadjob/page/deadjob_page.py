import qshot
from qshot.qt import QtGui, QtCore, Qt
from qshot import constants as c
from qshot.lib.qpath import pathstr
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.info as info
##import qshot.gui.pages.playback as playback
from qshot import loggers
from qshot.entities.version.page.form import version_form
from qshot.entities.deadjob.page import deadjob_menu
from qshot.entities.deadjob.page import deadjob_model
from qshot.entities.deadjob import deadjob_queries
from qshot.entities.deadjob import deadjob_actions as render_actions


class DeadJobLoadManager(entity_page.LoadManager):

	def loadNotes(self, sourcedata):
		# BUG 2022: Seems note panel may be loaded by both
		#           NoteTab.loadPanel() and by LoadManager.loadNotes()
		pass


class Page(entity_page.EntityPage):#, qshot.gui.pages.playback.PlaybackMixin):
	page_type = c.DEADLINE_PAGETYPE
	_loadManagerClass = DeadJobLoadManager

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: qshot.entities.deadjob.page.deadjob_menu.ViewContextMenu,
			c.QGRID_MODEL: deadjob_model.DeadJobModel,
			c.QGRID_STORE: deadjob_model.DeadJobStore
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

	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)
		self._renderPageDialog = None

	def runCommand(self, name, args=None):
		# New Command thing that includes entities and stuff with args and
		# auto discovers what action to run
		if name=='allVersionsToolbar':
			dateBox = self.sidebar.boxes['dates']
			dateBox.setDateRange('today')
			self.sidebar.accordions['dates'].setCollapsed(False)
		else:
			super(Page, self).runCommand(name, args)

	def buildPage(self, subtabNameHack=False):
		super(Page, self).buildPage(subtabNameHack)
		if self.GUI.isSubTab():
			self._buildInfoStrip()

	def loadSubtab(self, entities, *x, **xx):
		from . import scratch
		toolbarFilters = self.toolBar.getFilters()

		scratch.loadSubTab(self, entities,
						   arnold_only=toolbarFilters['arnold_only'],
						   last_7_days=toolbarFilters['last_7_days'],
						   exclude_preview=toolbarFilters['exclude_preview'],
						   exclude_failed=toolbarFilters['exclude_failed'],
						   limit_shots=toolbarFilters['limit_shots_value'] if toolbarFilters['limit_shots'] else 0)
		self._current_filters = entities
		if self.GUI.isSubTab():
			self._updateInfoStrip()

	def _command_delegator(self, what, args):
		entities = self._pageSelectedEntities()
		job_ids = [x['_id'] for x in entities]
		dc = c.deadline

		if what==c.grSave_saveTask:
			self.saveTask(args)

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

	def cmd_play(self, *x, **xx):
		render_actions.play_deadline_job(self._pageSelectedEntities(),
										 self.ENTITY_LIST2, self.widget,
										 playback_settings = self.app18.preferences2018.playPrefs)

	def cmd_open_dir(self, *x, **xx):
		self._command_delegator(c.deadline.open_destdir, None)

	def _buildInfoStrip(self):
		self.infoStrip = QtGui.QLabel('')
		self.GUI.page_layout.grid_mainLayout.addWidget(self.infoStrip)

	def _updateInfoStrip(self):
		text = info.StatusBarInfo('Render', self.ENTITY_LIST2, self._pageSelectedEntities())
		text = text.text()
		self.infoStrip.setText(text)

	def afterGridSelectionChangedSlot(self, gridSelectionData):
		if self.GUI.isSubTab():
			try:
				self.content._updateInfoStrip()
			except:
				self._updateInfoStrip()
		super(Page, self).afterGridSelectionChangedSlot(gridSelectionData)

	def saveTask(self, args):
		from qshot.sql.model import Task
		import qshot.constants as c
		#import qshot.api.task as api_task
		self._log.debug('Save task')
		self.widget.setCursor(Qt.BusyCursor)

		status = args['entities'][0]['status']

		tasks_ids = [t['id'] for t in args['entities']]
		tasks = Task.find(Task.id.in_(tasks_ids))
		for t in tasks:
			t.status = status
		Task.commit()

		update_rows = []
		for row in self.entities():
			if row['task_id'] in tasks_ids:
				update_rows.append({'id': row['id'], 'task_status': status})

		assert c.QGRID_UPDATEROWS
		self.pageGrid._gridUpdateRows(update_rows, caller='saveTask2018') # qclock
		self.widget.setCursor(Qt.ArrowCursor)

		# tried to implement the Rejected note popup, but the TaskStatus note
		# thing is a pain and should be refactored first
		"""
		if status in ('rej','tfix','hld'):
			from qshot.entities.note.create_task_status_notes \
				 import CreateTaskStatusNoteDialog, create_taskstatus_note

			#version_ids = sorted(set([x['version_id'] for x in self.selectedEntities()]))
			#versions = qshot.api.resolve('Version', version_ids)

			for task in tasks:
				LOG.debug('Show CreateTaskStatusNoteDialog')
				dialog = CreateTaskStatusNoteDialog(self.widget, args['step'],
													ent, args['values']['status'])
				dialog.create_taskstatus_note.connect(
					lambda *x: create_taskstatus_note(self.widget, *x))
				dialog.exec_()

			if self.GUI.panels['noteWidget']:
				# todo: Reload parent when this is called from subtab
				self.GUI.panels['noteWidget'].reloadNotes()

		# # #
		"""
