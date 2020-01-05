__version__ = '2.5'

def launch():
	from manage import launch
	return launch()

# A lot of crashing started happening when auto selecting first row in grid after load
_CRAZYCRASH = True
SHOW_EXTRA_STUFF = False
SHOW_SHOTS = False

import qshot
API3 = qshot.DEV
API_ASSERT = qshot.DEV
SHOW_SUBTABS = True
