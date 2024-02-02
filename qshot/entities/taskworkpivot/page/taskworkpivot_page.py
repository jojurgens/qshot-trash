import qshot
from qshot import api
from qshot import loggers, constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.taskwork.page.taskwork_menu as menu
from qshot.apps.qclock.config import columnkeys as ck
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


	def buildPage(self, *args, **kwargs):
		super(Page, self).buildPage(*args, **kwargs)


		if 0: # typehint helpers
			self.toolBar = self.toolBar # type: qshot.entities.taskworkpivot.page.taskworkpivot_toolbar.ToolBar
			self.sidebar = self.sidebar # type: qshot.entities.taskworkpivot.page.taskworkpivot_sidebar.SideBar
			self.pageGrid = self.pageGrid # type: qshot.entities.taskworkpivot.page.taskworkpivot_grid.PageGrid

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
		self.toolBar.approveButtonCLicked.connect(self.approveSelected)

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

	def approveSelected(self):
		rows = self.selectedEntities()
		if not rows:
			rows = self.entities()
			user_ids = [row['user']['id'] for row in rows]
			if len(set(user_ids)) > 1:
				self.app18.show_warning(
					'Can only batch approve one user at a time, unless specific rows are selected'
				)
				return
		ids = []
		days = []
		for row in rows:
			for day in row[ck.tpiv_dates].values():
				if day['id']:
					ids.append(day['id'])
					#days.append((row['task']['code'], day))
					days.append(day)
		from qshot.sql.model import TaskWork
		taskworks = TaskWork.find(TaskWork.id.in_(ids))
		for tw in taskworks:
			tw.status = 'apr'
		TaskWork.commit()
		for day in days:
			day['status'] = 'apr'

		self.reloadGridFromPage()

		taskworks

##		for row in rows:
##			for day in row[ck.tpiv_dates].values():
##				if day['id']:
##					taskwork = api.taskwork.find_or_create(
##						date = day['date'],
##						user = row['user']['id'],
##						project = row['project']['id'],
##						taskgroup = row['taskgroup']['id'],
##						task = row['task.id'],
##						return_type = 'declarative',
##						#commit = False
##					)

##		self.pageGrid.BATCH_APPROVE_BASJ(self.selectedEntities())

	def gridSelectionChanged(self, selectionData):
		text = qshot.gui.info.taskWorkSums(
		    self.entities(), self.selectedEntities()
		)
		self.toolBar.summaryLabel.setText(text)