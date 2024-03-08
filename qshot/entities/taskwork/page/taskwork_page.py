import os, sys, datetime
from qshot import loggers

from qshot import constants as c
import qshot.entities.taskwork.page.taskwork_menu as menu
from qshot.gui.form import datatree

import qshot
import qshot.gui.pages.entity_page as entity_page
from qshot.gui.pages.page_config import DefaultPageConfig
from qshot import loggers
import qshot.gui.info
from qshot.entities.taskwork.page import taskwork_pivotpanel
import qshot.qt.spyder.icon_manager as ima

if qshot.TYPE_CHECKING:
	from qshot.entities._all import *

class Page(entity_page.EntityPage):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.Page')

	def __init__(self, *args, **kwargs):

		self._config_overrides = {
			'pageConfig2017': DefaultPageConfig(
				has_sidebar = True,
				sidebar_width = 300,
				auto_load = False,
				subtabs_tearoff = True,
				rightTabs2023 = [
					(
						'Data',
						{
							'class': datatree.DataTreeWidget,
							'code': 'datatree',
							'name': 'Data',
							'icon': "qicons.actions.edit_document",
						},
					),
				],
			),  # end pageConfig2017 / DefaultPageConfig
			c.PAGE_CLASSES: {
				c.QGRID_MENU: menu.ViewContextMenu
			}
		}
		if not kwargs.get('subTab'):
			self._config_overrides['pageConfig2017']['mainTabs2023'] = [
				# First tab doesn't serve much purpose yet, except we get the tab label
				# from it, but it's how it's supposed to work, I think...
				# This config is different than the rightTabs2023 - the latter doesnt make much sense, I think
				{
					'label': 'Day View',
					'icon': ima.icon2('clock-o'),  # "qicons.actions.edit_document",
				},
				{
					'label': 'Month View',
					'class': taskwork_pivotpanel.TaskWorkPivotPanel,
					#'trf_pageType': 'TaskWorkPivot',
					'icon': "qicons.actions.edit_document",
					'pageArgs': {
						'config_page': {'hoursPage': True, 'foo-barf-ding-dang-dong': 123},
						'gridConfig': {'hoursPage': True, 'yippeti-yappeti-boom-boom-boom': 456},
					}
				},
			]
		super(Page, self).__init__(*args, **kwargs)

	def buildPage(self, *args, **kwargs):
		super(Page, self).buildPage(*args, **kwargs)

		if qshot.TYPE_CHECKING: # typehint helpers
			self.toolBar = self.toolBar # type: taskwork_toolbar.ToolBar
			self.sidebar = self.sidebar # type: taskwork_sidebar.SideBar

	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()

		self.pageGrid.signal_gridSelectionChanged.connect(self.gridSelectionChanged)
		self.pageGrid.signal_dataLoaded.connect(self.gridSelectionChanged)
		if hasattr(self.toolBar, 'approveButtonClicked'):
			self.toolBar.approveButtonClicked.connect(self.approveSelected)

	def approveSelected(self):
		if 0:
			# Merge overlapping functionality
			from qshot.entities.qclock.page import qclock_page
			qclock_page.Page._setStatus
			qclock_page.Page.setTaskWorkStatus2

			from qshot.entities.taskwork.page import taskwork_page
			taskwork_page.Page.approveSelected

			from qshot.entities.taskworkpivot.page import taskworkpivot_page
			taskworkpivot_page.Page._setStatus

		from qshot.gui.pages.entity_grid_save_refactor import GRID_onDataChanged
		entities = []
		slected = self.selectedEntities()

		if slected:
			entities = qshot._entity_hash(slected)
		elif self.config_page.is_subtab:
			# It's okay to approve stuff without having selected it when doing it from the Time Logs sub panel
			user_task_month = [(x['user']['id'], x['task']['id'], x['month']) for x in self.entities()]
			user_date = [(x['user']['id'], x['date']) for x in self.entities()]

			if len(set(user_task_month)) == 1 or len(set(user_date)):
				entities = qshot._entity_hash(self.entities())

		if entities:
			args = {
				'column': 'status',
				'entities': entities,
				'hello': 3038,
				'value': 'apr'
			}
			GRID_onDataChanged(self.pageGrid, **args)
			self.pageGrid.viewManager.currentView.repaint()

			self.widget._editedHoursTempSignal.emit(self, args)

	def gridSelectionChanged(self, selectionData):
		if not self.config_page.is_subtab:
			text = qshot.gui.info.taskWorkSums(self.entities(), self.selectedEntities())
			self.toolBar.summaryLabel.setText(text)

if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.taskwork()

