import os, sys, time
import datetime as dt
tm = time.time()

# ------------------------------------------------------------------------------
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot.programs.qube._qb as qb

if qb.ENABLE_QUBE:
	QB_TIME_EPOCH_OFFSET = qb.QB_TIME_EPOCH_OFFSET # 946702800
	from qb.query import (MYSQL_DATE_FMT, QB_EPOCH, qb_jobStatus_id, qb_jobStatus_str,
	                      qb_hostState_id, qb_hostState_str, qb_tallyOrder_id, qb_tallyOrder_str)
import MySQLdb
import MySQLdb.cursors
import qshot
import qshot.sql.helpers as sqh

QUBE_STATUS = {
    336: 'running',
    272: 'blocked',
     16: 'complete',
    320: 'pending',
      5: 'suspended',
     32: 'failed',
     48: 'killed',
      8: 'waiting',
      9: 'unknown',
     10: 'warning',
     325: 'badlogin',
     'running':   336,
     'blocked':   272,
     'complete':   16,
     'pending':   320,
     'suspended':   5,
     'failed':     32,
     'killed':     48,
     'waiting':     8,
     'unknown':     9,
     'warning':    10,
     'badlogin':   325,
}

def status(x):
	return QUBE_STATUS[x]

def time_to_datetime(job):
	"""Converts qube timestamps to datetime. Also calculates total CPU time.

	This is a very basic old function. There's a more advanced one in
	qube_jobinfo3, which also does agendas.
	"""
	timings = {}
	timings['timesubmit'] = dt.datetime.fromtimestamp(job['timesubmit'])
	timings['timestart'] = dt.datetime.fromtimestamp(job['timestart'])
	timings['timecomplete'] = dt.datetime.fromtimestamp(job['timecomplete'])
	if job['status'] in ('complete', 'failed', 'killed', 'badlogin'):
		timings['timetotal'] = timings['timecomplete'] - timings['timestart']
	else:
		timings['timetotal'] = dt.datetime.now() - timings['timestart']
	return timings


def execute_query(querystr, db='qube'):
	"""Execute a database query. Database name is usually 'qube' or 'pfx_dw'"""
	if not qb.ENABLE_QUBE:
		return []
	dbconfig = qshot.database_config
	dbconfig.init('qube_db.execute_query') # huh?
	if hasattr(qb, 'MOCK'):
		return []
	try:
		db = MySQLdb.connect(host   = dbconfig.qube_hostname,
			                 port   = dbconfig.qube_port,
			                 user   = dbconfig.qube_user,
			                 passwd = dbconfig.qube_password,
			                 db     = db,
			                 cursorclass = MySQLdb.cursors.DictCursor)
	except:
		if qshot.DEV:
			raise RuntimeError('Could not connect to Qube db')
		else:
			return []
	cursor = db.cursor()
	cursor.execute(querystr)
	result = cursor.fetchall()
	cursor.close()
	result = list(result)
	for x in result:
		if 'status' in x and isinstance(x['status'],(int,long)):
			x['status'] = QUBE_STATUS.get(x['status'], x['status'])
	return result


def find(*args, **kwargs):
	if not qb.ENABLE_QUBE:
		return []
	agenda, subjobs = kwargs.pop('agenda', None), kwargs.pop('subjobs', None)
	if agenda or subjobs:
		jobids = qb.query.jobinfo(basicFields=['id'], *args, **kwargs)
		if jobids:
			return qb.query.jobinfo(filters={'id': [j['id'] for j in jobids]},
			                        agenda=agenda, subjobs=subjobs)
		else:
			return []
	else:
		return qb.query.jobinfo(*args, **kwargs)
_qube_find = find

# get running agendas - maybe not completely correct?
##job_ids=qb.jobinfo(status='running', fields=['id'])
##jobs=qb.jobinfo(id=[j['id'] for j in job_ids], agenda=True)
##agendas = []
##for j in jobs:
##	agendas.extend([ag for ag in j['agenda'] if ag['status']=='running'])
##print(len(agendas))

