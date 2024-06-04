import webbrowser, urllib, sys
if sys.version_info.major == 2:
	from urllib import quote
else:
	from urllib.parse import quote


import qshot
from qshot.qt import QtGui, Qt
from qshot import constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.gui.info as info
from qshot import loggers
import qshot.entities.deadjob.page.deadjob_menu
from qshot.entities.deadjob.page import deadjob_model
from qshot.entities.deadjob import deadjob_actions as render_actions
import qshot.entities.note.create_task_status_notes as crnote

if qshot.TYPE_CHECKING:
	from qshot.gui.main import QshotWindow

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
		self._log.debug('Run commmand: %s' % name)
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

	def _command_delegator(self, what, args):
		entities = self._pageSelectedEntities()
		dc = c.deadline


		if what==c.grSave_saveTask:
			self.saveTask(args)

		elif what==dc.open_destdir:
			render_actions.open_dir('destpath', entities, self.widget)

		elif what==dc.play:
			self.cmd_play()

		elif what==dc.go_to_shot:
			self.goToShot(**args)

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

			render_actions.deadline_command(
				operation = args['operation'],
				jobs = self.selectedEntities(),
				all_jobs = self.entities(),
				widget = self.widget
			)
		elif what==c.deadline.set_clipboard:
			render_actions.copy_to_clipboard(jobs=entities, **args)

		elif what in (c.deadline.show_job_in_grafana, c.deadline.show_batch_in_grafana):
			for job in entities[:10]:
				if what==c.deadline.show_job_in_grafana:
					url = (
						'http://rws03-linux.qvisten.no:3000/d/e2986b1e-7fed-4719-bab5-30ff0a9dbf16/'
						'03-job?var-jobState=All&var-jobId=%s' % job['_id']
					)
				else:
					url = (
						'http://rws03-linux.qvisten.no:3000/d/f71381f1-da5a-4f57-bfaf-577c19e69ea5/'
						'02-batch?var-jobState=All&var-batchName=%s' % quote(job['Batch'])
					)
				webbrowser.open(url)
				"""
		elif what==c.deadline.show_batch_in_grafana:
			# batch name example:
			# http://rws03-linux.qvisten.no:3000/d/f71381f1-da5a-4f57-bfaf-577c19e69ea5/02-batch?var-jobState=All&var-batchName=sabeltann2:%20q004.0_s018.0%20-%20AssetSim%20Publish%20-%20Jun%2021,%2001:29&from=now-30d&to=now&orgId=1
			jobs = self.selectedEntities()[:10]
			for job in jobs:
				url = (
					'http://rws03-linux.qvisten.no:3000/d/f71381f1-da5a-4f57-bfaf-577c19e69ea5/'
					'&var-batchName=%s' % quote(job['batchname'])
				)
				webbrowser.open(url)
		elif what==c.deadline.show_job_in_grafana:
			# http://rws03-linux.qvisten.no:3000/d/e2986b1e-7fed-4719-bab5-30ff0a9dbf16/03-job?var-jobState=All&var-jobId=6674bfc3ecef4801b20884cd&from=now-6h&to=now&orgId=1
			jobs = self.selectedEntities()[:10]
			for job in jobs:
				url = (
					'http://rws03-linux.qvisten.no:3000/d/e2986b1e-7fed-4719-bab5-30ff0a9dbf16/'
					'&var-jobId=%s' % job['_id']
				)
				webbrowser.open(url)
"""

		else:
			super(Page, self)._command_delegator(what, args)

	def goToShot(self, **kwa):
		jobs = self.selectedEntities()
		#projectname = jobs[0]['projectname']
		seqnames = [job['seqname'] for job in jobs]
		shotnames = [job['shotname'] for job in jobs]

		seqQuery = ("SELECT id FROM Sequence"
					" WHERE project_id={project_id}"
					" AND code IN ('{seqnames}')"
					.format(project_id = self.project.id,
							seqnames = "', '".join(seqnames)))
		seqIds = [q['id'] for q in qshot.api.execute_query(seqQuery)]

		shotQuery = ("SELECT id FROM Shot"
					" WHERE project_id={project_id}"
					" AND code IN ('{shotnames}')"
					.format(project_id = self.project.id,
							shotnames = "', '".join(shotnames)))
		shotIds = [q['id'] for q in qshot.api.execute_query(shotQuery)]

		window = qshot.get_app_strict(self).window # type: QshotWindow
		window.jumpToPage('Shot', selectSequences=seqIds, selectShots=shotIds)

	def cmd_play(self, *x, **xx):
		render_actions.play_deadline_job(
			jobs = self._pageSelectedEntities(),
			all_jobs = self.ENTITY_LIST2,
			widget = self.widget,
			playback_settings = self._pageApp.preferences2018.playPrefs)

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

		self._log.debug('Save task')
		self.widget.setCursor(Qt.BusyCursor)

		jobs =  args['entities']
		status = args['values']['status']

		tasks_ids = [t['task_id'] for t in jobs]
		tasks = Task.find(Task.id.in_(tasks_ids))
		for t in tasks:
			t.status = status
		Task.commit()

		update_rows = []
		for row in self.entities():
			# Since multiple job rows may point to the same task, we need to
			# update all rows containing the tasks we just set status on
			if row['task_id'] in tasks_ids:
				update_rows.append({'id': row['id'], 'task_status': status})

		c.QGRID_UPDATEROWS
		self.pageGrid._gridUpdateRows(update_rows, caller='saveTask2018') # qclock
		self.widget.setCursor(Qt.ArrowCursor)


		if status in crnote._SHOW_DIALOG_WHEN_SETTING_STATUSES:
			self.showNoteDialog(jobs, args)

	def showNoteDialog(self, jobs, args):
		from qshot.sql.model import Shot, Task, Version
		steps = set([j['step'] for j in jobs])
		if len(steps) > 1:
			# dea,l with this later
			self._log.warn('Can only create notes on one step at a time')
			return

		tasks_versions_shots = []
		for job in jobs:
			entry = [job['shot_id']]

			if job['task_id'] and job['version_id']:
				entry.extend([job['task_id'], job['version_id']])
				if entry not in tasks_versions_shots:
					tasks_versions_shots.append(entry)

			elif job['task_id']:
				entry.extend([job['task_id'], None])
				if entry not in tasks_versions_shots:
					tasks_versions_shots.append(entry)

			elif job['version_id']:
				entry.extend([None, job['version_id']])
				if entry not in tasks_versions_shots:
					tasks_versions_shots.append(entry)

		shotrecords, taskrecords, versionrecords = [], [], []
		for entry in tasks_versions_shots:
			shot_id, task_id, version_id = entry
			shot = Shot.find_one(Shot.id == shot_id)
			shotrecords.append(shot)

			if task_id:
				task = Task.find(Task.id == task_id)
				if task:
					taskrecords.append(task[0])

			if version_id:
				version = Version.find(Version.id == version_id)
				if version:
					versionrecords.append(version[0])

		if any([shotrecords, taskrecords, versionrecords]):
			self._log.info('Show CreateTaskStatusNoteDialog')

			dialog = crnote.DeadJobNoteDialog(
				self.widget,
				step = jobs[0]['step'],
				shots = shotrecords,
				tasks = taskrecords,
				versions = versionrecords,
				status = args['values']['status']
			)
			dialog.exec_()
			crnote._reloadNotePanelUglyHack(self)
