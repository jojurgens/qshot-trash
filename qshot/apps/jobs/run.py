import os, sys, time

if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

from qshot.sql.helpers import execute_query
from qshot.apps.jobs.whole_shitbang import process_qshot_job

if __name__=='__main__':
	while True:
		querystr = "SELECT * FROM Job WHERE `status` = 'wtg' LIMIT 1"
		qshot_jobs = execute_query(querystr)
		if qshot_jobs:
			for qs_job in qshot_jobs:
				process_qshot_job(qs_job)
		else:
			time.sleep(5)