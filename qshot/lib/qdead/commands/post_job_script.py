import sys
import socket
from qshot.qsix import reload

WHAT = 'post_job_script'

try:
	qdead_root = r'\\qfile02\repository\custom\qdead'
	if '-dev' in __file__:
		qdead_root += '-dev'
	if qdead_root not in sys.path:
		sys.path.insert(1, qdead_root)
		
	from qdead.commands import pre_post_shared
	if sys.version_info.major==3:
		from importlib import reload
	reload(pre_post_shared)
	
except Exception as err:
	print('Deadline just being a wanker as usual')
	print(repr(err))
	pre_post_shared = None
		

def __main__(obj, script_type):	
	print(WHAT + '- host: %s, python: %s, executing script %s' 
		  % (socket.gethostname(), sys.executable, __file__))
	job = obj.GetJob()
	if pre_post_shared:
		pre_post_shared.submit_request(WHAT, 'qdead/set_status', job)