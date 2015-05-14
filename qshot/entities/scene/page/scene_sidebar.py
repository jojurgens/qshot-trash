from qshot.entities.shot.page.shot_sidebar import *

import qshot._config as CONFIG
_LOGNAME = qshot.loggers.get_logname(__file__)

# Shot
class SideBar(SideBar):
	page_type = 'Scene'

	__debug = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__debug2 = qshot.loggers.register_logger(_LOGNAME+'SideBar').debug
	__critical = qshot.loggers.register_logger(_LOGNAME+'SideBar').critical
	__signal = qshot.loggers.register_logger(_LOGNAME+'SideBar.signals').warn