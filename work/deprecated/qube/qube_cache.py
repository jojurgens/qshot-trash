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
 * Runs arnie.extract_arnold_info_from_agenda() in order to extract max cpu
   use and total memory peak values
"""
from __future__ import print_function
from __future__ import division
from future.utils import raise_
import os, sys, time, imp
import datetime as dt
import argparse
from qshot.qsix import long
from qshot.qsix import map2

DRY_RUN = False
SYNCPOINT_GROUP = 'qube_cache-1.1'

if __name__=='__main__':
	from . import _qube_bootstrap
	_qube_bootstrap.qshot_bootstrap()
	UPDATED_AFTER = _qube_bootstrap.fuck_this_shit(SYNCPOINT_GROUP, DRY_RUN)

import _qb as qb
from . import qube_db as qdb
import qshot
from qshot import api
from qshot import Path
import qshot.programs.qube.util as qutil
from . import qube_db as qdb
from . import arnold_info as arnie


SAVE_CACHE = True
AGENDA = True


def cache_job(qube_jobs, count_offset=0, total_count=0, print_all=False):
	"""
	Create new jobs in cache, then run ``update_jobcache() on given jobs
	(both new and existing entries)``
	"""
	tm = time.time()
	# Fetch any jobs already cached in the renderjob table
	cached_jobs, cached_jobs_query = _fetch_qshot_renderjobs(qube_jobs)

	# Create new jobs in cache
	new_jobs = _insert_new_jobs_in_cache(qube_jobs, cached_jobs)
	# --------------------------------------------------------------------------

	if new_jobs:
		# Get jobs again from RenderJob table - including newly inserted ones (lazy bastard)
		cached_jobs = api.execute_query(cached_jobs_query)
		cached_jobs = dict((x['id'],x) for x in cached_jobs)

	for i, qjob in enumerate(qube_jobs):
		##if i > 0 and i % 1000 == 0:
		##	# Print every now and then
		##	print('\n%i/%i - %i/%s' % (i+1,len(qube_jobs), qjob['id'],qjob['name']))
		# Sync cachedjob data to qubejob
		if qjob['id'] not in cached_jobs:
			# wtf 2020-01-27
			print('%i not found in cached jobs' % qjob['id'])
			continue
		cached_job = cached_jobs[qjob['id']] # failed 2019-01-07
		if print_all:
			print('%i of %i: %s / %s'
			       % (i+count_offset, total_count, qjob['id'], qjob['name']))
		update_jobcache(qjob, cached_job, not print_all)

def _fetch_qshot_renderjobs(qube_jobs):
	""" Fetch any jobs already cached in Qshot's RenderJob table """
	ids = [x['id'] for x in qube_jobs]
	cached_jobs_query = ("SELECT * FROM renderjob WHERE id IN (%s)"
                        % ','.join(map2(str,ids)))
	cached_jobs = api.db._select(cached_jobs_query)
	cached_jobs = dict((x['id'], x) for x in cached_jobs)
	return cached_jobs, cached_jobs_query

def _insert_new_jobs_in_cache(qube_jobs, cached_jobs):
	""" Create new jobs in cache"""
	new_jobs = False
	for qjob in qube_jobs:
		# Insert records in cache table for any new jobs that haven't previously been cached
		if qjob['id'] not in cached_jobs:
			qjob['name'] = qjob['name'].replace('\'', r"\'")
			statement = ("INSERT INTO `renderjob`"
		                 " (`id`, `name`, `user`, `groups`, `dirty`, `complete`)"
		                 " VALUES ({id},'{name}','{user}','{groups}', 1, 0)").format(**qjob)
			statement = statement.replace("'None'",'NULL').replace(' None,','NULL,')
			print(statement.replace('VALUES ','\n    VALUES ')+'\n')
			if not DRY_RUN:
				api.db._insert(statement, scoped_session=False, commit=True)
			new_jobs = True
	return new_jobs

