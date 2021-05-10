from qshot.entities.shot.page.shot_page import *
import qshot.entities.scene.page.scene_menu as scene_menu
from qshot import loggers

class Page(Page):# EntityPage
	page_type = 'Scene'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': scene_menu.ViewContextMenu,
	        'GridContextMenuX_module': scene_menu
	    }
	}

	__log = loggers.getLogger(__name__+'.Page')
