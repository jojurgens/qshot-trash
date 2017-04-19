import os,sys,time
import datetime
# ------------------------------------------------------------------------------
# set sys.path
import imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot import Path
import qshot.programs.qube.qube_db as qdb
import qshot.programs.qube.qube_jobinfo as qbinfo
import qb
import qshot.sql.helpers as sqh
from qshot.sql.session import SESSION

START_AT = 161904
QUBE_JOBFOLDER = r'\\qlib\Felles\IT\qman\logs\job\%s000\%s'

def get_syncpoint():
	cache_highest = sqh.execute('SELECT id FROM renderjob ORDER BY id DESC LIMIT 1')
	cache_highest = cache_highest[0]['id'] if cache_highest else None

	qube_highest = qdb.execute_query('SELECT id FROM job ORDER BY id DESC LIMIT 1')
	qube_highest = qube_highest[0]['id'] if qube_highest else None

	return qube_highest, cache_highest

def sync_cache(ids=None):
	qube_highest, cache_highest = get_syncpoint()
	print 'sync_cache - Qube: %i, Cache: %i (%i new jobs)' \
	      % (qube_highest, cache_highest, (qube_highest-cache_highest))
	qube_jobs_query = ("SELECT `id`,`user`,`name`,`groups`,`status`,"
	                   " `timesubmit`, `timestart`, `timecomplete`, `done`"
	                   " FROM job"
	                   " WHERE id > %i") % cache_highest
	if ids:
		qube_jobs_query += " AND id IN (%s)" % ','.join(map(str, ids))
	qube_jobs = qdb.execute_query(qube_jobs_query)

	if not qube_jobs:
		return

	for job in qube_jobs:
		statement = ("insert into `renderjob` (`id`, `name`, `user`, `groups`,"
		             " `tm_timesubmit`, `tm_timestart`, `tm_timecomplete`,"
		             " `status`, `dirty`, `done`)"
		             " VALUES ({id},'{name}','{user}','{groups}',"
		             " {timesubmit}, {timestart}, {timecomplete},"
		             " '{status}', 1, {done})").format(**job)
		statement = statement.replace("'None'",'NULL').replace(' None,','NULL,')
		print statement.replace('VALUES ','\nVALUES ')+'\n'
		sqh.execute(statement) # 165726L
	SESSION.commit()

	if qube_jobs:
		print 'sync_cache done- Qube: %i, Cache: %i (%i new jobs)' \
		      % (qube_highest, cache_highest, (qube_highest-cache_highest))
	return qube_jobs



def update_jobs(ids=None, start_at=START_AT):
	tm = time.time()
	if ids:
		qube_jobs_query = ("SELECT `id`,`status`,`done` FROM job"
				           " WHERE id IN (%s)" % ','.join(map(str, ids)))
	else:
		qube_jobs_query = ("SELECT `id`,`status`,`done`,`name`"
		                  " FROM job WHERE name NOT LIKE '%qshot%'"
		                  " AND `status` != {0}").format(qdb.QUBE_STATUS['running'])
		if start_at:
			qube_jobs_query += " AND id >={0}".format(start_at)

	qube_jobs = qdb.execute_query(qube_jobs_query)
	qube_jobs = dict((x['id'],{'status':x['status'],'done':x['done']}) for x in qube_jobs)

	if ids:
		cache_jobs_query = ("SELECT `id`,`status`, `done`, `name` FROM renderjob"
				            " WHERE id IN (%s)" % ','.join(map(str, ids)))
	else:
		cache_jobs_query = ("SELECT `id`,`status`, `done`, `name` FROM renderjob"
				            " WHERE name NOT LIKE '%qshot%'")
		if start_at:
			cache_jobs_query += " AND id >={0}".format(start_at)

	cache_jobs = sqh.execute(cache_jobs_query)
	print 'update_jobs - Found %i jobs in %s sec' % (len(qube_jobs),  round(time.time()-tm, 3))

	tm = time.time()
	updates = {}
	for i, job in enumerate(cache_jobs):
		qube_job = qube_jobs.get(job['id'])
		if qube_job:
			job_updates = []
			qube_status = qube_job['status']
			if qube_status != job['status']:
				job_updates.append(
					("UPDATE renderjob SET status='%s', dirty=1"
					 " WHERE id=%i;") % (qube_status, job['id']))
				#sqh.execute(statement)

			if qube_job['done'] != job['done']:
				job_updates.append(("UPDATE renderjob SET done='%s', dirty=1"
								    " WHERE id=%i;") % (qube_job['done'], job['id']))

			if job_updates:
				updates[job['id']] = job_updates
				print '\n/*%s (%i)*/\n%s' % (job['name'], job['id'], '\n'.join(job_updates))
				for statement in job_updates:
					sqh.execute(statement)
					SESSION.commit()
			#if i % 100 == 0:
			#	print '%i of %i: %s\n' % (i, len(cache_jobs), statement)
			#	SESSION.commit()
	print 'update_jobs - Updated %i jobs in %s seconds' % (len(updates), round(time.time()-tm, 3))
	return updates



