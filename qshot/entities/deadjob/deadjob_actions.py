from qshot.qsix import basestring
import os
import uuid
import logging

from qshot import Path as Qpath
from qshot import loggers
import qshot.config.environment as qenv
from qshot.qt import QtGui, QtCore, Qt
from qshot.lib.qdead.api import query

LOG = loggers.getLogger(__name__)

_RVPUSH_TAG = str(uuid.uuid1()).replace('-', '')
_DJV = r"C:\qvisten_pipeline\programfiles\video\DJV\bin\djv.exe"

def _cleanup_outdir(job):
	if isinstance(job['OutDir'], basestring):
		outdirs = job['OutDir'].split(',')
	else:
		outdirs = job['OutDir']
	outdirs2 = []
	for p in outdirs:
		if os.name=='nt':
			if p[0] in ('/', '\\') and p[1] not in ('/', '\\'):
				p = '/' + p
		outdirs2.append(p)
	return list(map(Qpath, outdirs2))

def open_dir(what, jobs, widget=None):
	LOG.info('%s: %s' % (what, ', '.join([job['code'] for job in jobs])))
	paths = []
	errors = []
	for job in jobs:
		if job['OutDir']:
			path = _cleanup_outdir(job)[0]
			if path.isfile():
				path = path.parent
			if path not in paths:
				if path.exists():
					paths.append(path)
				else:
					errors.append(path.fslash)
	for p in paths:
		p.startfile()
	if errors and widget:
		QtGui.QMessageBox.warning(widget, 'Damnit',
								  "Missing folder: %s" % ', '.join(errors))

def play_deadline_job(jobs, all_jobs, widget, playback_settings):
	LOG.info(','.join([job['code'] for job in jobs]))
	playback_paths = []
	handled_batches = []
	missing = []

	for job in jobs:
		batch = job['Batch']
		name  = job['code']

		if batch in handled_batches:
			continue

		# Mega hackparty - for jobs that don't have any playable material,
		# try to identify the job in the same batch that does.
		if any([x in batch for x in ('AnimPublish', 'Arnold')]) and 'Arnold' not in name:
			# find jobs belonging to the same batch
			batchjobs = [j for j in all_jobs if j['Batch']==batch]
			arnold_jobs = [j for j in batchjobs if 'Arnold' in j['code']]
			if arnold_jobs:
				job = arnold_jobs[0]
			else:
				arnold_jobs = query.find_jobs({'Props.Batch': batch,
											   'Props.Name': {'$regex': 'Arnold'}})
				if arnold_jobs:
					job = arnold_jobs[0]
				else:
					handled_batches.append(batch)
					continue

		if not job['OutDir'] or not job['OutFile']:
			return

		outdirs = _cleanup_outdir(job)

		##for filetype in ('.jpg', '.png', '.exr', '.tif', '.tiff'):
		##	outfile = [p for p in outdirs if filetype in p.lower()]
		##	if outfile:
		##		break

		# Can't always use the job's outfile value here, as it is missing on
		# some job types, and flat out wrong on others. Cache jobs, for example,
		# specify jpg as the output type, while the output is actually png!
		from qshot.apps.scan_versions.find_versions_on_disk import find_filesystem_versions
		step = job.get('step', job.get('Props', {}).get('Ex4'))
		fileversions, files = find_filesystem_versions(step, outdirs[0])
		path, framerange = None, [None, None]
		if fileversions:
			for filetype in ('jpg', 'png', 'exr', 'tif', 'tiff'):
				if path:
					break
				for imseq in fileversions[0].imseqs:
					if imseq.filetype==filetype:
						# fixme: Smarter way of doing this on FileSystemVersion object itself
						# That code is very very old, so will deal with it later...
						path_full = Qpath(fileversions[0].path_full)
						path = Qpath(path_full.parent, path_full.stem + '.' + filetype)
						framerange = (imseq.frameranges['existing_ranges'][0][0],
									  imseq.frameranges['existing_ranges'][-1][-1])
						break
		if path is None:
			missing.append(job.get('Name', job.get('Props', {}).get('Name')))
		else:
			playback_paths.append((path, framerange[0], framerange[1]))
			handled_batches.append(batch)

	if not playback_paths:
		QtGui.QMessageBox.information(widget, 'Nothing found',
									  ('Could not find any playable material'))
		return
	elif missing:
		QtGui.QMessageBox.information(widget, 'Stuff not found',
									  ('Could not find any playable material for job %s'
									   % ', '.join(missing)))

	if playback_settings.get('deadjobs_player', 'djv')=='djv':
		if quick_djv_install_hack(widget):
			return
		path, start, end = playback_paths[0]
		path = path % start
		command = (r'%s "%s"' % (_DJV, path))
	else:
		command = '{rv} -tag {tag} {operation} "{paths}"'.format(
			rv = qenv.get_rv('rvpush'),
			tag = _RVPUSH_TAG,
			paths = '" "'.join([p[0] for p in playback_paths]),
			operation = playback_settings['rvpush']
		)
	import subprocess
	subprocess.Popen(command)

