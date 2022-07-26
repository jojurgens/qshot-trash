"""
Extract the *machine utilization* and *total peak* entries from Arnold logs.
This is insanely slow and should not be useed except on job that are missing
proper Job Highlights in teh Qube db.
"""
from __future__ import print_function
from qshot.qsix import map2

QUBE_JOBFOLDER = r'\\qlib.qvisten.no\qb_logs\job\%s000\%s'

def extract_from_arnold_logs(cached_jobs=None, ids=None, start_at=None, force_ids=False):
	if cached_jobs:
		jobs = cached_jobs
	else:
		if force_ids:
			querystr = ("SELECT id, name, dirty, status, peak FROM renderjob"
			            " WHERE id IN (%s)") % ','.join(map2(str, force_ids))
		else:
			querystr = ("SELECT id, name, dirty, status, peak FROM renderjob"
			            " WHERE name LIKE '%arnold%' "
			            " AND dirty=1 AND id>90000")
			# 3.0 beta 30: AND arnold_log=0
			if ids:
				querystr += " AND id IN (%s)" % ','.join(map2(str, ids))

		jobs = sqh.execute(querystr)

	#print 'extract_from_arnold_logs - Found %i dirty jobs' % len(jobs)
	#for j in jobs:
	#	print 'arnold: status:{status}, peak:{peak}, job:{id}/{name}'.format(**j)

	for i, job in enumerate(jobs):
		tm = time.time()
		id = job['id'] = job.pop('id')

		jobfolder = Path(QUBE_JOBFOLDER % (str(job['id'])[:3], job['id']))
		if jobfolder.exists():
			logs = Path(jobfolder).files('*.out')
			if not logs:
				statement = ("UPDATE renderjob SET peak=-3, cpu_use=-3, arnold_log=-3, dirty=0"
				             " WHERE id={id} ").format(**job)
				sqh.execute(statement)
			peaks = []
			cpu_use = []

			for log in logs:
				_arnold_log_read(log, peaks, cpu_use)

			if not peaks and not cpu_use:
				if job['status'] in ('killed','failed'):
					job['peak'] = -2
					job['peaks_all'] = []
					job['cpu_use'] = -2
					job['cpu_use_all'] = []
				else:
					job
					continue

			if peaks:
				job['peak'] = int(max(peaks))
				job['peaks_all'] = peaks

			if cpu_use:
				job['cpu_use'] = int(max(cpu_use))
				job['cpu_use_all'] = cpu_use

			Path(jobfolder, 'qshot.pcl').write(job, pickle=True)
			statement = ("UPDATE renderjob SET peak={peak}, cpu_use={cpu_use}, arnold_log=1, dirty=0 WHERE id={id}".format(**job))
			print('\n%i of %i - %s sec' % (i+1, len(jobs), round(time.time()-tm, 3)))
			print('   status:{status}, peak:{peak}, name:{name}'.format(**job))
			print('  ',jobfolder)
			print('  ',statement)
			sqh.execute(statement)

		elif job['dirty']:
			statement = "UPDATE renderjob SET dirty=0, arnold_log=-2 WHERE id={id}".format(**job)
			sqh.execute(statement)
		else:
			continue

	#print 'extract_from_arnold_logs - Updated %i jobs' % len(jobs)


def _arnold_log_read(log, peaks, cpu_use):
	for line in log.lines():
		# I'm sure i should use a regex for this. But I'm just
		# too stupid to know how to use regex.
		if 'total peak' in line and not 'INFO: scanning logs' in line:
			peak = line.split('total peak')[1].strip()
			peaks.append(int(float(peak)))
		if '% machine utilization)' in line:
			use = line.split('(')[-1].strip().split('%')[0]
			use = float(use)
			if use>1:
				cpu_use.append(float(use))