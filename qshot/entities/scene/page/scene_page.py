from qshot import constants as c
from qshot.entities.shot.page.shot_page import *
import qshot.entities.scene.page.scene_menu as scene_menu
from qshot import loggers

class Page(Page):# EntityPage
	page_type = 'Scene'

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: scene_menu.ViewContextMenu
	    }
	}

	__log = loggers.getLogger(__name__+'.Page')
