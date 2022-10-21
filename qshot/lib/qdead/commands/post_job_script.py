import sys
import pprint
import socket
from qshot.qsix import reload

try:
	if r'\\qfile02\repository\custom\qdead' not in sys.path:
		sys.path.insert(1, r'\\qfile02\repository\custom\qdead')
	from qdead.api import qapi_rest 
	if sys.version_info.major==3:
		from importlib import reload
	reload(qapi_rest)
except Exception as err:
	print('Importing qapi_rest failed')
	print(repr(err))
	qapi_rest = None

def __main__(obj, script_type):	
	print('post_job_script - host: %s, python: %s, executing script %s' 
		  % (socket.gethostname(), sys.executable, __file__))
	
	if not qapi_rest:
		print('Deadline causing problems again - aborting post_job_script...')
		return
	
	job = obj.GetJob()
	try:
		result = qapi_rest.request('qdead/set_status', 
								   {'event': 'post_job_script',
									'id': job.ID})
		pprint.pprint(result)
	except Exception as err:
		print(repr(err))