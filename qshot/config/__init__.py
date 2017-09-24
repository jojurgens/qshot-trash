import qshot as _qshot
from qshot._config import *
# explicit imports, in order to keep track of what is actually used
from qshot._config import (drives, devoptions,
                           _set_color, _set_frame, _set_tooltip)
import qshot._config.status as status
import qshot._config.step as step

# ------------------------------------------------------------------------------
# Site (studio/facility/whatev) specific settings.
if _qshot.LOCATION == 'grini':
	# The Qvisten puppet studio
	from  qshot.config.site.qvisten_sm.default_projects import default_projects
else:
	from  qshot.config.site.qvisten.default_projects import default_projects

# --------------------------

# 3.0 STUFF, CLEAN LATER
import qshot._config.debugging as debugging
from qshot._config.status import NEW_STYLE_STATUSES
use_view_under_mouse = False

import qshot.configg.gui as gui
import qshot.configg.colors.dark as style

ASSTOOL_TEST = True
MULTI_GROUPING = False
DONT_PAINT_WHILE_MOUSE_DOWN = []