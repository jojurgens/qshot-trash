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

from qshot.programs.qube._qube_bootstrap import qb
if not hasattr(qb, 'MOCK'):
	QB_TIME_EPOCH_OFFSET = qb.QB_TIME_EPOCH_OFFSET # 946702800
	from qb.query import (MYSQL_DATE_FMT, QB_EPOCH, qb_jobStatus_id, qb_jobStatus_str,
		                  qb_hostState_id, qb_hostState_str, qb_tallyOrder_id, qb_tallyOrder_str)
import MySQLdb
import MySQLdb.cursors
import database_config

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

def execute_query(querystr, db='qube'):
	"""Execute a database query. Database name is usually 'qube' or 'pfx_dw'"""
	if hasattr(qb, 'MOCK'):
		return []
	db = MySQLdb.connect(host   = database_config.qube_hostname,
	                     port   = database_config.qube_port,
	                     user   = database_config.qube_user,
	                     passwd = database_config.qube_password,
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
	querystr = (("SELECT * FROM job WHERE name NOT LIKE '{}' AND status={}")
	            .format('%kutoppen: q019.0_s018.0%arnold)%', status('running')))
	jobs = execute_query(querystr)
	if jobs:
		text = ['q023.0_s013.0: %i Houdini sim job(s) are currently queued or running in Qube:' % len(jobs)]
		for j in jobs:
			text.append('    %s (%s)' % (j['name'], j['status']))
		print text.append('\nAre you sure you want to submit this shot?')
		print '\n'.join(text)