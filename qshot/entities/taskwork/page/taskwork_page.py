import os, sys, datetime
from qshot import loggers

from qshot import constants as c
import qshot.entities.taskwork.page.taskwork_menu as menu
import qshot.entities.taskwork.page.taskwork_datatree as datatree

import qshot
import qshot.gui.pages.entity_page as entity_page
from qshot import loggers
from qshot.gui.info import taskworkSummaryJallaballa
from qshot.entities.taskwork.page import taskwork_pivotpanel
import qshot.qt.spyder.icon_manager as ima


class Page(entity_page.EntityPage):
	page_type = 'TaskWork'
	_log = loggers.getLogger(__name__+'.Page')

	_config_overrides = {
		'pageConfig2017': {
			'has_sidebar': True,
			'sidebar_width': 300,
			'mainTabs2023': [
				# First tab doesn't serve much purpose yet, except we get the tab label
				# from it, but it's how it's supposed to work, I think...
				# This config is different than the rightTabs2023 - the latter doesnt make much senmse, I think
				{
					#'class': taskwork_details_temp.TaskWorkPivotPanel,
					#'trf_pageType': 'TaskWorkPivot',
					'label': 'Hours View',
					'icon': ima.icon2('clock-o')#"qicons.actions.edit_document",
				},
				{
						'label': 'Month View',
						'class': taskwork_pivotpanel.TaskWorkPivotPanel,
						#'trf_pageType': 'TaskWorkPivot',
						'icon': "qicons.actions.edit_document",
					},

			],

			'rightTabs2023': [
				#(
				#	'Form',
				#	{
				#		'class': 'form.Form',
				#		'trf_pageType': 'TaskGroup',
				#		'trf_hello': 'f3fqf',
				#		'code': 'version',
				#		'name': 'Form',
				#		'icon': 'qicons.actions.edit_document',
				#	},
				#),
				(
					'Data',
					{
						'class': datatree.SearchListWidget,
						'trf_pageType': 'Position',
						'trf_hello': 'f3fqf',
						'code': 'version',
						'name': 'Data',
						'icon': "qicons.actions.edit_document",
					},
				),
			],
		},
		c.PAGE_CLASSES: {c.QGRID_MENU: menu.ViewContextMenu},
	}
	def __init__(self, *args, **kwargs):
		super(Page, self).__init__(*args, **kwargs)

	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()

		self.pageGrid.signal_gridSelectionChanged.connect(self.gridSelectionChanged)
		self.pageGrid.signal_dataLoaded.connect(self.gridSelectionChanged)

	def gridSelectionChanged(self, selectionData):
		if not self.config_page.is_subtab:
			text = taskworkSummaryJallaballa(self.entities(), self.selectedEntities())
			self.toolBar.summaryLabel.setText(text)

	def _command_delegator(self, what, args):
		if what=='submit_to_qore':
			from qshot.apps.qclock_old.qclock_gui import submit_to_core
			slected = self.selectedEntities()[0]
			def callback():
				if hasattr(self.app18.window, 'showPopupThing'):
					self.showAppMessage('popup', '', 'Synced hours to Qore')
				else:
					self.showAppMessage('info', 'SyncaDoodleDey', 'Synced hours to Qore')

				#self.reloadGridFromPage()
			submit_to_core(self.widget, slected['user_id'],
						   slected['date'], None, callback,
						   ('Do you want to submit the following entries for user %s on %s'
							% (slected['username'], slected['date'].strftime('%B %d'))))
		elif what=='created_taskwork':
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

