from __future__ import absolute_import
from qshot.qsix import map2
__all__ = ['set_status']

import os
import datetime as dt
import qshot
from qshot import api as qsapi
import qshot.sql.model
from qshot.qsix import basestring, long

if 'qshot' in __file__:
	from qshot.lib import qdead
	from qshot.lib.qdead import EXTRA_INFO_COLUMNS, EXTRA_INFO_NAMES
	from qshot.lib.qdead.api import query as dlapi
else:
	import qdead
	from qdead import EXTRA_INFO_COLUMNS, EXTRA_INFO_NAMES
	from qdead.api import query as dlapi

import logging
LOG = logging.getLogger('qdead.set_status')

class qshot_statuses:
	WAITING   = 'wtg'
	TECHFIX   = 'tfix'
	TECHCHECK = 'tchk'
	PENDING   = 'pend'
	STARTED   = 'started'
	RUNNING   = 'run'
	VIEW      = 'view'

class dead_statusnames:
	ACTIVE    = 'active' # default Deadline status - covers both Queued and Rendering
	QUEUED    = 'queued' # We get this by checking the hagaga
	RUNNING   = 'running'
	SUSPENDED = 'suspended'
	COMPLETE  = 'complete'
	FAILED    = 'failed'
	PENDING   = 'pending'


class dead_statusnumbers:
	_1 = dead_statusnames.ACTIVE # may be queued
	_2 = dead_statusnames.SUSPENDED
	_3 = dead_statusnames.COMPLETE
	_4 = dead_statusnames.FAILED
	_5 = dead_statusnames.COMPLETE # task complete, apperarently
	_6 = dead_statusnames.PENDING

	active    = 1
	suspended = 2
	complete  = 3
	failed    = 4
	pending   = 6

	@classmethod
	def get(cls, value):
		return getattr(cls, '_%s' % value, str(value))


def set_status(event, job, shot_id, version, task, update_qshot=True,
			   qstatus_version='', qstatus_host='', **swallow):
	from qdead import LOG_MESSAGES # importing this here ensures that it's included in RollBar errror reports
	if isinstance(version, (int, long, dict)):
		version = _resolve('Version', version)
		task    = _resolve('Task', task)
		LOG.debug('Resolved version: %s' % version)
		LOG.debug('Resolved task:    %s' % task)

	LOG.info("qdead.status.set_status('{event}', '{jobstr}', {shot_id}, {v}, {t}, )"
			 .format(v = version['id'] if version else None,
					 t = task['id'] if version else None,
					 jobstr = job['_id'] if job else '<no job>',
					 **locals()))

	if event=='OnJobDeleted':
		version_status, task_status = _handle_deleted_job(shot_id, version, task)
		update_qshot = False
	else:
		version_status, task_status = _decide_current_statuses(event, job, shot_id)

	if version_status == task_status == 'NO CHANGES':
		update_qshot = False

	qshot_changes = {}
	if task:
		qshot_changes['task'] = {
	        'old_value': task['status'],
	        'new_value': task_status,
	    }
	if version:
		qshot_changes['version'] = {
	        'old_value': version['status'],
	        'new_value': version_status,
	    }

	commit = False
	if update_qshot:
		os.environ['DONT_SET_USER'] = '1'
		if task['status'] != task_status and task_status != 'NO CHANGES':
			LOG.info("Update task {task[code]}/{task[id]} -"
					 " '{task[status]}' > '{task_status}'"
					 .format(**locals()))
			task.setattr('status', task_status)
			comment = ("{event}: Set to '{task_status}' by QDead {qdead}/QStatus"
					   " {qstatus_version} on '{qstatus_host}' - job {id}/{name}"
					   .format(qdead=qdead.__version__,
							   id = job['_id'],
							   name = job['Props']['Name'],
							   batch = job['Props']['Batch'],
							   **locals()))
			task.setattr('comment', comment)
			task.setattr('updated_at', dt.datetime.now())
			task.setattr('updated_by_str', 'QStatus')
			commit = True

		if version and version['status'] != version_status and version_status != 'NO CHANGES':
			LOG.info("Update version {version[code]}/{version[id]} -"
					 " '{version[status]}' > '{version_status}'"
					 .format(**locals()))
			version.setattr('status', version_status)
			commit = True

		if commit:
			task.commit() # commit API entity, not just SQl model!
			qshot.sql.model.commit()
		qshot_changes['qshot_updated'] = commit

		try:
			os.environ._data.pop('DONT_SET_USER', None) # py3
		except AttributeError:
			os.environ.data.pop('DONT_SET_USER', None) # py2

	else:
		qshot_changes['qshot_updated'] = False

	return qshot_changes, version_status, task_status


