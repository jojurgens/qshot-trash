from qshot.entities.shot.page.shot_page import *
import qshot.entities.scene.page.scene_menu as scene_menu
import qshot.loggers2 as _loggers


_LOGNAME = _loggers.getLogName(__file__)

class Page(Page):# EntityPage
	page_type = 'Scene'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': scene_menu.ViewContextMenu,
	        'GridContextMenuX_module': scene_menu
	    }
	}

	__log = _loggers.getLogger(_LOGNAME+'.Page')
