import qshot.gui.pages.entity_page as entity_page
from qshot.gui.pages.page_config import DefaultPageConfig


class Page(entity_page.EntityPage):
	page_type = 'Role'

	_config_overrides = {
        'pageConfig2017': DefaultPageConfig(
            has_sidebar = False,
            sidebar_width = 250,
            auto_load = True,
            addDataPanel = True
		)
    }


