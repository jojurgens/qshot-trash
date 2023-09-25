import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
from qshot.gui.form import datatree
from qshot import loggers
from qshot import constants as c
from qshot.gui import menus
from qshot.gui.pages.page_config import DefaultPageConfig


class Page(entity_page.EntityPage):
    page_type = 'SoftwareAssignment'
    _log = loggers.getLogger(__name__ + '.Page')

    _config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: menus.ViewContextMenu
	    },
        'pageConfig2017': DefaultPageConfig(
            has_sidebar = True,
            sidebar_width = 250,
            auto_load = True,
            addDataPanel = True,
        ),
    }
