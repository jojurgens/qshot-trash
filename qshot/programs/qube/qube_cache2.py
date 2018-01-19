import os, sys, time, imp
import datetime
import datetime as dt

# ------------------------------------------------------------------------------
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()

print ' '.join(sys.argv)
print "User: '%s'\n%s\n" % (os.getenv('USERNAME'), dt.datetime.now().strftime('%A %d %b, %H:%M:%S'))
print ','.join(sys.path)
print '-'*100
# ------------------------------------------------------------------------------

import qshot
from qshot import Path
import qshot.programs.qube.qube_db as qdb
import qshot.programs.qube.qube_jobinfo as qbinfo
import qshot.programs.qube.arnold_info as arnie
import qb
import qb.query
import qshot.sql.helpers as sqh
from qshot.sql.session import SESSION

START_AT = 161904
QUBE_JOBFOLDER = r'\\qlib\Felles\IT\qman\logs\job\%s000\%s'

def __get_syncpoint():
	cache_highest = sqh.execute('SELECT id FROM renderjob ORDER BY id DESC LIMIT 1')
	cache_highest = cache_highest[0]['id'] if cache_highest else None

	qube_highest = qdb.execute_query('SELECT id FROM job ORDER BY id DESC LIMIT 1')
	qube_highest = qube_highest[0]['id'] if qube_highest else None

	return qube_highest, cache_highest

def UPDATE(qube_jobs):
	# Fuck Qube's stupid job table
	tm = time.time()
	def _fetch_cached_jobs(qube_jobs):
		ids = [x['id'] for x in qube_jobs]
		cached_jobs_query = ("SELECT * FROM renderjob WHERE id IN (%s)"
			                % ','.join(map(str,ids)))
		cached_jobs = sqh.execute(("SELECT * FROM renderjob WHERE id IN (%s)"
			                       % ','.join(map(str,ids))))
		cached_jobs = dict((x['id'],x) for x in cached_jobs)
		return cached_jobs, cached_jobs_query
		
	cached_jobs, cached_jobs_query = _fetch_cached_jobs(qube_jobs)	
	# --------------------------------------------------------------------------
	
	# Create new jobs in cache
	def insert_new_jobs_in_cache(qube_jobs, cached_jobs):
		new_jobs = False
		for qjob in qube_jobs:
			# Insert records in cache table for any new jobs that haven't previously been cached
			if qjob['id'] not in cached_jobs:
				statement = ("INSERT INTO `renderjob`"
					         " (`id`, `name`, `user`, `groups`, `dirty`, `complete`)"
					         " VALUES ({id},'{name}','{user}','{groups}', 1, 0)").format(**qjob)
				statement = statement.replace("'None'",'NULL').replace(' None,','NULL,')
				print statement.replace('VALUES ','\nVALUES ')+'\n'
				sqh.execute(statement)
				new_jobs = True
		return new_jobs
	new_jobs = insert_new_jobs_in_cache(qube_jobs, cached_jobs)
	# --------------------------------------------------------------------------

	if new_jobs: 
		# Get jobs again - including newly inserted ones (lazy bastard)
		cached_jobs = sqh.execute(cached_jobs_query)
		cached_jobs = dict((x['id'],x) for x in cached_jobs)

	for i, qjob in enumerate(qube_jobs):
		if i > 0 and i % 1000 == 0: 
			# Print every now and then
			print '\n%i/%i - %i/%s' % (i+1,len(qube_jobs), qjob['id'],qjob['name'])
		# Sync cachedjob data to qubejob
		cached_job = cached_jobs[qjob['id']]
		_do_update_jobs_api(qjob, cached_job)


	
def sqh_execute(statement):
	#print '  ',statement
	sqh.execute(statement)
	
def setvalue(qjob, cjob, k):
	old_value, new_value = cjob[k], qjob[k]
	if k in ['timestart', 'timesubmit', 'timecomplete']:
		old_value, new_value = str(cjob[k]), str(qjob[k])
		if new_value.startswith('2000'):
			return
	if old_value != new_value:
		statement = (("UPDATE renderjob SET %s='%s', dirty=1"
			          " WHERE id=%i;") % (k, new_value, cjob['id']))
		print '   Change `%s` from %s to %s on %s/"%s"' \
			  % (k, old_value, new_value, cjob['id'], cjob['name'])
		sqh_execute(statement)

def _do_update_jobs_api(qjob, cjob):
	tm = time.time()
	if isinstance(qjob, (int, long)):
		# Usually qjob will be the result from qb.jobinfo already, but in case we\re just passing job ids here
		qjob = qb.jobinfo(id=qjob, fields=['agenda']) 
		if qjob:
			qjob = qjob[0]
		else:
			return

	updates = {}
##	for i, job in enumerate(cache_jobs):
##		qube_job = qube_jobs.get(job['id']); print qube_job['name'],qube_job['status']

	# Call Qube's _time2datetime function. Converts Qube timestamps to datetime. 
	timing = qbinfo._time2datetime(qjob)
	for k in ['timestart', 'timesubmit', 'timecomplete']:
		setvalue(timing, cjob, k)

	# Update tally columns - running, complete, waiting etc
	_update_tally(qjob, cjob) 
	setvalue(qjob, cjob, 'status')
	#print 'update_jobs - Updated %i jobs in %s seconds' % (len(updates), round(time.time()-tm, 3))
	#return updates
	#sqh.execute("UPDATE renderjob SET api=2 WHERE id=%i;" % qjob['id'])

