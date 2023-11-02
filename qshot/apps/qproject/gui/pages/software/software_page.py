import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
from qshot import loggers
from qshot import constants as c
import qshot.gui.pages.tabs.tabpanel as tabpanel
from qshot.gui.pages.page_config import DefaultPageConfig

class LinkedSoftwareAssignmentsTab(tabpanel.PagePanel):
    _log = loggers.getLogger(__name__ + '.SoftwareAssignmentTab')

    def loadPanel(self, parentPageData, **secretArg):
        ids = [x['id'] for x in parentPageData]
        conditions = {
            'conditions': {
                'operator': 'all',
                'hello': 'SoftwareAssignment.loadPanel',
                'conditions': [['software_id', 'is', ids]],
            }
        }
        self.content.loadManager.gigaLoad(
            conditions, clear=False, caller='SoftwareAssignmentTab'
        )

class Page(entity_page.EntityPage):
    page_type = 'Software'
    _log = loggers.getLogger(__name__ + '.Page')

    _config_overrides = {
        c.PAGE_CLASSES: {c.QGRID_DEFAULT_MENU: qshot.gui.menus.ViewContextMenu},
        'pageConfig2017': DefaultPageConfig(
	        has_sidebar       = False,
	        has_right_sidebar = True,
	        auto_load         = True,
            addDataPanel      = True,
            rightTabs2023 = [(
                    'Assigned', {
                        'class': 'qshot.apps.qproject.gui.pages.software.software_page.LinkedSoftwareAssignmentsTab',
                        'trf_pageType': 'SoftwareAssignment',
                        'code': 'SoftwareAssignment',
                        'title': 'SoftwareAssignment',
                        #'icon': ima.icon2('fa.github'),
                        'trf_hello': '2dk3edw3329',
                    },
                )
            ]
        ),

	    'gridConfig2017': {
	        'thumbnailRatio': 1,
	        'gridConfig (page) hello': 'd2132',
	        'acceptDropXXX': True
	    },
    }
