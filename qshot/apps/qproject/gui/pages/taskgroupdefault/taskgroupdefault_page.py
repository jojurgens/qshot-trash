import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
from qshot import loggers
from qshot import constants as c
import qshot.gui.pages.tabs.tabpanel as tabpanel
from qshot.gui.pages.page_config import DefaultPageConfig
import qshot.apps.qproject.gui.pages.taskgroupdefault.taskgroupdefault_menu as menu


class LinkedActivitiesTab(tabpanel.PagePanel):
    _log = loggers.getLogger(__name__ + '.LinkedActivitiesTab')

    def loadPanel(self, parentPageData, **secretArg):
        ids = [x['id'] for x in parentPageData]
        conditions = {
            'conditions': {
                'operator': 'all',
                'hello': 'LinkedActivitiesTab.loadPanel',
                'conditions': [['taskgroupdefault_id', 'is', ids]],
            }
        }
        self.content.loadManager.gigaLoad(
            conditions, clear=False, caller='LinkedActivitiesTab'
        )


class Page(entity_page.EntityPage):
    page_type = 'TaskGroupDefault'
    _log = loggers.getLogger(__name__ + '.Page')

    _config_overrides = {
        'pageConfig2017': DefaultPageConfig(
            has_sidebar = True,
            has_right_sidebar = True,
            sidebar_width = 300,
            auto_load = True,
            addDataPanel = True,
            rightTabs2023 = [
                (
                    'Activities',
                    {
                        'class': 'qshot.apps.qproject.gui.pages.taskgroupdefault.taskgroupdefault_page.LinkedActivitiesTab',
                        'trf_pageType': 'TaskGroup',
                        'code': 'taskgroups',
                        'title': 'Activities',
                        'icon': "qicons.actions.edit_document",
                        'trf_hello': '2dk23939',
                    }
                )
            ]
		), # pageConfig2017 / DefaultPageConfig

        c.PAGE_CLASSES: {
            c.QGRID_DEFAULT_MENU: menu.ViewContextMenu
        },
    }
