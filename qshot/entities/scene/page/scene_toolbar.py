from qshot.entities.shot.page.shot_toolbar import *
_LOGNAME = getLogName(__file__)

class ToolBar(ToolBar):
	page_type = 'Scene'

	__debug = getLogger(_LOGNAME+'.ToolBar').debug