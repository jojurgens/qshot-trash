__version__ = '3.0-alpha1'

def launch():
	from manage import launch
	return launch()

# A lot of crashing started happening when auto selecting first row in grid after load
_CRAZYCRASH = True
SHOW_EXTRA_STUFF = False
SHOW_SHOTS = False

import qshot
API3 = False
API_ASSERT = False
CHECK_FILE = True
SHOW_SUBTABS = True
QGRID = 'whenVisible' # crash galore in Maya
