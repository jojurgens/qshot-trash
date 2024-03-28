import qshot
from qshot import loggers, constants as c
import qshot.gui.pages.entity_page as entity_page
import qshot.entities.taskworkpivot.page.taskworkpivot_menu as menu
import qshot.entities.qclock.page.qclock_page
from qshot.apps.qclock.config import columnkeys as _
from qshot.api import taskwork as api_taskwork
from qshot.api import taskwork_approval

if qshot.TYPE_CHECKING:
	import qshot.entities._all as enttypes

class Page(entity_page.EntityPage):
	page_type = 'TaskWorkPivot'
	_log = loggers.getLogger(__name__+'.Page')


	def __init__(self, *args, **kwargs):
		self._config_overrides = {

			#'pageConfig2017': {
			#	'has_sidebar': True,
			#	'sidebar_width': 300,
			#	'auto_load': True,
			#	'side_tabs': qshot.entities.qclock.page.qclock_page._qclockSidePanels(),
			#},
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

		if qshot.TYPE_CHECKING:
			self.toolBar  = self.toolBar   # type: enttypes.taskworkpivot_toolbar.ToolBar
			self.sidebar  = self.sidebar   # type: enttypes.taskworkpivot_sidebar.SideBar
			self.pageGrid = self.pageGrid  # type: enttypes.taskworkpivot_page.PageGrid

	def _isQAdminPage(self):
		return self.config_page.get('foo-barf-ding-dang-dong')

	def _init_slots_after_build(self):
		super(Page, self)._init_slots_after_build()
		if not self._isQAdminPage():
			toolbar = self.toolBar # type: twptb.ToolBar

			# too tightly coupled: refactor later
			toolbar.monthSelector.monthSelectorChanged.connect(
				lambda year, month: self.loadManager.gigaLoad(caller='toolBar.flt_search_text')
			)
			self.toolBar.hideZeroClicked.connect(
				lambda *x: self.loadManager.gigaLoad(caller='toolBar.hideZeroClicked')
			)
		self.pageGrid.signal_gridSelectionChanged.connect(self.gridSelectionChanged)
		self.pageGrid.signal_dataLoaded.connect(self.gridSelectionChanged)

		self.toolBar.approveButtonClicked.connect(self.setApproved)
		self.toolBar.submitButtonClicked.connect(self.submitToApproval)
		self.toolBar.clearButtonClicked.connect(self.clearApproval)

	def getPageFilters(self, *x, **xx):
		if self._isQAdminPage():
			return super(Page, self).getPageFilters()

		from dateutil.relativedelta import relativedelta
		toolbar = self.toolBar # type: twptb.ToolBar
		date = toolbar.monthSelector.currentMonth()
		if not date:
			return [['id', 'is', -1]]
		else:
			filters = [
				["date", "larger_or_equal", date],
				["date","smaller_or_equal", date + relativedelta(day=31)],
				["user_id", "is", qshot.LoggedInUser.id],
			]
			if self.toolBar.hideZero.isChecked():
				filters.append(['hours', 'larger', 0])
			return {
				"conditions": filters,
				"operator": "all",
			}

	if 0:
		# Merge overlapping functionality
		from qshot.entities.qclock.page import qclock_page
		qclock_page.Page._setStatus

		from qshot.entities.taskwork.page import taskwork_page
		taskwork_page.Page.approveSelected

		from qshot.entities.taskworkpivot.page import taskworkpivot_page
		taskworkpivot_page.Page._setStatus
		taskworkpivot_page.Page.submitToApproval

	def submitToApproval(self):
		rows = self._pageEntities()
		rows2 = taskwork_approval.convert_stupid_schema2_hoursPage(rows)
		valid, message = taskwork_approval.hours_page_message(rows2)

		if not valid:
			if not self.app18.window.showInfo(
				message = message,
				title = "Not much to do here'"
			):
				return
		else:
			if not self.app18.window.showQuestion(
				text = message + 'Are you sure you want to bla bla bla and so on?',
			    title = 'Submitarooni!',
			    moveToCursor = False,
			    exec_ = True
			):
				return

		entries_with_hours = [d for d in rows2 if d['hours']]
		taskwork_approval.submit_to_db(self, entries_with_hours, 'rev')

	def clearApproval(self):
		self._setStatus('tfix')

	def setApproved(self):
		self._setStatus('apr')

	def _setStatus(self, status):
		if 0:
			# Merge overlapping functionality
			from qshot.entities.qclock.page import qclock_page
			qclock_page.Page._setStatus

			from qshot.entities.taskwork.page import taskwork_page
			taskwork_page.Page.approveSelected

			from qshot.entities.taskworkpivot.page import taskworkpivot_page
			taskworkpivot_page.Page._setStatus
			taskworkpivot_page.Page._setStatus


		if not self.app18.window.showQuestion(
			text='Are you sure you want to bla bla bla and so on?',
			title='Just Chekin',
			exec_=True
		):
			return

		rows = self.selectedEntities()
		if not rows:
			rows = self._pageGridData()
			user_ids = [row['user']['id'] for row in rows]
			if len(set(user_ids)) > 1:
				self.app18.show_warning(
					'Can only batch approve one user at a time, unless specific rows are selected'
				)
				return
		ids = []
		days = []
		for row in rows:
			for day in row[_.tpiv_dates].values():
				if day['id']:
					ids.append(day['id'])
					days.append(day)

		from qshot.sql.model import TaskWork
		taskworks = TaskWork.find(TaskWork.id.in_(ids))
		for tw in taskworks:
			tw.status = status
		TaskWork.commit()
		for day in days:
			day['status'] = status

		self.reloadGridFromPage()

##		for row in rows:
##			for day in row[_.tpiv_dates].values():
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

	def gridSelectionChanged(self, *x):
		# FixMe: This isnt called when changing rows with the arrow keys
		selected = self.selectedEntities()
		summaryText = qshot.gui.info.taskWorkSums(
		    self._pageGridData(), selected
		)

		if not selected:
			selectionText = ''
		elif len(selected) > 1:
			selectionText = '<font color=grey><br>Multiple Selected</font>'
		else:
			selectionText = (
				u'<font color=lightgrey>{project[name]}<br>'
				u'{taskgroup[label]} - {user[shortname]}'
				.format(**self.selectedEntities()[0])
			)
		self.toolBar.setSummaryLabels(summaryText, selectionText)

	def zeroSelected(self): # type: (list[tp.QClockRow]) -> None
		from qshot.sql.model import TaskWork
		rows = self._pageSelectedEntities()
		zero = []
		for row in rows:
			for date in sorted(row['dates']):
				day = row['dates'][date]
				if day['hours'] and day['status'] not in ('chk', 'apr'):
					zero.append(day['id'])
		for tw in TaskWork.find(TaskWork.id.in_(zero)):
			tw.hours = 0
			tw.status = ''
		TaskWork.commit()

		rowIds = [row['id'] for row in rows]
		self.reloadGridFromPage(include_ids=rowIds, select_rows=rowIds)
##					self.syncer._weekview_edited(
##						what='hours', daystr=daystr, value=0, rows=[row]
##					)
##					self.window.newGui.grid.VIEW.repaint()

