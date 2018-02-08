import os, sys, time
tm = time.time()

# ------------------------------------------------------------------------------
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------


try:
	import qb
except:
	sys.path.insert(0, r'C:\qvisten_pipeline\python\qube_api')
	import qb

QB_TIME_EPOCH_OFFSET = qb.QB_TIME_EPOCH_OFFSET # 946702800
from qb.query import (MYSQL_DATE_FMT, QB_EPOCH, qb_jobStatus_id, qb_jobStatus_str,
                      qb_hostState_id, qb_hostState_str, qb_tallyOrder_id, qb_tallyOrder_str)
import MySQLdb
import MySQLdb.cursors
import qshot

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


def time_to_datetime(job):
	'''Converts qube timestamps to datetime. Also calculates total CPU time'''
	# Old version from qube_jobinfo.py - probably implemented elsewher as well
	# Proably deprecated version in c:\qvisten_pipeline\qshot-dev\qshot\gui\datatypes\qube_render.py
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
	"""Execute a database query. Username and password is the same as for
	Qshot' database on QMan, database name is usually 'qube' or 'pfx_dw'"""
	dbconfig = qshot.database_config
	dbconfig.init('qube_db.execute_query')
	db = MySQLdb.connect(host   = dbconfig._mysql_hostname,
	                     port   = dbconfig._mysql_port,
	                     user   = dbconfig._mysql_user,
	                     passwd = dbconfig._mysql_password,
	                     db     = db,
	                     cursorclass = MySQLdb.cursors.DictCursor)
	cursor = db.cursor()
	cursor.execute(querystr)
	result = cursor.fetchall()
	cursor.close()
	result = list(result)
	for x in result:
		if 'status' in x and isinstance(x['status'],(int,long)):
			x['status'] = QUBE_STATUS.get(x['status'], x['status'])
	return result



if __name__=='__main__':
	# C:\qvisten_pipeline\python\qube_api\qb\__init__.py
	name = '%elias: Houdini_sim q023.0_s013.0%'
	jobs = execute_query(("SELECT * FROM job WHERE name LIKE '{name}'"
	                      " AND status NOT IN (16,32,48)").format(name=name))
	if jobs:
		text = ['q023.0_s013.0: %i Houdini sim job(s) are currently queued or running in Qube:' % len(jobs)]
		for j in jobs:
			text.append('    %s (%s)' % (j['name'], j['status']))
		print text.append('\nAre you sure you want to submit this shot?')
		print '\n'.join(text)