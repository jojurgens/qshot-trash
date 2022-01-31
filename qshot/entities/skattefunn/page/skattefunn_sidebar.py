from qsix import *
from qshot import odict, loggers
from qshot.api import GigaCache
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_box_projex as sidebar_box_projex
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
import qshot.apps.fmsync.filemaker as fm


class SideBar(sidebar.SideBar):
	page_type = 'Skattefunn'
	_log = loggers.getLogger('qshot.SIDEBAR.SideBar(Skattefunn)')

	def _boxConfig2018(self):
		pageConf = self.config_page

		bx18 = odict()

		bx18['project'] = {
		    #'boxClass': sidebar_box2.ListFilterBox,
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Project',
		    'values': GigaCache.get_columnvalues('Skattefunn', 'project'),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}

		bx18['ac_label'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Activity',
		    'values': GigaCache.get_columnvalues('Skattefunn', 'ac_label'),
		    'boxSuper': 'ListFilterBox',
			'height': 300
		}

		bx18['username'] = {
		    'boxClass': sidebar_box_projex.XTreeFilterBox,
		    'boxTitle': 'Users',
			'values': GigaCache.get_columnvalues('Skattefunn', 'username'),
		    'boxSuper': 'ListFilterBox',
			'height': 300
		}
		return bx18

	def getSidebarFilters(self, caller=''): # overridden by task_sidebar
		from qshot.api import Keywords as kw

		filters = super(SideBar, self).getSidebarFilters(caller)
		if filters:
			conds = filters['conditions']['conditions'][0]['conditions']
		else:
			filters = {'conditions': {'conditions': [{'operator': 'all', 'conditions': []}]}} # trust me, this has been refactored in another branch
			conds = filters['conditions']['conditions'][0]['conditions']

		#tbf = self._toolBarWidgetsHackSchmack()
		#dayrange = [None, None]
		#if tbf['fromDateEnabled']:
		#	conds.extend([
		#		['date',  kw.larger_or_equal, tbf['fromDate']],
		#		#['month', kw.larger_or_equal, tbf['fromDate'].month]
		#	])
		#	#dayrange[0] = tbf['day'].day
        #
		#if tbf['toDateEnabled']:
		#	conds.extend([
		#		['date',  kw.smaller_or_equal, tbf['toDate'].year],
		#		#['month', kw.smaller_or_equal, tbf['toDate'].month]
		#	])
		#	#dayrange[1] = tbf['day'].day
        #
		#if dayrange[0] and dayrange[1]:
		#	filters['filter_days'] = range(dayrange[0], dayrange[1]+1)
		#elif dayrange[0]:
		#	filters['filter_days'] = range(dayrange[0], 32)
		#elif dayrange[1]:
		#	filters['filter_days'] = range(1, dayrange[1]+1)
        #
		#filters['use_test_db'] = tbf['useTestDatabase']
		if filters=={'conditions': {'conditions': [{'conditions': [], 'operator': 'all'}]}}:
			return {}
		return filters