import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
from qshot import loggers
from qshot import constants as c

class Page(entity_page.EntityPage):
	page_type = 'TaskGroupDefault'
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    c.PAGE_CLASSES: {c.QGRID_DEFAULT_MENU: qshot.gui.menus.ViewContextMenu},
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 300,
			'auto_load': True
	    }
	}