def update_jobcache(qjob, cjob, print_jobname=False):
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
	_update_tally(qjob, cjob, print_jobname=print_jobname)
	setvalue(qjob, cjob, 'status', print_jobname=print_jobname)
	setvalue(qjob, cjob, 'lastupdate', print_jobname=print_jobname)

	if SAVE_CACHE:
		pickle_job(qjob)

	# Get Arnold info
	if 'arnold' in qjob['name']:
		_extract_agenda_info(qjob, cjob, print_jobname)

def _extract_agenda_info(qjob, cjob, print_jobname=False):
	# read each agenda entry on job and extract a few things from the log highlights
	arninfo = arnie.extract_arnold_info_from_agenda(qjob)
	jobname = ('%i/%s: ' % (qjob['id'], qjob['name'])) if print_jobname else ''
	if arninfo:
		if cjob['peak'] != arninfo['highest_peak'] and arninfo['highest_peak'] not in (None,-1, 0):
			statement = (("UPDATE renderjob SET peak={highest_peak}"
		                  " WHERE id={id};").format(**arninfo))
			print(('    {jobname}Change peak on job {id} from {old_peak} to {highest_peak}')
		          .format(jobname=jobname,
			              old_peak=cjob['peak'],
			              old_cpu=cjob['cpu_use'], **arninfo))
			if not DRY_RUN:
				api.db._update(statement, scoped_session=False, commit=True)

		if cjob['cpu_use']!=arninfo['highest_cpu_use'] and arninfo['highest_cpu_use'] not in (None,-1, 0):
			statement = (("UPDATE renderjob SET cpu_use={highest_cpu_use}"
		                  " WHERE id={id};").format(**arninfo))
			print(('    {jobname}Change cpu_use on job {id} from {old_cpu} to {highest_cpu_use}: ')
		          .format(jobname=jobname,
			              old_peak=cjob['peak'],
			              old_cpu=cjob['cpu_use'], **arninfo))
			if not DRY_RUN:
				api.db._update(statement, scoped_session=False, commit=True)


