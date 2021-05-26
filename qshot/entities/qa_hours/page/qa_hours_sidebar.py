from qsix import *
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


		bx18['project_name'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'project_id',
		    'values': self._getColumnValues('project name'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['activity_name'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Activity',
		    'values': self._getColumnValues('activity name'),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['qs_username'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'User',
		    'values': self._getColumnValues('qs_username'),
		    'boxSuper': 'ListFilterBox'
		}
		return bx18

	def _getColumnValues(self, colname):
		stuff = api.execute_query('SELECT `%s` FROM Qa_hours' % colname)
		return sorted(set([x[colname] for x in stuff]))