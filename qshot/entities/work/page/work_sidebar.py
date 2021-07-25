from qsix import *
from qshot import odict, loggers, api
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
import qshot.apps.fmsync.filemaker as fm

class SideBar(sidebar.SideBar):
	page_type = 'Work'
	_log = loggers.getLogger('qshot.SIDEBAR.SideBar(TaskWork)')

	def _boxConfig2018(self):
		pageConf = self.config_page
		fmHours = fm.get_hours()

		bx18 = odict()

		bx18['fm_project_name'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Project',
		    'values': sorted(set([x['project_name'] for x in fmHours])),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['fm_activity_label'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Activity',
		    'values': sorted(set([x['activity_label'].capitalize()
								  for x in fmHours
								  if x['activity_label']])),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}

		bx18['fm_username'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Users',
			'values': sorted(set([x['employee']['nickname']
								  for x in fmHours if x['employee']])),
		    'boxSuper': 'ListFilterBox',
			'height': 300
		}

		bx18['date'] = {
		    'boxClass': sidebar_datebox.DateBox,
		    'boxTitle': 'Date',
		    'what': 'date'
		}

		bx18['day'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Day',
		    'values': map(str, range(1, 32)),
		    'boxSuper': 'ListFilterBox'
		}
		bx18['month'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Month',
		    'values': map(str, range(1, 13)),
		    'boxSuper': 'ListFilterBox'
		}

		return bx18

	def getSidebarFilters(self, caller=''): # overridden by task_sidebar
		filters = super(SideBar, self).getSidebarFilters(caller)
		filters['FILEMAKER_SHITHACK'] = self.checkBox_FILEMAKER_SHITHACK.isChecked()
		return filters