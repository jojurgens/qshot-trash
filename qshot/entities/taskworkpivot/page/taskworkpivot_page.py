from qshot import loggers, constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.taskwork.page.taskwork_menu as menu

class Page(entity_page.EntityPage):
	page_type = 'TaskWorkPivot'
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 280,
	    },

	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: menu.ViewContextMenu
	    },
	    'gridConfig2017': {
	        'htmlHeaders': {'enabled': True, 'highlight': True}
	    }
	}