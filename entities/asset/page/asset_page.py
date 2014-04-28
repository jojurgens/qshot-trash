from qshot.gui.pages.entity_page import EntityPage
import qshot.gui.menus
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class Page(EntityPage):
	page_type = 'Asset'
	_config_overrides = {
	    'classes': {
	        'GridContextMenuX': qshot.gui.menus.ViewContextMenu,
	        'GridContextMenuX_module': qshot.gui.menus
	    },
	    'config': {
	        'auto_load': True,
	        'has_details': 'jj' in __file__,
	        'has_notes': True,
	        'has_sidebar': True,
	        'sidebar_width': 280,
	        'has_subtabs': True,
	        'grid_enableDrag': True,
	        'grid_enableDrop': 'FUCK NO2',
	        'config overrides hello': __file__,
	        'thumbnailRatio': 1
	    }
	}
	__debug = register_logger(_LOGNAME).debug
