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

import qshot
from qshot import Path
import qshot.programs.qube.qube_db as qdb
import qshot.programs.qube.qube_jobinfo as qbinfo
import qb
import qb.query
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
			             " (`id`, `name`, `user`, `groups`, `dirty`, `complete`)"
				         " VALUES ({id},'{name}','{user}','{groups}', 1, 0)").format(**qjob)
			statement = statement.replace("'None'",'NULL').replace(' None,','NULL,')
			print statement.replace('VALUES ','\nVALUES ')+'\n'
			sqh.execute(statement)
			new_jobs = True

	if new_jobs:
		cache_jobs = sqh.execute(cache_jobs_query)
		cache_jobs = dict((x['id'],x) for x in cache_jobs)

	for i, qjob in enumerate(qube_jobs):
		if i > 0 and i % 1000 == 0:
			print '\n%i/%i - %i/%s' \
			      % (i+1,len(qube_jobs), qjob['id'],qjob['name'])
		cjob = cache_jobs[qjob['id']]
		_do_update_jobs_api(qjob, cjob)


def sqh_execute(statement):
	#print '  ',statement
	sqh.execute(statement)
	#SESSION.commit()

def setvalue(qjob, cjob, k):
	old_value, new_value = cjob[k], qjob[k]
	if k in ['timestart', 'timesubmit', 'timecomplete']:
		old_value, new_value = str(cjob[k]), str(qjob[k])
		if new_value.startswith('2000'):
			return
	if old_value != new_value:
		statement = (("UPDATE renderjob SET %s='%s'"
			          " WHERE id=%i;") % (k, new_value, cjob['id']))
		print '   Change `%s` from %s to %s on %s/%s' \
			  % (k, old_value, new_value, cjob['id'], cjob['name'])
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
	setvalue(qjob, cjob, 'status')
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
	#sqh.execute("UPDATE renderjob SET api=2 WHERE id=%i;" % qjob['id'])

def _update_tally(qjob, cjob):
	if 'agenda' in qjob:
		complete = [x for x in qjob['agenda'] if x['status'] =='complete']
		complete = len(complete)
		if complete != qjob['todotally']['complete']:
			#raise Exception('fuck your face')
			print 'WARNING - complete agendas=%s, todotally.complete=%s' % (complete,qjob['todotally']['complete'])
			complete = qjob['todotally']['complete']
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



def _calculate_host_average(agendas, table=True):
	hosts = {}
	for w in agendas:
		hosts.setdefault(w['host'], [])
		hosts[w['host']].append(w['timecumulative'])

	host_averages = []
	for host, times in hosts.items():
		avg = reduce(lambda x, y: x + y, times) / len(times)
		host_averages.append([host, avg, len(times)])

	if table:
		table = PrettyTable(['host','count','avg'])
		table.align['host'] = 'l'
		table.align['avg'] = 'r'
		table.align['count'] = 'r'
		for host, average, count in sorted(host_averages):
			table.add_row([host, count, int(average/60)])

#@qshot.fuckface
def main_268(jobids): # 2.6.8 version only takes an arg
	"""Separate update function for Qshot GUI Refresh command"""
	tm = time.time()
	single_job = jobids is not None
	if not jobids:
		updatedAfter = dt.datetime.now() - dt.timedelta(hours=1)
		jobids = qb.query.jobinfo(updatedAfter=updatedAfter)
		jobids = [x['id'] for x in jobids if id not in (165977,)]
		print  'qube_cache %s:  %i jobs in %s sec (updated after %s)' \
			   % (dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S'),
			      len(jobids), round(time.time()-tm, 3), updatedAfter)

	tm = time.time()
	jobs = qb.jobinfo(id=jobids, fields=['agenda'])
	#print 'QUBE API: %i jobs in %s sec' % (len(jobids), round(time.time()-tm, 3))

	UPDATE(jobs)

	import qshot.programs.qube.arnold_info as arnie
	#if single_job:
	#for job in jobs:
	#	arnie.extract_arnold_info_from_agenda(job)
	#else:
	#	dirtyjobs = sqh.execute("SELECT id,name FROM renderjob WHERE dirty=1 AND id>163627 AND name LIKE '%arnold%'")
	##for job in jobs:
	##	arnie.extract_arnold_info_from_agenda(job)
	##	print job['id'], job['name']
	#	dirtyjobs = [x['id'] for x in dirtyjobs]
	#	#dirtyjobs = qb.jobinfo(id=dirtyjobs, fields=['agenda'])
	arnie.extract_from_arnold_logs(force_ids=jobids)
	#	#for job in dirtyjobs:
	#	#arnie.extract_arnold_info_from_agenda(job)

if __name__=='__main__':
	while 1:
		main()
		print dt.datetime.now()
		time.sleep(60)
