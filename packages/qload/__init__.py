__version__ = '2.5'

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
QGRID = False # crash galore in Maya
