from __future__ import print_function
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
import qdead
import qdead.api.query
import qdead.qshot_util
import qshot.api as qshot_api
from qshot.projectpaths import resolve

LOG = logging.getLogger('qdead.event_handler')

def handle_event(event, job_id, shot_id=None, version_id=None, task_id=None, **swallow):
	del swallow
	LOG.info("qdead.events.handle_event('event='{event}', job_id='{job_id}',"
			 "shot_id={shot_id}, version_id={version_id}, task_id={task_id})"
			 .format(**locals()))
	tm = tm_dead = time.time()
	
	if event=='OnJobDeleted':
		job = None
	else:
		job = qdead.api.query.find_jobs(_id=job_id)[0]
		LOG.debug('Resolved Deadline job in {:.1f} seconds'.format(time.time()-tm_dead))
	
		shot_id    = shot_id    or job.Props.Ex6
		version_id = version_id or job.Props.Ex7
		task_id    = task_id    or job.Props.Ex8

	result = {}
	if not shot_id:
		result['warning'] = 'version_id has not been set on the job. Thats silly'
		#return result
		metadata = qdead.qshot_util.get_qshot_metadata(job)
		shot_id    = metadata.get('shot',    {}).get('id', '')
		version_id = metadata.get('version', {}).get('id', '')
		task_id    = metadata.get('task',    {}).get('id', '')
		
	result.update({
		'event': event,
		'job': job,
		'shot_id': shot_id,
		'version': None, 'task': None,
		'qshot_changes': {'qshot_updated': False}, 
		'version_status': None, 
		'task_status': None
	})
		
	metadata = {k: v for k, v in job['Props']['PlugInfo']}
	if metadata.get('animpublish.render') == 'False':
		LOG.warn('This batch group has no Arnold render job. Aborting status updates')
		return result
	elif 'ClothStitch' in job['Props']['Name']:
		# God, how I hate QCache some times
		from qdead.api import find_jobs
		jobs_in_batch = jobs = [j['Props']['Name']
								for j in find_jobs(batch=job['Props']['Batch'])]
		if not any(['Arnold' in x for x in jobs_in_batch]):
			LOG.warn('I dont think this batch group has any Arnold render job. Aborting status updates')
			return result
		
	#shot = qshot_api.find_one('Shot', id=shot_id)
	if version_id:
		result['version'] = qshot_api.find_one('Version', id=version_id)
	if task_id:
		result['task'] = qshot_api.find_one('Task', id=task_id)

	if result['version'] or result['task']:
		LOG.debug('Resolved version: %s' % result['version'])
		LOG.debug('Resolved task: %s' % result['task'])
		LOG.debug('Resolved stuff in {:.1f} seconds'.format(time.time()-tm))

		qshot_changes, version_status, task_status \
			= qdead.qshot_util.set_status(**result)

		result.update({
			'qshot_changes': qshot_changes,
			'version_status': version_status,
			'task_status': task_status
		})
	else:
		result['error'] = 'No version or task found. Cant do shit here'
		LOG.warn(resolve['error'])
	return result

if __name__=='__main__':
	ARGS = dict(event='OnJobSuspended', job_id='633eba76dc914e01a9bd51c7',
				shot_id=None, version_id=None, task_id=None)
	handle_event(**ARGS)