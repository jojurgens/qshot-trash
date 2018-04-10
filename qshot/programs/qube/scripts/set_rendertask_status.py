import datetime as dt

syncpoint = dt.datetime.strptime('2018-04-10 00:00:01', '%Y-%m-%d %H:%M:%S')


#renderjobs, taskdict = get_data(syncpoint)
##test_render = {}
##for key, jobs in renderjobs.items():
##	for i, job in enumerate(jobs):
##		jobs[i] = dict((k, job[k]) for k in ('id','name','status','timecomplete'))

TESTDATA = {
    'render': {
        (1, 'render'): [{'id': 1001, 'status': 'complete', 'complete': 10}],
        (2, 'render'): [{'id': 1002, 'status': 'pending',  'complete': 0}],
        (3, 'render'): [{'id': 1003, 'status': 'pending',  'complete': 5}],
    },
    'tasks': {
        (1, 'render'): {'id': 101, 'code': 't1', 'status': 'running'},
        (2, 'render'): {'id': 102, 'code': 't2', 'status': 'view'},
        (3, 'render'): {'id': 103, 'code': 't3', 'status': 'wtg'},
    },
}
renderjobs, taskdict = TESTDATA['render'], TESTDATA['tasks']


class SetRenderStatus(object):
	def __init__(self, syncpoint, renderjobs=None, taskdict=None):
		self._syncpoint = syncpoint
		if renderjobs:
			self.renderjobs, self.taskdict = renderjobs, taskdict
		else:
			self.renderjobs, self.taskdict = self.get_data(syncpoint)

	def get_data(self, syncpoint):
		from qshot.api import db, find
		import qshot.programs.qube.qube_cache as qube_cache
		import qshot.programs.qube.qube_db as qdb

		## We don't have lastUpdated on Renderjob table, so need to query qube for now
		##SYNCPOINT = dt.datetime.strptime('2018-04-08 00:00:01', '%Y-%m-%d %H:%M:%S')
		##qbjobs = qdb.jobquery_wait_retry(basicFields=['id'], updatedAfter=SYNCPOINT)
		##
		##job_ids = ','.join(map(str, [x['id'] for x in qbjobs]))

		renderjobs_querystr = ("SELECT * FROM renderjob"
			                   " WHERE (timestart > '{0}'"
			                   "    OR timesubmit > '{0}'"
			                   "    OR timecomplete > '{0}')"
			                   " AND rendertype LIKE 'render%%'"
			                   " ORDER BY id").format(syncpoint)
		renderjobs = db.execute(renderjobs_querystr)
		##for j in renderjobs:
		##	for k, v in j.items():
		##		if isinstance(v, long):
		##			j[k] = int(v)
		shot_ids = [x['shot_id'] for x in renderjobs]

		shots = find('Shot', id=shot_ids)
		tasks = shots.fetch_tasks(step=['preview','render'])
		taskdict = tasks.to_dict2(('shot_id','step'))

		renderjobs2 = {}
		for job in renderjobs:
			key = ((job['shot_id'], 'preview')
				   if 'preview' in job['rendertype']
				   else (job['shot_id'], 'render'))
			renderjobs2.setdefault(key, [])
			renderjobs2[key].append(job)
		return renderjobs2, taskdict


	def update_task(self, value, task, jobs, dry_run=False):
		self.result.append([task, jobs, value])
		print 'set %s = %s > %s - jobs: %s' % (str(task['code']).ljust(22), task['status'],
		                                       value, [x['status'] for x in jobs])
		if not dry_run:
			self

	def main(self, dry_run=False):
		renderjobs, taskdict
		for key, task in taskdict.items():
			### find matching task
			##key = ((job['shot_id'], 'preview')
			##       if 'preview' in job['rendertype'] else (job['shot_id'], 'render'))
			##task = taskdict.get(key)

			jobs = renderjobs.get(key)
			if jobs:
				by_status = dict((j['status'],[]) for j in jobs)
				for j in jobs:
					by_status[j['status']].append(j)

				#running = [j for j in jobs if j['status']=='running']
				#pending = [j for j in jobs if j['status'] in ('blocked', 'pending')]
				#complete = [j for j in jobs if j['status'] == 'complete']
				del j, key

				if by_status.get('running'):
					# running
					update_task('run', task, by_status['running'], dry_run)
				elif by_status.get('pending'):
					if any([j['complete'] for j in by_status['pending']]):
						# pending > started
						update_task('started', task, by_status['pending'], dry_run)
					else:
						# pending
						update_task('pending', task, by_status['pending'])
				elif by_status.get('complete'):
					# complete > view
					# ['wtg', 'rdy', 'urg', 'ip', 'smhld', 'view', 'rev', 'apr', 'rej', 'tchk', 'tfix', 'fin', 'omt']
					if task['status'] in ['wtg', 'rdy', 'pend', 'started', 'run']:
						update_task('view', task, by_status['complete'], dry_run)
				else:
					update_task('fuck', task, jobs, dry_run)
				#elif task.status in ('pend')


renderjobs
shot_ids