def sync_cache(ids=None):
	qube_highest, cache_highest = get_syncpoint()
	print 'sync_cache - Qube: %i, Cache: %i (%i new jobs)' \
	      % (qube_highest, cache_highest, (qube_highest-cache_highest))
	qube_jobs_query = ("SELECT `id`,`user`,`name`,`groups`,`status`,"
	                   " `timesubmit`, `timestart`, `timecomplete`, `done`"
	                   " FROM job"
	                   " WHERE id > %i") % cache_highest
	if ids:
		qube_jobs_query += " AND id IN (%s)" % ','.join(map(str, ids))
	qube_jobs = qdb.execute_query(qube_jobs_query)

	if not qube_jobs:
		return

	for job in qube_jobs:
		statement = ("insert into `renderjob` (`id`, `name`, `user`, `groups`,"
		             " `tm_timesubmit`, `tm_timestart`, `tm_timecomplete`,"
		             " `status`, `dirty`, `done`)"
		             " VALUES ({id},'{name}','{user}','{groups}',"
		             " {timesubmit}, {timestart}, {timecomplete},"
		             " '{status}', 1, {done})").format(**job)
		statement = statement.replace("'None'",'NULL').replace(' None,','NULL,')
		print statement.replace('VALUES ','\nVALUES ')+'\n'
		sqh.execute(statement) # 165726L
	SESSION.commit()

	if qube_jobs:
		print 'sync_cache done- Qube: %i, Cache: %i (%i new jobs)' \
		      % (qube_highest, cache_highest, (qube_highest-cache_highest))
	return qube_jobs

def update_jobs_api(ids=None, start_at=START_AT):
	# Fuck Qube's stupid job table
	tm = time.time()
	if ids:
		cache_jobs_query = ("SELECT * FROM renderjob WHERE api=0 AND name NOT LIKE '%qshot%'")# WHERE id IN (%s)" % ','.join(map(str, ids)))
		cache_jobs = sqh.execute(cache_jobs_query)
		cache_jobs = dict((x['id'],x) for x in cache_jobs)
		for i,id in enumerate(ids):
			if id in cache_jobs:
				print '%i/%i - %i/%s' \
					  % (i+1,len(ids), id,cache_jobs[id]['name'])
				_do_update_jobs_api(id, cache_jobs[id])
	elif start_at:
		ids = sqh.execute('SELECT id FROM renderjob WHERE id>=%i' % start_at)
		ids = [x['id'] for x in ids]
		cache_jobs_query = ("SELECT * FROM renderjob WHERE id IN (%s)" % ','.join(map(str, ids)))
		cache_jobs = sqh.execute(cache_jobs_query)
		cache_jobs = dict((x['id'],x) for x in cache_jobs)
		for id in ids:
			_do_update_jobs_api(id, cache_jobs[id])

