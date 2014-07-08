from qshot.entities.shot.page.shot_page import *
import qshot.entities.scene.page.scene_menu as scene_menu



_LOGNAME = get_logname(__file__)

class Page(Page):
	page_type = 'Scene'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': scene_menu.ViewContextMenu,
	        'GridContextMenuX_module': scene_menu
	    },
	    'config': {
	        'viewLayout_box': True,
	        'viewLayout_card': True,
	        'has_toolbar': True,
	        'has_sidebar': True,
	        'has_details': False,
	        'has_subtabs': True,
	        'config overrides hello': __file__,
	        'sidebar_width': 280,
	        'gridConfig': {
	            'thumbnailRatio': 1.77777777
	        }
	    }
	}

	__debug = register_logger(_LOGNAME+'.Page').debug
	__critical = register_logger(_LOGNAME+'.Page').critical
	__signal = register_logger(_LOGNAME+'.Page.signals').warn


	def get_info(self):
		return ''