def _update_tally(qjob, cjob): # Update tally columns - failed, running, complete, waiting, fucked, killed, pending, blocked
	tally = dict((k,0) for k in ['failed', 'running', 'complete', 'waiting', 'fucked', 'killed', 'pending', 'blocked'])
	if 'agenda' in qjob:
		tally = {'blocked': len([x for x in qjob['agenda'] if x['status'] == 'blocked']), 
		         'pending': len([x for x in qjob['agenda'] if x['status'] == 'pending']),  
		         'running': len([x for x in qjob['agenda'] if x['status'] == 'running']),
		         'failed': len([x for x in qjob['agenda'] if x['status'] == 'failed']),
		         'killed': len([x for x in qjob['agenda'] if x['status'] == 'killed']),
		         'complete':len([x for x in qjob['agenda'] if x['status'] =='complete']),
		         'fucked':  len([x for x in qjob['agenda'] if x['status']  in ('killed','failed')]), 
		         'waiting': len([x for x in qjob['agenda'] if x['status'] in ('blocked','pending')]),}

	if qjob['prototype']=='pyCmdline':
		return
	elif qjob['status'] in ('blocked','pending'):
		pass
	elif '(qshot' in qjob['name']:
		tally['complete'] = qjob['todotally']['complete']
	else:
		pass

	for k in ('blocked', 'pending', 'running', 'killed', 'failed', 'complete'):
		if tally[k] != qjob['todotally'][k]:
			print 'TALLY MISMATCH', qjob['id'], k, \
		          'agenda: %s, tally: %s' % (qjob['todotally'][k], tally[k])
			tally

	for k in ('waiting', 'running', 'fucked', 'complete'):
		if tally[k] != cjob[k]:
			statement = (("UPDATE renderjob SET %s='%s', dirty=1"
					      " WHERE id=%i;") % (k , tally[k], qjob['id']))
			sqh_execute(statement)
			print '    Change `%s` from %s to %s on %s/%s' \
				  % (k, cjob[k], tally[k], qjob['id'], qjob['name'])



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
def main(jobids=None, hours=1, force_arnold_update=False, chunksize=100):
	jobids = jobids[:] if jobids else None
	if not jobids:
		# Get ids from qb.query for jobs updated last 1 hour (or any other value)
		tm = time.time()
		#updatedAfter = dt.datetime(2018, 1, 1)
		updatedAfter = dt.datetime.now() - dt.timedelta(hours=1)
		try:
			jobids = qb.query.jobinfo(updatedAfter=updatedAfter)
		except:
			# Every now and then, `jobinfo` will fail when attempting to query a job
			# that hasn't been fully updated in db yet (or at least that's my theory).
			# Wait a little, then try again
			time.sleep(10)
			try:
				jobids = qb.query.jobinfo(updatedAfter=updatedAfter)
			except:
				time.sleep(60)
				jobids = qb.query.jobinfo(updatedAfter=updatedAfter)
				
		jobids = [x['id'] for x in jobids if id not in (165977,)]
		print('qube_cache %s:  %i jobs in %s sec (updated after %s)'
			   % (dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S'),
		          len(jobids), round(time.time()-tm, 3), updatedAfter))
	else: 
		raise Exception("jobids")

	# Divide fetched job ids into `chunksize` number of jobs to process at a time
	chunks = [jobids[x:x+chunksize] for x in xrange(0, len(jobids), chunksize)]

	for i, chunk in enumerate(chunks):
		# Get the actual Qube jobs - using either the jobs that have been updated
		# in the last hour (or whatever `updatedAfter` is set to), or the specific ids that were passed
		tm = time.time()
		jobs = qb.jobinfo(id=chunk, fields=['agenda'])
		print('QUBE API: %i jobs in %s sec - (chunk %i of %i, %i total)' 
		      % (len(chunk), round(time.time()-tm, 3), i+1, len(chunks), len(jobids)))
	
		# Update relevant columns in cache. On any job that is changed, dirty is
		# set to 1 in the cache table, so that we'll know they need mre processing by whichever script does whatever
		UPDATE(jobs)
	
##	# Extract Arnold info
##	#for chunk in chunks:
##	import qshot.programs.qube.arnold_info as arnie
####	dirtyjobs = sqh.execute(("SELECT id,name FROM renderjob"
####                             " WHERE dirty=1 AND id>163627 AND name LIKE '%arnold%'"
####                             " AND deleted=0"))
####	dirtyjobs = [x['id'] for x in dirtyjobs]
	arnie.extract_from_arnold_logs()
##	
####	# Read Arnold log data.
####	# TODO: Extract from Qube's regex highlights instead
####	if update_specific_ids:
####		arnie.extract_from_arnold_logs(force_ids=update_specific_ids)
####	elif force_arnold_update:
####		print 'MAKE THE SHIT FLY'
####		arnie.extract_from_arnold_logs(force_ids=jobids)
####	else:
##	dirtyjobs = sqh.execute(("SELECT id,name FROM renderjob"
##                             " WHERE dirty=1 AND id>163627 AND name LIKE '%arnold%'"
##                             " AND deleted=0"))
##	dirtyjobs = [x['id'] for x in dirtyjobs]
##	print '%i dirty jobs' % len(dirtyjobs)
##
##	#for job in dirtyjobs:
##	#arnie.extract_arnold_info_from_agenda(job)
##
##	for chunk in chunks:
##
##		arnie.extract_arnold_info_from_agenda(chunk)
##
##if __name__=='__main__':
##	if len(sys.argv)>1:
##		if sys.argv[1]=='hours':
##			main(hours=int(sys.argv[2]), force_arnold_update=True)
##		else:
##			main(sys.argv[1:])
##	else:
##		while 1:
##			main()
##			print 'qube_cache', datetime.datetime.now()
##			print 'Happy FuckMonkey'
##			time.sleep(60)
		
if __name__=='__main__':
	main()
	