import glob

import qshot.gui.menus
import qshot.gui.pages.entity_page as entity_page
from qshot import loggers
from qshot import constants as c
import qshot.gui.pages.tabs.tabpanel as tabpanel
from qshot.gui.pages.page_config import DefaultPageConfig
import qshot.apps.qproject.gui.pages.tidsbanken.tidsbanken_menu as menu


class LinkedActivitiesTab(tabpanel.PagePanel):
	_log = loggers.getLogger(__name__ + '.LinkedActivitiesTab')

	def loadPanel(self, parentPageData, **secretArg):
		ids = [x['id'] for x in parentPageData]
		conditions = {
            'conditions': {
                'operator': 'all',
                'hello': 'LinkedActivitiesTab.loadPanel',
                'conditions': [['TidsBanken_id', 'is', ids]],
            }
        }
		self.content.loadManager.gigaLoad(
            conditions, clear=False, caller='LinkedActivitiesTab'
        )


class Page(entity_page.EntityPage):
	page_type = 'TidsBanken'
	_log = loggers.getLogger(__name__ + '.Page')

	_config_overrides = {
        'pageConfig2017': DefaultPageConfig(
            has_sidebar = False,
            has_right_sidebar = True,
            sidebar_width = 300,
            auto_load = True,
            addDataPanel = True,
            #rightTabs2023 = [
            #    (
            #        'Activities',
            #        {
            #            'class': 'qshot.apps.qproject.gui.pages.TidsBanken.TidsBanken_page.LinkedActivitiesTab',
            #            'trf_pageType': 'TaskGroup',
            #            'code': 'taskgroups',
            #            'title': 'Activities',
            #            'icon': "qicons.actions.edit_document",
            #            'trf_hello': '2dk23939',
            #        }
            #    )
            #]
		), # pageConfig2017 / DefaultPageConfig

        c.PAGE_CLASSES: {
            c.QGRID_DEFAULT_MENU: menu.ViewContextMenu
            },
    }


from qshot.gui.pages.tabs.tabpanel import PagePanel

class TidsbankenPanel(PagePanel):
	_log = loggers.getLogger(__name__+'.TaskWork_TidsBanken')
	_csvData = None

	def loadPanel(self, parentPageData, secretArg=''):
		if not self._csvData:
			from qshot.programs.tidsbanken.tidsbanken import hent_alle_forpulte_data
			self.__class__._csvData = hent_alle_forpulte_data()
		parentSelection = self.parentSelectedEntities()

		if parentSelection:
			#from qshot.apps.qproject.gui.pages.tidsbanken.tidsbanken_load import doDangDang
			#doDangDang(self, parentSelection, self._csvData)
			self.content.loadManager.gigaLoad({
                'conditions': {
                    'conditions': [
                        ['date', 'is', parentSelection[0]['date']],
                        ['ansatt_id', 'is', parentSelection[0]['user.tb']]
                        ],
                    'operator': 'and'
                }
            })
		else:
			self.content.clear()

_csvData = None
def doDangDang(filters):
	"""Filters may be

	{'conditions': {'conditions': [['date', 'is', datetime.date(2023, 10, 4)],
                               ['ansatt_id', 'is', 10L]],
                'operator': 'and'}}

	"""
	global _csvData
	if not _csvData:
		from qshot.programs.tidsbanken.tidsbanken import hent_alle_forpulte_data
		_csvData = hent_alle_forpulte_data()
	date = filters['conditions']['conditions'][0][2]
	user_tb = filters['conditions']['conditions'][1][2]
	datstr = date.strftime('%b %d')
	key = (datstr, user_tb)
	if key in _csvData['flatt']:
		return _csvData['flatt'][key]
	else:
		return []
#_csvData = _csvData[:10]
