from qshot.entities.shot.page.shot_sidebar import *

import qshot.config as CONFIG
_LOGNAME = qshot.loggers2.getLogName(__file__)

# Shot
class SideBar(SideBar):
	page_type = 'Scene'

	__debug = qshot.loggers2.getLogger(_LOGNAME+'SideBar').debug
	__debug2 = qshot.loggers2.getLogger(_LOGNAME+'SideBar').debug