"""


## qdead.events.event_handler

Handles various events related to Deadline jobs.
If Qshot metadata has been set on the job (`shot_id`, `version_id`, `task_id`, etc),
it will set the status on the corresponding QShot entities to reflect the currrent
status of the job

Parameters:
 * `event`: The name of the event to handle.
 * `job_id`: The ID of the job related to the event.
 * `shot_id`: The ID of the shot related to the event.
 * `version_id`: The ID of the version related to the event.
 * `task_id`: The ID of the task related to the event.
 * `qstatus_version`: The version of QStatus.
 * `qstatus_host`: The host of QStatus.

Returns a dict containing the updated status of the job, shot, version, and task.

Example usage:

```python
handle_event(
    'OnJobDeleted',
    job_id='6336f131dc914e01a9bcf65a',
    qstatus_host='STASJON109',
    qstatus_version='1.0.2x3',
    shot_id='53771',
    task_id='272502',
    version_id='233774'
)
```
"""

# 'OnJobDeleted': If this event is triggered, the function does not attempt to find the
# job related to the event. It sets job to None and skips the job retrieval and logging process.
# The function then proceeds to handle the event without job-related data.
#
# 'OnJobSuspended' (or any other event type not equal to 'OnJobDeleted'): If
# this event is triggered, the function attempts to find the job related to
# the event. If the job is found, it retrieves the job data and logs the
# time taken to resolve the job. It then proceeds to handle the event with
# the retrieved job data.
#
# Generally, stuff works something like this:
#
# * It first extracts metadata from the job's properties. This should already have
# been set by `qshot_util.set_qshot_metadata`
#
# * If the 'animpublish.render' property in the metadata is 'False', it logs a
# warning message and returns the current result without making any changes.
#
# * If the job's name contains 'ClothStitch' or 'GroomStitch', it checks if
# there's an 'Arnold' job in the same batch. If not, it logs a warning
# message and returns the current result without making any changes.
#
# * It skips jobs whose type is 'qshot', since we don't track status on those
#
# * If a Qshot Version and/or Task id is defined on the job, it attempts to find the corresponding Qshot entities.
# WHen succesful, it calls the `set_status` function with
# the current job status, which will update the status on the task/version.


import os, sys, time
import logging
import datetime as dt

# gonna deal with this later...
if 'qshot' not in __file__ and r'\\qfile02\repository\custom\qdead' not in sys.path:
	sys.path.insert(1, r'\\qfile02\repository\custom\qdead')
	sys.path.insert(2, r'\\storage\pipeline\pipeline\qscripts\qdebug\qdebug-dev')
	sys.path.insert(3, r'\\storage\pipeline\pipeline\\qscripts\qdeadline\qdeadline-master')
	sys.path.insert(4, r'C:\qvisten_pipeline\qshot\qshot-master')

import qshot.api as qshot_api
if 'qshot' in __file__:
	from qshot.lib import qdead
	from qshot.lib.qdead.api import query as qdead_query
	from qshot.lib.qdead import qshot_util
else:
	import qdead
	from qdead.api import query as qdead_query
	from qdead import qshot_util

import qshot.api as qshot_api

LOG = logging.getLogger('qdead.event_handler')

