from __future__ import print_function
import os, sys, time
import datetime as dt
from qshot.qsix import map2

if __name__=='__main__':
	import imp
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

from qshot import Path, api
import qshot.sql.helpers as sqh
from qshot.sql.session import SESSION
import qshot.programs.qube._qb as qb
import qshot.programs.qube.qube_db as qdb

DRY_RUN = False

COMPLETE, WAITING, RUNNING, FUCKED = 'complete', 'waiting', 'running', 'fucked'
def check_deleted(dry_run=DRY_RUN):
	"""Set status_override to 'deleted' on cache records that can no longer be found by Qube's api"""
	tm = time.time()
	for project in api._fnd('Project', status='Active'):
		if project.code=='knutsen2':
			continue
		querystr = ("SELECT id, name, status, waiting, running, fucked, complete, timesubmit FROM renderjob"
		            " WHERE status_override='' AND status IN ('blocked', 'pending', 'running')"
		            " AND id>400000 AND name LIKE '%{}%' ORDER BY id").format(project.code)
		jobs = sqh._sq_exe(querystr)
		print('%s: %i jobs' % (project.code, len(jobs)))
		if not jobs:
			continue
		date_columns = ('timesubmit', 'timestart', 'timecomplete')
		existing_jobs = qdb.execute_query('SELECT id FROM qube.job WHERE id IN (%s)'
									  % ','.join(map2(str, [j['id'] for j in jobs])))
		existing_jobs = [x[0] for x in existing_jobs]

		for i, job in enumerate(jobs):
			if job['id'] in existing_jobs:
				continue
			qjob = qdb.execute_query('SELECT id, name, status FROM qube.job WHERE id=%i' % job['id'])
			if not qjob:
				#print('%s: %i of %i - %s (%i)' % (project.code, i+1, len(jobs), job['name'], job['id']))
				if 'qshot' in job['name']:
					statement = "UPDATE renderjob SET status_override='deleted' WHERE id=%i" % job['id']
				elif job[COMPLETE] and not any([job[WAITING], job[RUNNING], job[FUCKED]]):
					statement = "UPDATE renderjob SET status_override='complete' WHERE id=%i" % job['id']
				elif job[WAITING] and not any([job[COMPLETE], job[RUNNING], job[FUCKED]]):
					statement = "UPDATE renderjob SET status_override='deleted' WHERE id=%i" % job['id']
				elif not job[COMPLETE] and job[FUCKED]:
					statement = "UPDATE renderjob SET status_override='killed' WHERE id=%i" % job['id']
				elif not job[COMPLETE]:
					statement = "UPDATE renderjob SET status_override='deleted' WHERE id=%i" % job['id']
				else: # fixme:maybe set to aborted or something if some frames are completed
					##print '{waiting} {running} {fucked} {complete} - {name}'.format(**job)
					statement = "UPDATE renderjob SET status_override='deleted' WHERE id=%i" % job['id']

				if 'qshot' not in job['name']:
					print('{statement} /* {time} - {num} of {count} - {name} - old status: {old_status} */ '
					   .format(time=round(time.time()-tm, 3),
					           statement = statement,
					           num = i+1,
					           count = len(jobs),
					           name = job['name'],
					           old_status = job['status']))
				if not dry_run:
					sqh._sq_exe(statement)

			if i % 500 == 0:
				print('/*{time} - id: {id} ({num} of {count}) */ '
					   .format(time=round(time.time()-tm, 3),
					           id = job['id'],
					           num = i+1,
					           count = len(jobs)))
				if not dry_run:
					SESSION.commit()
	print('Done')

if __name__=='__main__':
	check_deleted()