##		#qube_jobs = qb.jobinfo(filters={'id': ids}, fields=['agenda'])
##		#qube_jobs = dict((x['id'],x) for x in qube_jobs)
##
##		print 'update_jobs - Found %i Qube jobs in %s sec' % (len(qube_jobs),  round(time.time()-tm, 3))
	else:
		# Update only jobs with status `running`
		# Todo: Also updat other jobs that have changed status recently?
		qube_jobs = qb.jobinfo(status='running', fields=['agenda'])
		qube_jobs = dict((x['id'],x) for x in qube_jobs)
		TITS[0] += 1
		TITS[1] += time.time()-tm

		cache_jobs_query = ("SELECT `id`,`status`, `done`, `name` FROM renderjob"
			                " WHERE id IN (%s)" % ','.join(map(str, qube_jobs.keys())))
		tm2 = time.time()
		cache_jobs = sqh.execute(cache_jobs_query)

		#print 'update_jobs - Found %i Qube jobs in %s sec' % (len(qube_jobs),  round(time.time()-tm, 3))
		for i, cachejob in enumerate(cache_jobs):
			print '%i/%i - %i/%s' \
			      % (i+1,'of',len(cachejob), cachejob['id'],cachejob['name'])
			_do_update_jobs_api(qube_jobs[cachejob['id']], cachejob)


TITS = [0,0,0]
def _do_update_jobs_api(qbjob, cachejob):
	tm = time.time()
	if isinstance(qbjob, (int,long)):
		qbjob = qb.jobinfo(id=qbjob, fields=['agenda'])
		TITS[0] += 1
		TITS[1] += time.time()-tm

		if qbjob:
			qbjob = qbjob[0]
		else:
			return

	updates = {}
##	for i, job in enumerate(cache_jobs):
##		qube_job = qube_jobs.get(job['id'])
##		print qube_job['name'],qube_job['status']
	if 'agenda' in qbjob:
		frames_done = [x for x in qbjob['agenda'] if x['status'] =='complete']
		frames_done = len(frames_done)
	elif qbjob['prototype']=='pyCmdline':
		return
	elif qbjob['status'] in ('blocked','pending'):
		frames_done = 0
	else:
		frames_done = -1

	qbjob['timing'] = qbinfo._time2datetime(qbjob)
	for k in ['timestart', 'timesubmit', 'timecomplete']:
		if str(qbjob['timing'][k]) != str(cachejob[k]):
			statement = (("UPDATE renderjob SET %s='%s'"
				          " WHERE id=%i;") % (k, qbjob['timing'][k], qbjob['id']))
			updates[qbjob['id']] = frames_done
			sqh.execute(statement)
			print 'Change `%s` from %s to %s on %s/%s' \
				  % (k, cachejob[k], qbjob['timing'][k], qbjob['id'], qbjob['name'])
	if updates:
		updates

	changed = False
	if frames_done != cachejob['done']:
		statement = (("UPDATE renderjob SET done='%s', dirty=1"
	                  " WHERE id=%i;") % (frames_done, qbjob['id']))
		updates[qbjob['id']] = frames_done
		sqh.execute(statement)
		#print '\n/*FUCK %s (%i)*/\n%s' % (qbjob['name'], qbjob['id'], statement)
		print 'Change `done` from %i to %i on %s/%s' \
		      % (cachejob['done'], frames_done, qbjob['id'], qbjob['name'])
		changed = True

	if qbjob['status'] != cachejob['status']:
		statement = (("UPDATE renderjob SET status='%s', dirty=1"
	                  " WHERE id=%i;") % (qbjob['status'], qbjob['id']))
		updates[qbjob['id']] = frames_done
		#print '\n/*FUCK %s (%i)*/\n%s' % (qbjob['name'], qbjob['id'], statement)
		print 'Change `status` from %s to %s on %s/%s' \
		      % (cachejob['status'], qbjob['status'], qbjob['id'], qbjob['name'])
		#for statement in job_updates:
		sqh.execute(statement)
		#SESSION.commit()
		#SESSION.commit()
		changed = True
	#if changed:

	#print 'update_jobs - Updated %i jobs in %s seconds' % (len(updates), round(time.time()-tm, 3))
	#return updates
	sqh.execute("UPDATE renderjob SET api=1 WHERE id=%i;" % qbjob['id'])



