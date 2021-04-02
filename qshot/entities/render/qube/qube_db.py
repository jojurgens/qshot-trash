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

import qb

##if qb.ENABLE_QUBE:
##	QB_TIME_EPOCH_OFFSET = qb.QB_TIME_EPOCH_OFFSET # 946702800
##	from qb.query import (MYSQL_DATE_FMT, QB_EPOCH, qb_jobStatus_id, qb_jobStatus_str,
##	                      qb_hostState_id, qb_hostState_str, qb_tallyOrder_id, qb_tallyOrder_str)
import MySQLdb
import MySQLdb.cursors
import qshot
from qshot import api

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

def execute_query(querystr, db='pfx'):
	"""Execute a database query directly. This will probably be deprecated for security reasons."""
	if not qb.ENABLE_QUBE:
		return []

	import psycopg2 as ps
	import psycopg2.extras as psx
	connection = ps.connect(user = "qubero",
	                        password = "ot5eXF751d2Nq9vdrcUa",
	                        host = "postgresql.qvisten.no",
	                        port = "50055",
	                        database = db)
	cursor = connection.cursor(cursor_factory=psx.DictCursor)
	cursor.execute(querystr)
	records = cursor.fetchall()
	cursor.close()

	for x in records:
		if 'status' in x and isinstance(x['status'],(int,long)):
			x['status'] = QUBE_STATUS.get(x['status'], x['status'])
	return records