import os, sys
try:
	import qb
except ImportError:
	try:
		sys.path.append(r'C:\qvisten_pipeline\python\qube_api')
		import qb
	except ImportError:		
		sys.path.pop(-1)
		sys.path.append(os.path.dirname(__file__)+'/_qube_mock')
		import qb
	