def extract_from_arnold_logs(ids=None, start_at=None):
	"""Extract the *machine utilization* and *total peak* entries from Arnold logs"""
	querystr = ("SELECT id, name, dirty, status, peak FROM renderjob"
		        " WHERE name LIKE '%arnold%' "
		        " AND dirty=1")
	if ids:
		querystr += " AND id IN (%s)" % ','.join(map(str, ids))
	jobs = sqh.execute(querystr)

	print 'extract_from_arnold_logs - Found %i dirty jobs' % len(jobs)
	for j in jobs:
		print 'arnold: status:{status}, peak:{peak}, job:{id}/{name}'.format(**j)

	for i, job in enumerate(jobs):
		tm = time.time()
		id = job['id'] = job.pop('id')

		jobfolder = Path(QUBE_JOBFOLDER % (str(job['id'])[:3], job['id']))
		if jobfolder.exists():
			logs = Path(jobfolder).files('*.out')
			if not logs:
				statement = ("UPDATE renderjob SET peak=-3, cpu_use=-3, dirty=0"
				             " WHERE id={id}").format(**job)
				sqh.execute(statement)
			peaks = []
			cpu_use = []

			for log in logs:
				_extract_from_arnold_log(log, peaks, cpu_use)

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
			statement = ("UPDATE renderjob SET peak={peak}, cpu_use={cpu_use}, dirty=0 WHERE id={id}".format(**job))
			print '\n%i of %i - %s sec' % (i+1, len(jobs), round(time.time()-tm, 3))
			print '   status:{status}, peak:{peak}, name:{name}'.format(**job)
			print '  ',jobfolder
			print '  ',statement
			sqh.execute(statement)

		elif job['dirty']:
			statement = "UPDATE renderjob SET dirty=0 WHERE id={id}".format(**job)
			sqh.execute(statement)
		else:
			continue
	SESSION.commit()
	print 'extract_from_arnold_logs - Updated %i jobs' % len(jobs)


def _extract_from_arnold_log(log, peaks, cpu_use):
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

def check_deleted():
	"""Set deleted=1 on cache records that can no longer be found by Qube's api"""
	tm = time.time()
	jobs = sqh.execute(("SELECT * FROM renderjob WHERE deleted=0 ORDER BY id"))
	date_columns = ('timesubmit','timestart','timecomplete')
	for i,job in enumerate(jobs):
		#print '-'*100
		qbjob = qb.jobinfo(id=job['id'])
		if not qbjob:
			statement = 'UPDATE renderjob SET deleted=1 WHERE id=%i' % job['id']
			print ('{statement} /* {time} - {num} of {count} */ '
				   .format(time=round(time.time()-tm, 3),
						   statement = statement,
						   num = i+1,
						   count = len(jobs)))
			sqh.execute(statement)
			continue
		if i % 100 == 0:
			print ('/*{time} - id: {id} ({num} of {count}) */ '
				   .format(time=round(time.time()-tm, 3),
						   id = job['id'],
						   num = i+1,
						   count = len(jobs)))

		SESSION.commit()
	print 'Done'