def _decide_current_statuses(event, job, shot_id):
	from qdead import LOG_MESSAGES # importing this here ensures that it's included in RollBar errror reports

	job     = _resolve('Job', job)
	LOG.debug('Handling event %s on job %s/%s'
			  % (event, job['_id'], job['Props']['Name']))
	dnames = dead_statusnames

	batch_statuses = _batch_statuses(job)
	all_shotjobs = _get_all_shotjobs(shot_id, job)
	all_statuses = map2(job_status, all_shotjobs)

	if event=='OnJobFailed' \
	   or dnames.FAILED in batch_statuses:
		if all([st in (dnames.COMPLETE,
					   dnames.FAILED) for st in batch_statuses]):
			# Set to TechFix (red icon) when current job has failed and all other
			# jobs are done or have failed
			LOG.info('All jobs in batch have completed or failed; set status to %s'
					 % qshot_statuses.TECHFIX)
			version_status = task_status = qshot_statuses.TECHFIX
		else:
			LOG.info('Some jobs in batch have failed; set status to %s'
					 % qshot_statuses.TECHCHECK)
			version_status = task_status = qshot_statuses.TECHCHECK

	elif event=='pre_task_script':
		version_status = task_status = qshot_statuses.RUNNING
		LOG.info('%s: version/task status: %s' % (event, version_status))

	elif event=='post_task_script':
		LOG.debug('post_task_script: Not gonna do anything here')
		version_status = task_status = False, False

	elif event in ('OnJobSubmitted', 'OnJobStarted', 'OnJobRequeued',
	               'OnJobReleased', 'OnJobPended', 'OnJobResumed',
	               'OnJobSuspended', 'pre_job_script',
				   'post_job_script', 'OnJobFinished'):
		# For any event that means the job hasn't failed and isn't running right
		# this moment, we'll simply set the Version status to Pending IF nothing
		# else in the batch group is running - or to View if event is...
		if dnames.RUNNING in batch_statuses:
			# Other jobs running, so set Qshot status to Run
			LOG.info("%s - Other jobs in this batch group are still running,"
                     " setting version and task to 'Run'" % event)
			version_status = task_status = qshot_statuses.RUNNING

		else:
			# Nothing running that belongs to this version, so set it to Pending
			LOG.info('%s - No other jobs running, so set version to Pending' % event)
			version_status = 'pend'

			# Even though this batch group is pending - which means the
			# corresponding version should be set to pending, there may be OTHER
			# batches for the same shot. So we check for those before deciding
			# which task tatus to set
			if dnames.RUNNING in all_statuses:
				LOG.info('%s - Other jobs for this shot running,'
						 ' so set task to Running' % event)
				task_status = qshot_statuses.RUNNING
			else:
				LOG.info('%s - No other jobs running, so set task to Pending' % event)
				task_status = qshot_statuses.PENDING

		if event=='OnJobFinished' and batch_statuses in ([], [dnames.COMPLETE]):
			# This needs more work - when are we gonna set task to View...
			version_status = qshot_statuses.VIEW

	elif event in ('OnJobDeleted', ):
		LOG.error('Shouldnt have made it here')
		version_status = task_status = 'NO CHANGES'

	else:
		LOG.error('Shouldnt have made it here')
		version_status = task_status = 'NO CHANGES'

	return version_status, task_status

