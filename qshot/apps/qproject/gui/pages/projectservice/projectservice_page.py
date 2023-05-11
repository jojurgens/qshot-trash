import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
from qshot import loggers
from qshot import constants as c
import qshot.gui.pages.tabs.tabpanel as tabpanel
from qshot.gui.pages.page_config import DefaultPageConfig


class Page(entity_page.EntityPage):
    page_type = 'ProjectService'
    _log = loggers.getLogger(__name__ + '.Page')

    _config_overrides = {
        c.PAGE_CLASSES: {c.QGRID_DEFAULT_MENU: qshot.gui.menus.ViewContextMenu},
        'pageConfig2017': DefaultPageConfig(
	        has_sidebar       = False,
	        has_right_sidebar = False,
	        auto_load         =  True
        ),
    }
