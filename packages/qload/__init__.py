# -*- coding: utf-8-*-

__version__ = '4.1-beta1'

def launch():
	from .manage import launch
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

SCAN_SNAPSHOT_DIR = True
GET_RID_OF_OLD_GUI_CRAP_CLASS = True
DEPR_OLD = True
HIDE_OLD = True

# Just to be on the safe side...
try:
	import studio
	studio.add_qsnap()
	studio.add_qtemplates()
	studio.add_qcam()
except:
	pass