def setvalue(qjob, cjob, k, qube_column='', cache_column='', print_jobname=False):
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

		jobname = ('%i/%s: ' % (qjob['id'], qjob['name'])) if print_jobname else ''
		print('    {jobname}Change `{ck}` from {old} to {new}'
		       .format(jobname=jobname,
		               ck=ck, old=old_value, new=new_value))

		if not DRY_RUN:
			api.db._update(statement, scoped_session=False, commit=True)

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
	if 'package' in jobdata:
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
		cache = Path(r'\\STORAGE01\pipeline\pipeline\resources\qube_cache\%i\%i.pickle'
		             % (int(round(jobdata['id']//1000)*1000), jobdata['id']))
		try:
			cache.write(jobdata, pickle=True)
		except Exception as err:
			cache = Path(r'S:\pipeline\resources\qube_cache\%i\%i.pickle'
						 % (int(round(jobdata['id']//1000)*1000), jobdata['id']))
			cache.write(jobdata, pickle=True)


def _update_tally(qjob, cjob, print_jobname=False):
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
			print('    TALLY MISMATCH {jobid} {k} agenda: {ag}, tally: {tally}'
			       .format(jobid=qjob['id'], k=k, ag=qjob['todotally'][k], tally=tally[k]))
			tally # breakpoint

	for k in ('waiting', 'running', 'fucked', 'complete'):
		if tally[k] != cjob[k]:
			statement = (("UPDATE renderjob SET %s='%s', dirty=1"
					      " WHERE id=%i;") % (k , tally[k], qjob['id']))
			if not DRY_RUN:
				api.db._update(statement, scoped_session=False, commit=True)

			jobname = ('%i/%s: ' % (qjob['id'], qjob['name'])) if print_jobname else ''
			print('    {jobname}Change `{k}` from {old} to {new} on job'
			       .format(jobname = jobname,
			               k=k, old=cjob[k], new=tally[k]))


def run(jobids=None, updatedAfter=None, chunksize=100,
        print_all=True, set_syncpoint=True, **kwargs):
	"""
	Save various info about Qube jobs in Qshot's RenderJob table.
	Either pass list of jobs/job ids, or use ``updatedAfter`` to specify a
	date or number of seconds.
	"""
	# FixMe: Exact same code for getting jobs in qube_cache and arnold_info
	# FixMe: Should yield job chunks
	start_sync = dt.datetime.now() # this is set as the new syncpoint in db
	jobids = jobids[:] if jobids else None

	# First get ids only from qb.query for jobs updated after given data,
	# or for the last given number of minutes
	if not jobids:
		tm = time.time()
		#if isinstance(updatedAfter, int):
		#	updatedAfter = dt.datetime.now() - dt.timedelta(minutes=updatedAfter)
		#elif updatedAfter is not None:
		if updatedAfter is None:
			updatedAfter = qdb.get_syncpoint(SYNCPOINT_GROUP)['updated_at']
		assert isinstance(updatedAfter, (dt.date, dt.datetime))
		print('Updating jobs that have changed since %s' % updatedAfter)

		jobids = qdb.jobquery_wait_retry(basicFields=['id','name', 'lastUpdate'],
		                                 updatedAfter=updatedAfter, **kwargs) # fixme:make this a generator in qbd
		#print('\n'.join('{id} {name}'.format(**x) for x in jobids))
		jobids = sorted(jobids, key=lambda j: j['lastupdate'])
		jobids = [x['id'] for x in jobids if id not in (165977,)]
		print('qube_cache %s:  %i jobs in %s sec (updated after %s)'
		      % (dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S'),
		         len(jobids), round(time.time()-tm, 3), updatedAfter))

	if not jobids and set_syncpoint:
		qube_highest = qdb.get_latest_job()
		qdb.set_syncpoint(SYNCPOINT_GROUP, start_sync,
		                  qube_highest['id'], commit=not DRY_RUN)
		return

	# Divide fetched job ids into `chunksize` number of jobs to process at a time.

	# We used to only fetch the ids first, then loop through chunks of ids
	# and get all data here - to not hammer the db too much. But the
	# basicFields argument is gone in Qube 7, which means we now must get
	# jobdata twice in order to fetch agendas and subjobs
	chunks = [jobids[x:x+chunksize] for x in xrange(0, len(jobids), chunksize)]

	count_offset = 0
	for i, chunk in enumerate(chunks):
		# Get the Qube jobs in this chunk AGAIN, but now with agenda and subjobs.
		tm = time.time()
		jobs = qb.jobinfo(id=chunk, agenda=True, subjobs=SAVE_CACHE)
		print('\nQUBE API: %i jobs in %s sec - (chunk %i of %i, %i total)'
		      % (len(chunk), round(time.time()-tm, 3), i+1, len(chunks), len(jobids)))

		# Update relevant columns in cache. On any job that is changed, dirty is
		# set to 1 in the cache table, so that we'll know they need more processing
		# by whichever script does whatever
		cache_job(jobs, count_offset=count_offset, total_count=len(jobids),
		          print_all=print_all) # [j['name'] for j in jobs]
		count_offset += len(jobs)
		if set_syncpoint:
			qdb.set_syncpoint(SYNCPOINT_GROUP, start_sync,
				              chunk[-1], commit=not DRY_RUN)
main = run

if __name__=='__main__':
	# usage: qube_cache.py [-h] [-minutes MINUTES] [-hours HOURS] [-days DAYS]
	#  [-date DATE] [-print_all PRINT_ALL]
	#  [-set_syncpoint SET_SYNCPOINT]
	ARGS = qutil._date_argparse()

	if qshot.DEV:
		main(updatedAfter = UPDATED_AFTER,
		     print_all = ARGS.print_all,
		     set_syncpoint = ARGS.set_syncpoint)
	else:
		try:
			main(updatedAfter = UPDATED_AFTER,
		     print_all = ARGS.print_all,
		     set_syncpoint = ARGS.set_syncpoint)
		except Exception as err:
			print(repr(err))
			from qshot.lib.error_reporting import send_error_mail
			send_error_mail('Qube batchscript fail: qube_cache')
			raise_(type(err), err, sys.exc_info()[2])