def set_dates():
	"""Set deleted=1 on cache records that can no longer be found by Qube's api"""
	def convertTimestampToDatetime(job, data):
		"""Adapted from function in C:\qvisten_pipeline\python\qube_api\qb\gui\jobList.py"""
		if data.count('.'):
			data = data.split('.')[1]
		if job[data] == 946702800:  # '0' converted from qube epoch to standard time epoch
			return 'NULL'
		else:
			return "'%s'" % datetime.datetime.fromtimestamp(job[data])
	#---------------------------------------------------------------------------
	tm = time.time()
	statement = """SELECT * FROM renderjob
	WHERE deleted=0
	  AND ((timecomplete IS NULL
	        AND `status` NOT IN ('blocked', 'pending', 'running'))
	       OR (timestart IS NULL
	           AND `status` NOT IN ('blocked', 'pending'))
	       OR timesubmit IS NULL)
	  AND NOT (timecomplete IS NULL
	           AND `status`='killed'
	           AND timesubmit IS NOT NULL
	           AND timestart IS NOT NULL)
	ORDER BY id"""
	jobs = sqh.execute(statement)

	date_columns = ('timesubmit','timestart','timecomplete')
	for i,j in enumerate(jobs):
		#print '-'*100
		qbjob = qb.jobinfo(id=j['id'])
		if qbjob:
			dates = {}
			changes = []
			#print '\n/*%i - %s*/' % (j['id'],j['name'])
			for k in ('timesubmit', 'timestart', 'timecomplete'):
				#print '   qube:', k.ljust(21,'.'), convertTimestampToDatetime(qbjob, k)
				qbdate = convertTimestampToDatetime(qbjob[0], k.replace('tm_',''))
				changes.append("%s = %s" % (k, qbdate))
			statement = 'UPDATE renderjob SET %s WHERE id=%i' % (', '.join(changes), j['id'])
			print ("\n/*{time} - {num} of {count} - {job[id]}/{job[status]}: '{job[name]}' */\n{statement};"
			       .format(time=round(time.time()-tm, 3),
			               statement = statement,
			               job = j,
			               num = i+1,
			               count = len(jobs)))
		else:
			statement = 'UPDATE renderjob SET deleted=1 WHERE id=%i' % j['id']
		#print statement
		sqh.execute(statement)
		if i%100 == 0:
			SESSION.commit()

	SESSION.commit()
	print 'set_dates - Updated %i jobs in %s seconds' % (len(jobs), round(time.time()-tm, 3))


def update_active_jobs():
	querystr = ("SELECT `id`,`name` FROM job WHERE `status`=%s AND name NOT LIKE '%%qshot%%'"
		        % qdb.QUBE_STATUS['running'])
	print 'Updating active jobs:'
	jobs = qdb.execute_query(querystr)
	for j in jobs:
		print '    %s (%i)' % (j['name'], j['id'])
	ids = [j['id'] for j in jobs]
	main(ids)

def main(ids=None, start_at=None):
	if ids and not isinstance(ids, (list,tuple)):
		ids = [ids]
	update_jobs(ids=ids, start_at=start_at or START_AT)
	update_jobs_api(start_at=start_at)
	sync_cache(ids=ids)
	extract_from_arnold_logs(ids=ids, start_at=start_at)
	set_dates()
	print 'Done'


def fuckthisshit():
	ids = sqh.execute("SELECT id FROM renderjob WHERE api=0 AND name NOT LIKE '%qshot%'")
	ids = [x['id'] for x in ids]
	update_jobs_api(ids=ids)
if __name__=='__main__':
	fuckthisshit()
	print 'TITFUCK',TITS
##	while 1:
##		update_jobs_api(start_at=160000)
##		extract_from_arnold_logs()
##		update_jobs_api
##if __name__=='__main__':
##	if len(sys.argv)>1:
##		if sys.argv[1]=='active':
##			update_active_jobs()
##		elif sys.argv[1]=='start_at':
##			main(start_at=int(sys.argv[2]))
##		else:
##			main(ids=sys.argv[1:])
##	else:
##		while 1:
##			main()
##			print datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S'),'- Sleep 1 minute'
##			time.sleep(60)