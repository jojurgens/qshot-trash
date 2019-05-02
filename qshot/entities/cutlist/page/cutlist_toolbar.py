import qshot.entities.shot.page.shot_toolbar as shot_toolbar

from qshot.loggers2 import getLogger, getLogName
_LOGNAME = getLogName(__file__)

class ToolBar(shot_toolbar.ToolBar):
	page_type = 'PlayItem'
	__debug = getLogger(_LOGNAME+'.ToolBar').debug