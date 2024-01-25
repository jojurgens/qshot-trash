from qshot import loggers, constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.taskwork.page.taskwork_menu as menu

class Page(entity_page.EntityPage):
	page_type = 'TaskWorkPivot'
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
	    c.PAGE_CLASSES: {
	        c.QGRID_MENU: menu.ViewContextMenu
	    },
	    'gridConfig2017': {
	        'htmlHeaders': {'enabled': True, 'highlight': True}
	    }
	}
	def __init__(self, *args, **kwargs):
		# This serves no purpose except it's a good place to set breakpoints
		super(Page, self).__init__(*args, **kwargs)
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