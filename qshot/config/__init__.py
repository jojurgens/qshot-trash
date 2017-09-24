from qshot._config import *
from qshot._config import _set_color, _set_frame, _set_tooltip
from qshot._config._default_projects import default_projects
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

### explicit imports, in order to keep track of what is actually used
from qshot._config import drives, devoptions


##from qshot._config import _set_color, _set_frame, _set_tooltip
#import qshot._config.status as status
##import qshot._config.step as step
###import qshot._config.tasks as tasks
##from qshot._config._default_projects import default_projects
####
####import qshot.configg.gui as gui
####import qshot.configg.colors.dark as style
####
####
####CHECKABLE_TAGCOMBO = True
####PRINT_SETTING_DATA = False