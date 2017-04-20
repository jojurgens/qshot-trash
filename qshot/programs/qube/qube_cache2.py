import os,sys,time
import datetime
import datetime as dt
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

def UPDATE(qube_jobs):
	# Fuck Qube's stupid job table
	tm = time.time()
	ids = [x['id'] for x in qube_jobs]
	cache_jobs_query = ("SELECT * FROM renderjob WHERE id IN (%s)"
	                    % ','.join(map(str,ids)))
	cache_jobs = sqh.execute(cache_jobs_query)
	cache_jobs = dict((x['id'],x) for x in cache_jobs)

	# Create new jobs in cache
	new_jobs = False
	for qjob in qube_jobs:
		if qjob['id'] not in cache_jobs:
			statement = ("INSERT INTO `renderjob`"
			             " (`id`, `name`, `user`, `groups`, `dirty`)"
				         " VALUES ({id},'{name}','{user}','{groups}', 1)").format(**qjob)
			statement = statement.replace("'None'",'NULL').replace(' None,','NULL,')
			print statement.replace('VALUES ','\nVALUES ')+'\n'
			sqh.execute(statement)
			new_jobs = True

	if new_jobs:
		cache_jobs = sqh.execute(cache_jobs_query)
		cache_jobs = dict((x['id'],x) for x in cache_jobs)

	for i, qjob in enumerate(qube_jobs):
		if i % 1000 == 0:
			print '\n%i/%i - %i/%s' \
			      % (i+1,len(qube_jobs), qjob['id'],qjob['name'])
		cjob = cache_jobs[qjob['id']]
		_do_update_jobs_api(qjob, cjob)


def sqh_execute(statement):
	print '  ',statement
	sqh.execute(statement)
	#SESSION.commit()

def setvalue(qjob, cjob, k):
	if k in ['timestart', 'timesubmit', 'timecomplete']:
		if str(qjob[k]) != str(cjob[k]):
			if str(qjob[k]).startswith('2000'):
				return
			statement = (("UPDATE renderjob SET %s='%s'"
				          " WHERE id=%i;") % (k, qjob[k], cjob['id']))
			print '   Change `%s` from %s to %s on %s/%s' \
				  % (k, cjob[k], qjob[k], cjob['id'], cjob['name'])
			sqh_execute(statement)

TITS = [0,0,0]
def _do_update_jobs_api(qjob, cjob):
	tm = time.time()
	if isinstance(qjob, (int,long)):
		qjob = qb.jobinfo(id=qjob, fields=['agenda'])
		TITS[0] += 1
		TITS[1] += time.time()-tm

		if qjob:
			qjob = qjob[0]
		else:
			return

	updates = {}
##	for i, job in enumerate(cache_jobs):
##		qube_job = qube_jobs.get(job['id'])
##		print qube_job['name'],qube_job['status']

	timing = qbinfo._time2datetime(qjob)
	for k in ['timestart', 'timesubmit', 'timecomplete']:
		setvalue(timing, cjob, k)

	_update_tally(qjob, cjob)
	#setvalue(qjob, cjob, 'status')
	##if qjob['status'] != cjob['status']:
	##	statement = (("UPDATE renderjob SET status='%s', dirty=1"
	##                  " WHERE id=%i;") % (qjob['status'], qjob['id']))
	##	updates[qjob['id']] = complete
	##	#print '\n/*FUCK %s (%i)*/\n%s' % (qjob['name'], qjob['id'], statement)
	##	print 'Change `status` from %s to %s on %s/%s' \
	##	      % (cjob['status'], qjob['status'], qjob['id'], qjob['name'])
	##	#for statement in job_updates:
	##	sqh_execute(statement)
	##	#SESSION.commit()
	##	#SESSION.commit()
	##	changed = True
	###if changed:

	#print 'update_jobs - Updated %i jobs in %s seconds' % (len(updates), round(time.time()-tm, 3))
	#return updates
	sqh_execute("UPDATE renderjob SET api=2 WHERE id=%i;" % qjob['id'])

def _update_tally(qjob, cjob):
	if 'agenda' in qjob:
		complete = [x for x in qjob['agenda'] if x['status'] =='complete']
		complete = len(complete)
		if complete != qjob['todotally']['complete']:
			raise Exception('fuck your face')
	elif qjob['prototype']=='pyCmdline':
		return
	elif qjob['status'] in ('blocked','pending'):
		complete = 0
	elif '(qshot' in qjob['name']:
		complete = qjob['todotally']['complete']
	else:
		complete = -1

	if complete != cjob['complete']:
		statement = (("UPDATE renderjob SET complete='%s', dirty=1"
	                  " WHERE id=%i;") % (complete, qjob['id']))
		sqh_execute(statement)
		#print '\n/*FUCK %s (%i)*/\n%s' % (qjob['name'], qjob['id'], statement)
		print 'Change `complete` from %s to %s on %s/%s' \
		      % (cjob['complete'], complete, qjob['id'], qjob['name'])


def extract_from_arnold_logs(ids=None, start_at=None):
	"""Extract the *machine utilization* and *total peak* entries from Arnold logs"""
	querystr = ("SELECT id, name, dirty, status, peak FROM renderjob"
		        " WHERE name LIKE '%arnold%' "
		        " AND dirty=1 AND id>151760")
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
		qjob = qb.jobinfo(id=job['id'])
		if not qjob:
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
		qjob = qb.jobinfo(id=j['id'])
		if qjob:
			dates = {}
			changes = []
			#print '\n/*%i - %s*/' % (j['id'],j['name'])
			for k in ('timesubmit', 'timestart', 'timecomplete'):
				#print '   qube:', k.ljust(21,'.'), convertTimestampToDatetime(qjob, k)
				qbdate = convertTimestampToDatetime(qjob[0], k.replace('tm_',''))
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
	UPDATE(start_at=start_at)
	sync_cache(ids=ids)
	extract_from_arnold_logs(ids=ids, start_at=start_at)
	set_dates()
	print 'Done'


##def fuckthisshit():
##	ids = sqh.execute("SELECT id FROM renderjob WHERE api=0 AND name NOT LIKE '%qshot%'")
##	ids = [x['id'] for x in ids]
##	UPDATE(ids=ids)
##if __name__=='__main__':
##	fuckthisshit()
##	print 'TITFUCK',TITS
####	while 1:
####		UPDATE(start_at=160000)
####		extract_from_arnold_logs()
####		UPDATE
####if __name__=='__main__':
####	if len(sys.argv)>1:
####		if sys.argv[1]=='active':
####			update_active_jobs()
####		elif sys.argv[1]=='start_at':
####			main(start_at=int(sys.argv[2]))
####		else:
####			main(ids=sys.argv[1:])
####	else:
####		while 1:
####			main()
####			print datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S'),'- Sleep 1 minute'
####			time.sleep(60)

if __name__=='__main__':
	# get sync point
	#import qb.query
	#jobids = qb.query.jobinfo(id=160000)
    #
	#tm = time.time()
	#updatedAfter = dt.datetime.now() - dt.timedelta(hours=30)
	#jobids = qb.query.jobinfo(updatedAfter=updatedAfter)
	#print 'RAW SQL:  %i jobs in %s sec' % (len(jobids), round(time.time()-tm, 3))
    #
	#tm = time.time()
	#jobids = [x['id'] for x in jobids]
	#jobs = qb.jobinfo(id=jobids, fields=['agenda'])
	#print 'QUBE API: %i jobs in %s sec' % (len(jobids), round(time.time()-tm, 3))
    #
	#UPDATE(jobs)
	extract_from_arnold_logs()
