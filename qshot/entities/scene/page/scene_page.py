from qshot.entities.shot.page.shot_page import *
import qshot.entities.scene.page.scene_menu as scene_menu



_LOGNAME = get_logname(__file__)

class Page(Page):
	page_type = 'Scene'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': scene_menu.ViewContextMenu,
	        'GridContextMenuX_module': scene_menu
	    }
	}

	__log = register_logger(_LOGNAME+'.Page')


	def get_info(self):
		return ''