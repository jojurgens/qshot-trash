import time, sys, os
from socket import gethostname

# modify sys.path for this Python session, so that this version of qshot will load
here = os.path.dirname(os.path.dirname(__file__))
for i, p in enumerate(sys.path):
	if 'qshot' in p and p!=here:
		sys.path[i] = here
		break

import qshot.gui.main

if __name__=='__main__':
	try:
		rollbar = qshot.attach_rollbar()
		qshot.gui.main.main()
	except Exception as err:
		qshot.gui.main.main()