from qshot import constants as c
import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page


class Page(entity_page.EntityPage):
	page_type = 'GitLog'
	_config_overrides = {
	    'pageConfig2017': {
	        'has_sidebar': True,
	        'sidebar_width': 300
	    },
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: qshot.gui.menus.ViewContextMenu
	    },
	}

	#def _afterBuild(self):
	#	super(Page, self)._afterBuild()
	#	self.toolBar.hide()