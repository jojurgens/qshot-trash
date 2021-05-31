import qshot.entities.shot.page.shot_toolbar as shot_toolbar

from qshot import loggers

class ToolBar(shot_toolbar.ToolBar):
	page_type = 'PlayItem'
	_log = loggers.getLogger(__name__+'.ToolBar')