def jobquery_wait_retry(timeout=10, retry_rate=1, *args, **kwargs):
	"""
	Every now and then, `qb.query.jobinfo()` will fail when attempting to query
	a job that hasn't been fully written to db yet. I don't have any
	reproducible cases, unfortunately, but when running certain batch jobs that
	hammer the database like crazy, I've sometimes gotten errors on the very
	last job that has just been submitted while the script was running, as it
	doesn't appear to have all expected database fields filled yet.

	This may happen with ``qb.jobinfo()`` as well, but I'm not sure about that

	This function will retry the query after ``retry_rate`` seconds
	have passed, until the ``timeout`` treshold (given in seconds) have been
	exceeded.

	Should report this bug to PipelineFx
	"""
	if args:
		raise qshot.exc.ArgumentError('Only keyword arguments, please')
	try:
		return qb.query.jobinfo(**kwargs)
	except Exception as err:
		print repr(err)
		i = 0
		while i < timeout:
			time.sleep(retry_rate)
			i += retry_rate
			try:
				return qb.query.jobinfo(**kwargs)
			except Exception as err:
				print repr(err)
	# Try one last time.
	return	qb.query.jobinfo(**kwargs)


def get_syncpoint(group, scoped_session=False): # 424987L
	activity = sqh.execute(("SELECT * FROM activity"
	                       " WHERE project_id=-1 AND `group`='%s'") % group,
	                       precommit=not scoped_session,
	                       scoped_session=scoped_session)

	if activity:
		return activity[-1]
	else:
		stmnt = ("INSERT INTO `activity` (`group`, `code`, `name`, `text`, `created_at`, `updated_at`, `retired`, `project_id`)"
		         " VALUES ('{0}','sync_point','Qube Sync point', '', '{1}', '{1}', 0, -1)"
		         ).format(group, (dt.datetime.now()-dt.timedelta(minutes=15)).strftime('%Y-%m-%d %H:%M:%S'))
		sqh.execute(stmnt)
		return get_syncpoint(group, scoped_session=scoped_session)

def set_syncpoint(group, date, qube_id=None, commit=True):
	activity = get_syncpoint(group)
	updated_at = date.strftime('%Y-%m-%d %H:%M:%S')
	if qube_id:
		text = 'Synced to %i at %s' % (qube_id, updated_at)
	else:
		text = 'Synced at %s' % updated_at
	stmnt = ("UPDATE Activity SET `text`='%s', updated_at='%s' WHERE id=%i"
	         % (text, updated_at, activity['id']))
	if commit:
		sqh.execute(stmnt, precommit=False, scoped_session=True)
	print stmnt


def set_syncpoint2(group, date, text, commit=True):
	stmnt = ("INSERT INTO `activity` (`group`, `code`, `name`, `text`, `created_at`, `updated_at`, `retired`, `project_id`)"
             " VALUES ('{0}','sync_point','Qube Sync point', \"{1}\", '{2}', '{2}', 0, -1)"
             ).format(group, text,
	                  (dt.datetime.now()-dt.timedelta(minutes=15)).strftime('%Y-%m-%d %H:%M:%S'))
	sqh.execute(stmnt)

#565778

if __name__=='__main__':
	sp1 = get_syncpoint('qube_cache')
	sp2 = get_syncpoint('syncpoint')
	spb = get_syncpoint('syncpoint')

	name = '%elias: Houdini_sim q023.0_s013.0%'
	jobs = execute_query(("SELECT * FROM job WHERE name LIKE '{name}'"
	                      " AND status NOT IN (16,32,48)").format(name=name))
	if jobs:
		text = ['q023.0_s013.0: %i Houdini sim job(s) are currently queued or running in Qube:' % len(jobs)]
		for j in jobs:
			text.append('    %s (%s)' % (j['name'], j['status']))
		print text.append('\nAre you sure you want to submit this shot?')
		print '\n'.join(text)
