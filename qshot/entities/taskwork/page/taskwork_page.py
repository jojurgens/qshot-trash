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

		if 0: # typehint helpers
			self.toolBar = self.toolBar # type: taskwork_toolbar.ToolBar
			self.sidebar = self.sidebar # type: taskwork_sidebar.SideBar

	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()

		self.pageGrid.signal_gridSelectionChanged.connect(self.gridSelectionChanged)
		self.pageGrid.signal_dataLoaded.connect(self.gridSelectionChanged)
		if hasattr(self.toolBar, 'approveButtonCLicked'):
			self.toolBar.approveButtonCLicked.connect(self.approveSelected)

	def approveSelected(self):
		from qshot.gui.pages.entity_grid_save_refactor import GRID_onDataChanged
		slected = self.selectedEntities()

		args = {
			'column': 'status',
			'entities': qshot._entity_hash(slected),
			'hello': 3038,
			'value': 'apr'
		}
		GRID_onDataChanged(self.pageGrid, **args)


	def gridSelectionChanged(self, selectionData):
		if not self.config_page.is_subtab:
			text = qshot.gui.info.taskWorkSums(self.entities(), self.selectedEntities())
			self.toolBar.summaryLabel.setText(text)

	def _command_delegator(self, what, args):
		if what=='created_taskwork':
			qshot.RAISE_HELL('Oops, thought this was deprecated...')
			ids = [x['id'] for x in args['work']]
			assert qshot.constants.QGRID_UPDATEROWS
			if not self.ENTITY_LIST2:# reloadRefactor
				self.reloadGridFromPage(include_ids=ids,
										select_rows=ids)# reloadRefactor
			else:
				self.pageGrid._gridUpdateRows(args['work'], insertNew=True,
											  caller='TaskWork.'+what)# reloadRefactor
				###except AttributeError:
				###	try:
				###		self._updateGridRowsFromPage([args['work']],
				###									 caller='TaskWork.'+what)
				###	except:
				###		# A whole bunch of incompatibility issues that we'll deal
				###		# with when everything else is stable
				###		self.reloadGridFromPage(include_ids=ids,
				###								select_rows=ids)
				##if args['new']:
				##	# Temp fix for refreshing model after inserting or updating row
				##	self.pageGrid._onDisplayDataBuilt(self.pageGrid.DATA)
				# reloadRefactor
				"""
				self.reloadGridFromPage(include_ids = ids,
										select_rows = ids)
				self.pageGrid.scrollToById(ids)
				"""
				##self.pageGrid.scrollToById(ids)
				##self.pageGrid._slectRowsById(ids, emitSelectionChanged=True)
		else:
			super(Page, self)._command_delegator(what, args)




if __name__=='__main__':
	import qshot.application
	qshot.application.EntityWindow.taskwork()

