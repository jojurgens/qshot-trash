"""
Usually called by qshot\scripts\maintenance\run_qube_batch_scripts.py.
This runs every 5 minutes on Stasjon70.

Saves various info about Qube jobs in Qshot's RenderJob table. Given a list
of job ids, creates Renderjob records for any jobs that haven't been
cached previously. Then calls ``update_jobcache()`` to update both new
cache entries and existing ones:

 * Convert Qube timestamps to datetime (should use both)
 * Update tally columns - running, complete, waiting etc
 * Saves a pickle of the job data - including agendas and subjobs
 * Runs  arnie.extract_arnold_info_from_agenda() in order to extract max cpu
   use and total memory peak values
"""
import os, sys, time, imp
import datetime as dt
import argparse

# ------------------------------------------------------------------------------
if __name__=='__main__':
	print(' '.join(sys.argv))
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()

	# Do this first in case user called with argument `-h`
	from util import date_args
	UPDATED_AFTER = date_args(default_minutes=None)

import _qb as qb
import qshot
from qshot import Path
import qshot.sql.helpers as sqh
from qshot.sql.session import SESSION
import qube_db as qdb
import arnold_info as arnie

SAVE_CACHE = True
AGENDA = True
DRY_RUN = False

def __get_syncpoint():
	cache_highest = sqh.execute('SELECT id FROM renderjob ORDER BY id DESC LIMIT 1')
	cache_highest = cache_highest[0]['id'] if cache_highest else None

	qube_highest = qdb.execute_query('SELECT id FROM job ORDER BY id DESC LIMIT 1')
	qube_highest = qube_highest[0]['id'] if qube_highest else None

	return qube_highest, cache_highest

