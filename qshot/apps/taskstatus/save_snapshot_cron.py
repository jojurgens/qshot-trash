import time
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp,time
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
# ------------------------------------------------------------------------------


import qshot.apps.taskstatus.shot_status as shot_status
while 1:
	shot_status.main('elias')
	shot_status.main('knerten4')
	time.sleep(3600)
