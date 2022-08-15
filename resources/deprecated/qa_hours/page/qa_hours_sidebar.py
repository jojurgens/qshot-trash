from __future__ import absolute_import

from qshot import odict, loggers, api
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox

class SideBar(sidebar.SideBar):
	page_type = 'Qa_hours'
	_log = loggers.getLogger('qshot.SIDEBAR.SideBar(TaskWork)')

	def _boxConfig2018(self):
		pageConf = self.config_page

		bx18 = odict()


		bx18['username'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'User',
		    'values': self._getColumnValues('username'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['project_name'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Project',
		    'values': self._getColumnValues('project_name'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['activity_label'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Category',
		    'values': self._getColumnValues('activity_label'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['activity_name'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Activity',
		    'values': self._getColumnValues('activity_name'),
		    'boxSuper': 'ListFilterBox'
		}
		return bx18

	def _getColumnValues(self, colname):
		stuff = api.execute_query('SELECT `%s` FROM Qa_hours' % colname)
		return sorted(set([x[colname] for x in stuff if x[colname]]))

	def getSidebarFilters(self, caller=''): # overridden by task_sidebar
		from qshot.api import Keywords as kw

		filters = super(SideBar, self).getSidebarFilters(caller)
		if filters:
			conds = filters['conditions']['conditions'][0]['conditions']
		else:
			filters = {'conditions': {'conditions': [{'operator': 'all', 'conditions': []}]}} # trust me, this has been refactored in another branch
			conds = filters['conditions']['conditions'][0]['conditions']

		tbf = self._toolBarWidgetsHackSchmack()
		if tbf['fromDateEnabled']:
			conds.extend([
				['sheet_year',  kw.larger_or_equal, tbf['fromDate'].year],
				['sheet_month', kw.larger_or_equal, tbf['fromDate'].month]])

		if tbf['toDateEnabled']:
			conds.extend([
				['sheet_year',  kw.smaller_or_equal, tbf['toDate'].year],
				['sheet_month', kw.smaller_or_equal, tbf['toDate'].month]])
		if conds==[]:
			return []
		return filters