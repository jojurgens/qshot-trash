# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

import qshot.gui.history
if __name__=='__main__':
	if len(sys.argv)>1:
		qshot.gui.history.show_history('Task', True, sys.argv[1])	
	else:
		qshot.gui.history.show_history('Task', True, 'odd')