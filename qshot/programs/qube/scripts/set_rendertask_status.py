import datetime as dt



QS_VIEW = 'view'
QS_PEND = 'pend'
QS_START= 'started'
QS_RUN = 'run'

QB_RUN = 'running'
QB_PEND = 'pending'
QB_COMPL = 'complete'

MAX_SYNCPOINT_OFFSET = 600

class SetRenderStatus(object):
	"""
	Some kind'a system for setting status on render tasks in Qshot so that they
	match Qube status for any render belonging to a shot.
	Don't remember quite how it works. not in use on Sabeltann yet."""
	def __init__(self, syncpoint, renderjobs=None, taskdict=None):
		self.syncpoint = syncpoint
		self.result = []
		if renderjobs:
			self.renderjobs, self.taskdict = renderjobs, taskdict
		else:
			self.renderjobs, self.taskdict = self.get_data(syncpoint)

	def main(self, dry_run=False):
		renderjobs, taskdict = self.renderjobs, self.taskdict
		for key in sorted(taskdict.keys()):
			task = taskdict[key]

			jobs = renderjobs.get(key)
			if jobs:
				by_status = dict((j['status'],[]) for j in jobs)
				for j in jobs:
					by_status[j['status']].append(j)
				del j, key

				if by_status.get(QB_RUN):
					# running
					self.update_task(QS_RUN, task, by_status[QB_RUN],
					                 dry_run=dry_run, hello=1)
				elif by_status.get(QB_PEND):
					if any([j.get(QB_COMPL) for j in by_status[QB_PEND]]):
						# pending > started
						self.update_task(QS_START, task, by_status[QB_PEND],
						                 dry_run=dry_run, hello=2)
					else:
						# pending
						self.update_task(QS_PEND, task, by_status[QB_PEND],
						                 dry_run=dry_run, hello=3)
				elif by_status.get(QB_COMPL):
					# complete > view
					# ['wtg', 'rdy', 'urg', 'ip', 'smhld', QS_VIEW, 'rev', 'apr', 'rej', 'tchk', 'tfix', 'fin', 'omt']
					if task['status'] in [QS_PEND, QS_START, QS_RUN]:
						ok = False
						for j in by_status[QB_COMPL]:
							if j['timecomplete'] > self.syncpoint:
								# Jobs have completed since last syncpoint.
								# Unless it's been too long since the last sync,
								# we will set the task status to View
								offset = (j['timecomplete'] - self.syncpoint)
								if offset <= dt.timedelta(MAX_SYNCPOINT_OFFSET):
									ok = True
						if ok:
							self.update_task(QS_VIEW, task, by_status[QB_COMPL],
							                 dry_run=dry_run, hello=4)
						else:
							# Been to long, and we can't know for sure whether
							# the job was completed, failed or deleted.
							# Just remove any pend/started/run status if that's
							# what's currently set
							#if task['status'] in (QS_PEND, QS_START, QS_RUN):
							self.update_task('wtg', task, by_status[QB_COMPL],
							                 dry_run=dry_run, hello=5)
				else:
					self.update_task('fuck', task, jobs,
					                 dry_run=dry_run, hello=6)

	def get_data(self, syncpoint):
		from qshot.api import db, find
		import qshot.programs.qube.qube_cache as qube_cache
		#import qshot.programs.qube.qube_db as qdb

		renderjobs_querystr = ("SELECT * FROM renderjob"
			                   " WHERE (timestart > '{0}'"
			                   "    OR timesubmit > '{0}'"
			                   "    OR timecomplete > '{0}')"
			                   " AND rendertype LIKE 'render%%'"
			                   " ORDER BY id").format(syncpoint)
		renderjobs = db.execute(renderjobs_querystr)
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


	def update_task(self, value, task, jobs, echo=True, dry_run=False):
		self.result.append([task, jobs, value])
		ljust = max([len(t['code']) for t in self.taskdict.values()])
		if echo:
			message = ('{code}.status = {old} > {new} - jobs: {jobs})'
			           .format(code = str(task['code']).rjust(ljust+2),
			                   old = task['status'],
			                   new = value,
			                   jobs = ['{name}/{status}'.format(**x) for x in jobs]))
			print message
		if not dry_run:
			task.setattr('status', value)