def quick_djv_install_hack(widget):
	LOG.info('djv ho hey')
	if not os.path.exists(_DJV):
		dlg = QtGui.QMessageBox.information(
			widget, 'Installing DJV',
			('Please wait for DJV to be installed, then try again.'
			 '\nThis should only take a couple of seconds.'
			 '\n\nDJV loads much faster than Rv, and doesn\'t consume a license,'
			 '\nso it is the preferred player for render jobs. You can switch'
			 '\nto good old Rv in the PlayBack menu in the toolbar.'))
		dlg.exec_()
		os.startfile(r'S:\pipeline\programfiles\video\DJV\deploy.py')
		return True

def copy_to_clipboard(what, jobs):
	LOG.info('%s: %s' % (what, ', '.join([job['code'] for job in jobs])))

	data = []
	for job in jobs:
		text = job[what]
		if what=='OutDir':
			text = os.path.normpath(text)
			if os.name=='nt' and text[0]=='\\' and text[1]!='\\':
				text = '\\'+text
		if text not in data:
			data.append(text)

	if what in ('_id', 'shotname'):
		separator = ', '
	else:
		separator = '\n'
	text = separator.join(data)

	clipboard = QtGui.QApplication.clipboard()
	clipboard.setText(text)

def deadline_command(operation, jobs, all_jobs, widget):
	"""
	Call a method on an instance of Deadline.Jobs.Jobs

	* SuspendJob -  Suspend a queued, rendering, or pending job.
	* SuspendJobNonRenderingTasks - Suspends the Tasks for a Job that are not in the rendering state
	* ResumeJob
	* ResumeFailedJob
	* DeleteJob
	* RequeueJob - Requeues a Job. All rendering and completed Tasks for the Job will be requeued
	* PendJob - Place a Job with dependencies in the pending state
	* ReleasePendingJob - Releases a pending Job
	* CompleteJob - Completes a Job. All incomplete Tasks for the Job will be marked as complete
	* FailJob - Fails a Job. All incomplete Tasks for the Job will be marked as failed
	* UpdateJobSubmissionDate - Sets the Job's submission date to the current time
	"""
	LOG.info('%s: %s' % (operation, ', '.join([job['code'] for job in jobs])))

	deadjobs = query.deadline_connect().Jobs
	func = getattr(deadjobs, operation)
	results = []
	for job in jobs:
		results.append(func(job['_id']))

	from .deadjob_queries import get_jobs
	if len(jobs)==1:
		refetched_jobs = get_jobs({'_id': jobs[0]['_id']})
	else:
		refetched_jobs = get_jobs({'_id': {'$in': [j['_id'] for j in jobs]}})
	jobs_by_dead_id = {j['_id']: j for j in jobs}

	for job2 in refetched_jobs:
		job2['id'] = jobs_by_dead_id[job2['_id']]['id']

	widget.page.pageGrid._gridUpdateRows(refetched_jobs, caller='deadline_command')