def _handle_deleted_job(shot_id, version, task):
	LOG.debug("_handle_deleted_job('%s', '%s', '%s')"
			 % (shot_id, version, task))

	# Look for other jobs with same version_id
	version_id_column = 'Props.Ex' + EXTRA_INFO_COLUMNS['version_id']
	version_jobs = dlapi.find_jobs({version_id_column: str(version['id'])})
	if version_jobs:
		LOG.info('Found %i other job%s for given version - do nothing (%s)'
				  % (len(version_jobs),
					 's' if len(version_jobs)>1 else '',
					 #', '.join(['%s/%s' % (j._id, j.Name) for j in version_jobs])
					 ', '.join([j._id for j in version_jobs])))
		version_status = task_status = 'NO CHANGES'
	else:
		if version.status in ('pend', 'started', 'run'):
			LOG.info('No jobs for current version exist. Version status is %s, so clearing it')
			version_status = 'CLEAR'
			# To set task status correctly, we'll need to see if there are other RUNNING jobs for
			# the same shot. We'll ignore any none-running jobs, as they may be
			# old and abandoned.
			task_status = 'CLEAR'
		else:
			task_status = 'NO CHANGES'

	return version_status, task_status

def job_status(job):
	statusnames = dead_statusnames
	value = job['Stat']
	status_str = dead_statusnumbers.get(value)

	if status_str==statusnames.ACTIVE:
		# The Active status may mean two different things:
		# - job is queued (white text in monitor)
		# - job is running (green text in the monitor)
		if job['RenderingChunks']:
			LOG.debug('RenderingChunks: %i' % job['RenderingChunks'])
			status_str = statusnames.RUNNING
		else:
			status_str = statusnames.QUEUED
			LOG.debug("Status %s on job %s/'%s'"
					  % (status_str, job['_id'], job['Props']['Name']))
	return status_str

def _batch_statuses(job):
	# Find all jobs belonging to the same batch group as given job, and get their statuses
	if not job['Props']['Batch']:
		LOG.debug('Job doesnt belong to a batch group')
		return []#job_status(job)]

	jobs = [j for j in dlapi.find_jobs(batch=job['Props']['Batch'])
			if j['_id'] != job['_id']]

	LOG.debug("Found %i jobs in batch '%s'"
			  % (len(jobs), job['Props']['Batch']))

	# Leave out the current job, in case its status hasn't changed in db yet
	# (not sure what the order is)
	statuses = [job_status(j) for j in jobs if j['_id'] != job['_id']]
	statuses2 = sorted(set(statuses))
	return statuses2

def _get_all_shotjobs(shot_id, current_job):
	"""Get all jobs that have given shot_id"""
	# Find all job with given shot_id stored as an ExtraInfo value on the job
	# Note: on the Deadline job object, this is called JobExtraInfo0 etc,
	# while in MongoDb, it's Ex0 etc. You may find it incredibly annoying
	# that database columns are named differently from the Deadline job
	# object and the submit`` arguments, but just imagine how many tens of
	# thousands of dollars we save every year by not having to store those
	# extra bytes

	# We need to query MongoDb directly here, since Deadline'a api has no
	# filtering apart from _id and active jobs. Seriously!
	shot_id_column = 'Props.Ex' + EXTRA_INFO_COLUMNS['shot_id']
	filters = {
		shot_id_column: str(shot_id),
		'_id': {'$ne': current_job['_id']}
	}
	jobs = dlapi.find_jobs(filters)#, {'_id': 1, 'Props.Batch': 1, 'Props.Name': 1})

	# Now that we have the jobs that shot_id has been set on, we still need to
	# get the OTHER jobs the various batch groups that the jobs belong to.
	# This is because not all Qvisten Deadline jobs have shot_id set - this is
	# only done on jobs where OutputDir has been specified. So on Cache jobs,
	# for example, this is missing from DynamicJob. Should fix all of them
	# perhaps, but might as well do it this way and not have to mess with QCache
	batches = list(set([j['Props']['Batch'] for j in jobs]))

	filters2 = {
		'Props.Batch': {'$in': batches},
		'_id': {'$ne': current_job['_id']}
	}
	all_jobs = dlapi.find_jobs(filters2)
	return all_jobs

def _resolve(entity_type, arg):
	if entity_type.lower()=='job' and isinstance(arg, basestring):
		#from qdead.api.query import find_jobs
		#return find_jobs(_id=arg, as_dict=False)[0]
		conn = qdead.deadline_connect()
		return conn.Jobs.GetJob(id=arg)
	elif isinstance(arg, (long, int)):
		return qsapi.find_one(entity_type, arg)
	else:
		return arg

if __name__=='__main__':
	from qshot.api import resolve
	_handle_deleted_job('53065',
	                    resolve('Version', 214462),
	                    resolve('Task', 266226))