# {"job_id": "634d5804cf4d4b01b3c703df", "task_id": "265705",
# "version_id": "214455", "debug": true,
#"event": "OnJobResumed", "shot_id": "50486"}
def handle_event(event, job_id=None, shot_id=None, version_id=None, task_id=None,
				 qstatus_version='', qstatus_host='', **swallow):
	for x in ('id', '_id'):
		if not job_id and x in swallow:
			LOG.error('Seems this has been called with %s argument instead of job_id' % x)
			job_id = swallow[x]
	del swallow

	LOG.info("qdead.events.handle_event('event='{event}', job_id='{job_id}',"
			 "shot_id={shot_id}, version_id={version_id}, task_id={task_id})"
			 "qstatus_version='{qstatus_version}', qstatus_host='{qstatus_host}')"
			 .format(**locals()))
	tm = tm_dead = time.time()

	if event=='OnJobDeleted':
		job = None
	else:
		job = qdead_query.find_jobs(_id=job_id)
		if job:
			job = job[0]
		else:
			raise RuntimeError('Job not found: %s' % job_id)
		LOG.debug('Resolved Deadline job in {:.1f} seconds'.format(time.time()-tm_dead))

		shot_id    = shot_id    or job.Props.Ex6
		version_id = version_id or job.Props.Ex7
		task_id    = task_id    or job.Props.Ex8

	result = {}
	if not shot_id:
		result['warning'] = 'version_id has not been set on the job. Thats silly'
		#return result
		metadata = qdead.qshot_util.get_qshot_metadata(job) or {}
		shot_id    = metadata.get('shot',    {}).get('id', '')
		task_id    = metadata.get('task',    {}).get('id', '')
		version_id = metadata.get('version', {}).get('id', '')

	result.update({
		'event': event,
		'job': job,
		'shot_id': shot_id,
		'version': None, 'task': None,
		'qshot_changes': {'qshot_updated': False},
		'version_status': None,
		'task_status': None,
		'qstatus_version': qstatus_version,
		'qstatus_host': qstatus_host
	})

	metadata = {k: v for k, v in job['Props']['PlugInfo']}
	if metadata.get('animpublish.render') == 'False':
		LOG.warn('This batch group has no Arnold render job. Aborting status updates')
		return result

	elif any([x in job['Props']['Name'] for x in ('ClothStitch', 'GroomStitch')]):
		# God, how I hate QCache some times
		from qdead.api import find_jobs
		jobs_in_batch = jobs = [j['Props']['Name']
								for j in find_jobs(batch=job['Props']['Batch'])]
		if not any(['Arnold' in x for x in jobs_in_batch]):
			LOG.warn('I dont think this batch group has any Arnold render job. Aborting status updates')
			return result

	if job['Plug'].lower()=='qshot':
		LOG.warn('This is a QShot job, so flat out ignoring it. Aborting status updates')
		return result

	# -------------------------------------------------------------------------

	#shot = qshot_api.find_one('Shot', id=shot_id)
	if version_id:
		result['version'] = qshot_api.find_one('Version', id=version_id)
	if task_id:
		result['task'] = qshot_api.find_one('Task', id=task_id)

	if result['version'] or result['task']:
		LOG.debug('Resolved version: %s' % result['version'])
		LOG.debug('Resolved task: %s' % result['task'])
		LOG.debug('Resolved stuff in {:.1f} seconds'.format(time.time()-tm))

		qshot_changes, version_status, task_status = qshot_util.set_status(**result)

		result.update({
			'qshot_changes': qshot_changes,
			'version_status': version_status,
			'task_status': task_status
		})
	else:
		result['error'] = 'No version or task found. Cant do shit here'
		LOG.warn(result['error'])
	return result

if __name__=='__main__':
	ARGS = dict(
		event='OnJobSuspended',
		job_id='634d3608dc914e01a9be3e05',
		qstatus_host='Ansjos109',
		qstatus_version='666',
		shot_id=None, version_id=None, task_id=None,)
	ARGS = {'event': 'pre_task_script', 'id': u'634dda81dc914e01a9be5006'}
	#ARGS = {"qstatus_host": "STASJON109", "job_id": "634dda5fdc914e01a9be4f3a", "task_id": "", "qstatus_version": "1.0.2x2", "event": "OnJobFailed", "version_id": "", "shot_id": "50786"}
	#ARGS = {'event': 'OnJobDeleted',
	#		'job_id': '634dda4cdc914e01a9be4ec4',
	#		'shot_id': '49464',
	#		'task_id': '243408',
	#		'version_id': ''}
	handle_event(**{'event': 'OnJobDeleted',
					'job_id': '6336f131dc914e01a9bcf65a',
					'qstatus_host': 'STASJON109',
					'qstatus_version': '1.0.2x3',
					'shot_id': '53771',
					'task_id': '272502',
					'version_id': '233774'})