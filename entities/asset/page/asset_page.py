from qshot.gui.pages.entity_page import EntityPage
import qshot.gui.menus
from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)

class Page(EntityPage):
	page_type = 'Asset'
	_classes = EntityPage._classes.copy()
	_classes.update({
	    'ViewContextMenu': qshot.gui.menus.ViewContextMenu,
	    'ViewContextMenu_module': qshot.gui.menus
	})
	_config_page_specific = {
	    'auto_load': True,
	    'has_details': 'jj' in __file__,
	    'has_notes': True,
	    'has_sidebar': True,
	    'has_subtabs': True,
	    'thumbnailRatio': 1
	}
	__debug = register_logger(_LOGNAME).debug