def get_syncpoint(scoped_session=False): # 424987L
	activity = sqh.execute("SELECT * FROM activity"
	                       " WHERE project_id=-1 AND `group`='qube_cache'",
	                       precommit=not scoped_session,
	                       scoped_session=scoped_session)

	if activity:
		return activity[-1]
	else:
		stmnt = ("INSERT INTO `activity` (`group`, `code`, `name`, `text`, `created_at`, `updated_at`, `retired`, `project_id`)"
		         " VALUES ('qube_cache','sync_point','Qube Sync point', '', '{0}', '{0}', 0, -1)"
		         ).format((dt.datetime.now()-dt.timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S'))
		sqh.execute(stmnt) 
		return get_syncpoint(scoped_session=scoped_session)

def set_syncpoint(date, qube_id):
	activity = get_syncpoint()
	updated_at = date.strftime('%Y-%m-%d %H:%M:%S')
	text = 'Synced to %i at %s' % (qube_id, updated_at)
	stmnt = ("UPDATE Activity SET `text`='%s', updated_at='%s' WHERE id=%i"
	         % (text, updated_at, activity['id']))
	if not DRY_RUN:
		sqh.execute(stmnt, precommit=False, scoped_session=True)
	print stmnt

def cache_job(qube_jobs, count_offset=0, total_count=0):
	"""
	Create new jobs in cache, then run ``update_jobcache() on given jobs
	(both new and existing entries)``
	"""
	tm = time.time()
	# Fetch any jobs already cached in the renderjob table
	cached_jobs, cached_jobs_query = _fetch_cached_jobs(qube_jobs)

	# Create new jobs in cache
	new_jobs = _insert_new_jobs_in_cache(qube_jobs, cached_jobs)
	# --------------------------------------------------------------------------

	if new_jobs:
		# Get jobs again from RenderJob table - including newly inserted ones (lazy bastard)
		cached_jobs = sqh.execute(cached_jobs_query)
		cached_jobs = dict((x['id'],x) for x in cached_jobs)

	for i, qjob in enumerate(qube_jobs):
		##if i > 0 and i % 1000 == 0:
		##	# Print every now and then
		##	print '\n%i/%i - %i/%s' % (i+1,len(qube_jobs), qjob['id'],qjob['name'])
		# Sync cachedjob data to qubejob
		cached_job = cached_jobs[qjob['id']] # failed 2019-01-07

		print '%i of %i: %s / %s' % (i+count_offset, total_count, qjob['id'], qjob['name'])
		update_jobcache(qjob, cached_job)

def _fetch_cached_jobs(qube_jobs):
	""" Fetch any jobs already cached in the renderjob table """
	ids = [x['id'] for x in qube_jobs]
	cached_jobs_query = ("SELECT * FROM renderjob WHERE id IN (%s)"
                        % ','.join(map(str,ids)))
	cached_jobs = sqh.execute(cached_jobs_query)
	cached_jobs = dict((x['id'],x) for x in cached_jobs)
	return cached_jobs, cached_jobs_query

def _insert_new_jobs_in_cache(qube_jobs, cached_jobs):
	""" Create new jobs in cache"""
	new_jobs = False
	for qjob in qube_jobs:
		# Insert records in cache table for any new jobs that haven't previously been cached
		if qjob['id'] not in cached_jobs:
			statement = ("INSERT INTO `renderjob`"
		                 " (`id`, `name`, `user`, `groups`, `dirty`, `complete`)"
		                 " VALUES ({id},'{name}','{user}','{groups}', 1, 0)").format(**qjob)
			statement = statement.replace("'None'",'NULL').replace(' None,','NULL,')
			print statement.replace('VALUES ','\n    VALUES ')+'\n'
			if not DRY_RUN:
				sqh.execute(statement)
			new_jobs = True
	return new_jobs

def update_jobcache(qjob, cjob):
	"""
	* Convert Qube timestamps to datetime (should use both)
	* Update tally columns - running, complete, waiting etc
	* Saves a pickle of the job data - including agendas and subjobs
	* Runs  arnie.extract_arnold_info_from_agenda() in order to extract max cpu
	  use and total memory peak values
   """
##	if SAVE_CACHE:
##		cache = Path(r'S:\pipeline\resources\qube_cache\%i\%i.pickle' % (int(round(qjob['id']/1000)*1000), qjob['id']))
##		if cache.exists(): print 'skip',qjob['id'] return

	tm = time.time()
	if isinstance(qjob, (int, long)):
		# Usually qjob will be the result from qb.jobinfo already, but in case
		# we're just passing job ids here...
		qjob = qb.jobinfo(id=qjob, agenda=AGENDA, subjobs=SAVE_CACHE)
		if qjob:
			qjob = qjob[0]
		else:
			return

	cjob['CHANGED'] = []

	# Convert Qube timestamps to datetime (should use both.
	timing = qdb.time_to_datetime(qjob)
	for k in ['timestart', 'timesubmit', 'timecomplete']:
		setvalue(timing, cjob, k)

	# Update tally columns - running, complete, waiting etc
	_update_tally(qjob, cjob)
	setvalue(qjob, cjob, 'status')
	setvalue(qjob, cjob, 'lastupdate')

	if SAVE_CACHE:
		pickle_job(qjob)

	# Get Arnold info
	if 'arnold' in qjob['name']:
		_extract_agenda_info(qjob, cjob)

def _extract_agenda_info(qjob, cjob):
	# read each agenda entry on job and extract a few things from the log highlights
	arninfo = arnie.extract_arnold_info_from_agenda(qjob)
	if arninfo:
		if cjob['peak'] != arninfo['highest_peak'] and arninfo['highest_peak'] not in (None,-1, 0):
			statement = (("UPDATE renderjob SET peak={highest_peak}"
		                  " WHERE id={id};").format(**arninfo))
			print(('    Change peak on job {id} from {old_peak} to {highest_peak}')
		          .format(old_peak=cjob['peak'], old_cpu=cjob['cpu_use'], **arninfo))
			if not DRY_RUN:
				sqh.execute(statement)

		if cjob['cpu_use']!=arninfo['highest_cpu_use'] and arninfo['highest_cpu_use'] not in (None,-1, 0):
			statement = (("UPDATE renderjob SET cpu_use={highest_cpu_use}"
		                  " WHERE id={id};").format(**arninfo))
			print(('    Change cpu_use on job {id} from {old_cpu} to {highest_cpu_use}: ')
		          .format(old_peak=cjob['peak'], old_cpu=cjob['cpu_use'], **arninfo))
			if not DRY_RUN:
				sqh.execute(statement)


def setvalue(qjob, cjob, k, qube_column='', cache_column=''):
	qk = qube_column or k
	ck = cache_column or k
	old_value, new_value = cjob[ck], qjob[qk]
	del k, qube_column, cache_column

	if ck in ['timestart', 'timesubmit', 'timecomplete']:
		old_value, new_value = str(cjob[ck]), str(qjob[qk])
		if new_value.startswith('2000'): # datetime error in Qube db
			return
	if old_value != new_value:
		now = dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
		statement = (("UPDATE renderjob SET %s='%s', updated_at='%s'"
			          " WHERE id=%i;") % (ck, new_value, now, cjob['id']))
		print ('    Change `{ck}` from {old} to {new} on job {jobid}'
		       .format(ck=ck, old=old_value, new=new_value, jobid=cjob['id']))
		if not DRY_RUN:
			sqh.execute(statement)
		cjob['CHANGED'].append([ck, old_value, new_value])
		return [ck, old_value, new_value]
	return []

def pickle_job(qbjob):
	jobdata = {}
	for k, v in qbjob.items():
		if k not in ('data') and v != '':
			jobdata[k] = v
	if 'agenda' in qbjob:
		jobdata['agenda'] = []
		for i, x in enumerate(qbjob['agenda']):
			agenda_data = {}
			for k, v in x.items():
				if k not in ('result',):
					agenda_data[k] = v
			jobdata['agenda'].append(agenda_data)

	# Remove '.' from beginning of keys, for compatibility with MongoDb
	for k in jobdata['package'].keys():
		if k.startswith('.'):
			jobdata['package']['-'+k[1:]] = jobdata['package'].pop(k)

	if 'subjobs' in qbjob:
		jobdata['subjobs'] = []
		for i, x in enumerate(qbjob['subjobs']):
			subjob_data = {}
			for k, v in x.items():
				subjob_data[k] = v
			jobdata['subjobs'].append(subjob_data)

	if not DRY_RUN:
		cache = Path(r'S:\pipeline\resources\qube_cache\%i\%i.pickle'
		             % (int(round(jobdata['id']/1000)*1000), jobdata['id']))
		cache.write(jobdata, pickle=True)


def _update_tally(qjob, cjob):
	"""Update tally columns - failed, running, complete, waiting, fucked, killed, pending, blocked"""
	tally = dict((k,0) for k in ['failed', 'running', 'complete', 'waiting',
	                             'fucked', 'killed', 'pending', 'blocked'])
	if 'agenda' in qjob:
		tally = {'blocked': len([x for x in qjob['agenda'] if x['status'] == 'blocked']),
		         'pending': len([x for x in qjob['agenda'] if x['status'] == 'pending']),
		         'running': len([x for x in qjob['agenda'] if x['status'] == 'running']),
		         'failed':  len([x for x in qjob['agenda'] if x['status'] == 'failed']),
		         'killed':  len([x for x in qjob['agenda'] if x['status'] == 'killed']),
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
			print ('    TALLY MISMATCH {jobid} {k} agenda: {ag}, tally: {tally}'
			       .format(jobid=qjob['id'], k=k, ag=qjob['todotally'][k], tally=tally[k]))
			tally # breakpoint

	for k in ('waiting', 'running', 'fucked', 'complete'):
		if tally[k] != cjob[k]:
			statement = (("UPDATE renderjob SET %s='%s', dirty=1"
					      " WHERE id=%i;") % (k , tally[k], qjob['id']))
			if not DRY_RUN:
				sqh.execute(statement) #
			print ('    Change `{k}` from {old} to {new} on job {jobid}'
			       .format(k=k, old=cjob[k], new=tally[k], jobid=qjob['id']))#, jobname=qjob['name']))


def main(jobids=None, updatedAfter=None, chunksize=100, **kwargs):
	"""
	Save various info about Qube jobs in Qshot's RenderJob table.
	Either pass list of jobs/job ids, or use ``updatedAfter`` to specify a
	 date or number of seconds.

	"""
	# FixMe: Exact same code for getting jobs in qube_cache and arnold_info
	# FixMe: Should yield job chunks
	jobids = jobids[:] if jobids else None

	# First get ids only from qb.query for jobs updated after given data,
	# or for the last given number of minutes
	if not jobids:
		tm = time.time()
		#if isinstance(updatedAfter, int):
		#	updatedAfter = dt.datetime.now() - dt.timedelta(minutes=updatedAfter)
		#elif updatedAfter is not None:
		if updatedAfter is None:
			updatedAfter = get_syncpoint()['updated_at']
		assert isinstance(updatedAfter, (dt.date, dt.datetime))

		jobids = qdb.jobquery_wait_retry(basicFields=['id','name'],
		                                 updatedAfter=updatedAfter, **kwargs)
		#print('\n'.join('{id} {name}'.format(**x) for x in jobids))

		jobids = [x['id'] for x in jobids if id not in (165977,)]
		print('qube_cache %s:  %i jobs in %s sec (updated after %s)'
		      % (dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S'),
		         len(jobids), round(time.time()-tm, 3), updatedAfter))
	if not jobids:
		qube_highest = qdb.execute_query('SELECT id FROM job ORDER BY id DESC LIMIT 1')
		set_syncpoint(dt.datetime.now(), qube_highest[0]['id'])
		return
	# Divide fetched job ids into `chunksize` number of jobs to process at a time
	chunks = [jobids[x:x+chunksize] for x in xrange(0, len(jobids), chunksize)]

	count_offset = 0
	start_sync = dt.datetime.now()
	for i, chunk in enumerate(chunks):
		# Get the actual Qube jobs in this chunk.
		tm = time.time()
		jobs = qb.jobinfo(id=chunk, agenda=True, subjobs=SAVE_CACHE)
		print('\nQUBE API: %i jobs in %s sec - (chunk %i of %i, %i total)'
		      % (len(chunk), round(time.time()-tm, 3), i+1, len(chunks), len(jobids)))

		# Update relevant columns in cache. On any job that is changed, dirty is
		# set to 1 in the cache table, so that we'll know they need more processing
		# by whichever script does whatever
		cache_job(jobs, count_offset=count_offset, total_count=len(jobids))
		count_offset += len(jobs)
		set_syncpoint(start_sync, chunk[-1])


if __name__=='__main__':
	if qshot.DEV:
		main(updatedAfter=UPDATED_AFTER)
	else:
		try:
			main(updatedAfter=UPDATED_AFTER)
		except Exception as err:
			print(repr(err))
			from qshot.lib.error_reporting import send_error_mail
			send_error_mail('Qube batchscript fail: qube_cache')
			raise type(err), err, sys.exc_info()[2]