from qshot.entities.shot.page.shot_page import *
import qshot.entities.cut.page.cut_menu as cut_menu



_LOGNAME = get_logname(__file__)

class Page(Page):
	page_type = 'Cut'

	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': cut_menu.ViewContextMenu,
	        'GridContextMenuX_module': cut_menu
	    },
	    'config': {
	        'auto_load123': True,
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
	def set_step(self, x):
		pass

	def load(self, *args, **kwargs):
		self.GRID.load()

