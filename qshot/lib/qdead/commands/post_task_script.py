import sys
import socket

def __main__(obj, script_type):	
	print('post_task_script - host: %s, python: %s, executing script %s' 
		  % (socket.gethostname(), sys.executable, __file__))
	print('Disabled post_task_script')