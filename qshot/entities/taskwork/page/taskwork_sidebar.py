from qshot.qsix import *
from qshot import odict, loggers, api
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_seqlist as sidebar_seqlist
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox

class SideBar(sidebar.SideBar):
	page_type = 'TaskWork'
	_log = loggers.getLogger('qshot.SIDEBAR.SideBar(TaskWork)')

	def _boxConfig2018(self):
		pageConf = self.config_page

		bx18 = odict()

		bx18['projectname'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Project',
		    'values': self._getProjects(),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['date'] = {
		    'boxClass': sidebar_datebox.DateBox,
		    'boxTitle': 'Date',
		    'what': 'date'
		}

		bx18['username'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Users',
		    'values': self._getUsers(),
		    'boxSuper': 'ListFilterBox'
		}

		bx18['step'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Steps',
		    'values': self._getSteps(),
		    'boxSuper': 'ListFilterBox'
		}
		return bx18

	def _getSteps(self):
		stepconfigs = config_tasks.get_steps_all()
		all_steps = api.execute_query('SELECT step FROM TaskWork')
		steps = []
		for st in sorted(set([st['step'] for st in all_steps])):
			conf = stepconfigs.get(st)
			if conf:
				steps.append(conf)
		return steps

	def _getUsers(self):
		users = api.execute_query('SELECT username FROM TaskWork')
		return sorted(set([x['username'] for x in users]))

	def _getProjects(self):
		users = api.execute_query('SELECT projectname FROM TaskWork')
		return sorted(set([x['projectname'] for x in users]))

	def getSidebarFilters(self, caller=''): # overridden by task_sidebar
		return super(SideBar, self).getSidebarFilters(caller)
		#msg = '%s-SideBar.get_filters() - called from %s' \
		#    % (self.config_page['page_type'], caller)
		#self._log.debug(msg)
		#return sbf.getSidebarFilters(self, caller)
