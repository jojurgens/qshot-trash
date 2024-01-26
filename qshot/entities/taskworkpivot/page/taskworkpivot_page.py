import qshot
from qshot import loggers, constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.taskwork.page.taskwork_menu as menu
if qshot.TYPE_CHECKING:
	import qshot.entities.taskworkpivot.page.taskworkpivot_toolbar as twptb

class Page(entity_page.EntityPage):
	page_type = 'TaskWorkPivot'
	_log = loggers.getLogger(__name__+'.Page')


	def __init__(self, *args, **kwargs):
		self._config_overrides = {
		    c.PAGE_CLASSES: {
		        c.QGRID_MENU: menu.ViewContextMenu
		    },
		    'gridConfig2017': {
		        'htmlHeaders': {'enabled': True, 'highlight': True},
		        'defaultGrouping': 'username',
		        'overrideSavedGrouping': True
		    }
		}
		if (kwargs.get('config_page') or {}).get('foo-barf-ding-dang-dong'):
			self._config_overrides['gridConfig2017']['defaultGrouping'] = ''
			self._config_overrides['gridConfig2017'].pop('overrideSavedGrouping')
 		super(Page, self).__init__(*args, **kwargs)

	def _isQAdminPage(self):
		return self.config_page.get('foo-barf-ding-dang-dong')

	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()
		if not self._isQAdminPage():
			toolbar = self.toolBar # type: twptb.ToolBar

			# too tightly coupled: refactor later
			toolbar.monthSelector.monthSelectorChanged.connect(
				lambda y, m: self.loadManager.gigaLoad(caller='toolBar.flt_search_text')
			)
		self.pageGrid.signal_gridSelectionChanged.connect(self.gridSelectionChanged)
		self.pageGrid.signal_dataLoaded.connect(self.gridSelectionChanged)

	def getPageFilters(self, *x, **xx):
		if self._isQAdminPage():
			return super(Page, self).getPageFilters()

		from dateutil.relativedelta import relativedelta
		toolbar = self.toolBar # type: twptb.ToolBar
		date = toolbar.monthSelector.currentMonth()
		return {
            "conditions": [{
                    "conditions": [
	                    ["date", "larger_or_equal", date],
                           ["date","smaller_or_equal", date + relativedelta(day=31),
                        ]
                    ],
                    "operator": "all",
                },
                ["user_id", "is", qshot.LoggedInUser.id],
            ],
            "operator": "all",
        }

	def gridSelectionChanged(self, selectionData):
		text = qshot.gui.info.taskWorkSums(
		    self.entities(), self.selectedEntities()
		)
		self.toolBar.summaryLabel.setText(text)