from __future__ import print_function
import os
import uuid
from qshot import Path, Path as Qpath
from qshot.lib import qpath
from qshot.qt import QtGui, QtCore, Qt
from qshot.lib.qdead.api import query
from qshot.qsix import map2

_RVPUSH_TAG = str(uuid.uuid1()).replace('-', '')

def _cleanup_outdir(job):
	outdirs = job['OutDir'].split(',')
	outdirs2 = []
	for p in outdirs:
		if os.name=='nt':
			if p[0] in ('/', '\\') and p[1] not in ('/', '\\'):
				p = '/' + p
		outdirs2.append(p)
	return map2(Qpath, outdirs2)

def open_dir(what, jobs, widget=None):
	if isinstance(jobs, dict):
		job = jobs
	else:
		job = jobs[0]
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

def play_deadline_job(jobs, all_jobs, widget):
	playback_paths = []
	handled_batches = []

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

		outdir = _cleanup_outdir(job)[0]

		for filetype in ('.jpg', '.png', '.exr', '.tif', '.tiff'):
			outfile = [p for p in job['OutFile'].split(',') if filetype in p.lower()]
			if outfile:
				break

		# Can't always use the job's outfile value here, as it is missing on
		# some job types, and flat out wrong on others. Cache jobs, for example,
		# specify jpg as the output type, while the output is actually png!
		from qshot.apps.scan_versions import find_versions
		fileversions, files = find_versions.find_filesystem_versions(job['step'], outdir)
		if fileversions:
			for filetype in ('jpg', 'png', 'exr', 'tif', 'tiff'):
				if filetype in fileversions[0].filetypes:
					# fixme: Smarter way of doing this on FileSystemVersion object itself
					# That code is ery very old,m so will deal with it later...
					path_full = Qpath(fileversions[0].path_full)
					path = Qpath(path_full.parent, path_full.stem + '.' + filetype)
					break
		playback_paths.append(path)
		handled_batches.append(batch)

	#command = r'C:\qvisten_pipeline\programfiles\rv\bin\rvpush.exe -tag %s set %s' % (_RVPUSH_TAG, path)
	command = r'C:\qvisten_pipeline\programfiles\rv\bin\rv.exe "%s"' % '" "'.join(playback_paths)
	import subprocess
	subprocess.Popen(command)

def copy_to_clipboard(what, jobs):
	if what in ('name', 'id'):
		separator = ' ' if what=='_id' else '\n'
		values = [x[what] for x in jobs]
		text = separator.join(map2(str, values))
	else:
		data = []
		for job in jobs:
			text = job[what]
			if what=='OutDir':
				text = os.path.normpath(text)
				if os.name=='nt' and text[0]=='\\' and text[1]!='\\':
					text = '\\'+text
			data.append(text)
		text = '\n'.join(data)
	clipboard = QtGui.QApplication.clipboard()
	clipboard.setText(text)

def deadline_command(operation, jobs, all_jobs, widget):
	dead = query.deadline_connect()
	deadjobs = query.deadline_connect().Jobs
	func = getattr(deadjobs, operation)
	results = []
	for job in jobs:
		results.append(func(job['_id']))
	results
	#query.find_jobs({'_id': job['_id'], })
	from .deadtask_queries import get_jobs
	if len(jobs)==1:
		refetched_jobs = get_jobs({'_id': jobs[0]['_id']})
	else:
		refetched_jobs = get_jobs({'_id': {'$in': [j['_id'] for j in jobs]}})
	jobs_by_dead_id = {j['_id']: j for j in jobs}

	for job2 in refetched_jobs:
		job2['id'] = jobs_by_dead_id[job2['_id']]['id']

	widget.page.pageGrid._gridUpdateRows(refetched_jobs, caller='deadline_command')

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
