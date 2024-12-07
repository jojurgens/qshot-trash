import os, sys
if __name__=='__main__':
	# Add this version of Qshot to top of sys.path when running this file directly
	x = os.path.dirname(__file__)
	while not os.path.exists(x + '/_qshot_bootstrap.py'):
		x = os.path.dirname(x)
	sys.path.insert(1, x)

from qshot.apps.jobs.main import process_all_qshot_jobs

if __name__=='__main__':
	process_all_qshot_jobs(continuous=True)