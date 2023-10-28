from qshot import odict, loggers
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
from qshot.apps.qproject.qore_sync.qcock import qore_readers
from qshot.qsix import range2

SHOW_QSHOT_ACTIVITIES = True

class SideBar(sidebar.SideBar):
	page_type = 'Work'
	_log = loggers.getLogger('qshot.gui.SIDEBAR.SideBar(TaskWork)')

	def _boxConfig2018(self):
		fmHours = qore_readers.get_hours(qshot_activities=SHOW_QSHOT_ACTIVITIES)
		for fh in fmHours:
			if fh['activity_label']:
				if fh['activity']['qs_entity_type']:
					fh['activity_label'] = fh['activity_label'].upper()
				else:
					fh['activity_label'] = fh['activity_label'].capitalize()

		bx18 = odict()

		bx18['fm_project_name'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Project',
		    'values': sorted(set([x['project_name'] for x in fmHours
								  if x['project_name']])),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}

		bx18['fm_activity_label'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Activity',
		    'values': sorted(set([x['activity_label'] for x in fmHours
								  if x['activity_label']])),
		    'boxSuper': 'ListFilterBox',
			'height': 300
		}

		bx18['fm_username'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Users',
			'values': sorted(set([x['employee']['nickname']
								  for x in fmHours if x.get('employee', {}).get('nickname')])),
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

		tbf = self._toolBarWidgetsHackSchmack()
		dayrange = [None, None]
		if tbf['fromDateEnabled']:
			conds.extend([
				['sheet_year',  kw.larger_or_equal, tbf['fromDate'].year],
				['sheet_month', kw.larger_or_equal, tbf['fromDate'].month]])
			dayrange[0] = tbf['fromDate'].day

		if tbf['toDateEnabled']:
			conds.extend([
				['sheet_year',  kw.smaller_or_equal, tbf['toDate'].year],
				['sheet_month', kw.smaller_or_equal, tbf['toDate'].month]])
			dayrange[1] = tbf['toDate'].day

		if dayrange[0] and dayrange[1]:
			filters['filter_days'] = range2(dayrange[0], dayrange[1]+1)
		elif dayrange[0]:
			filters['filter_days'] = range2(dayrange[0], 32)
		elif dayrange[1]:
			filters['filter_days'] = range2(1, dayrange[1]+1)

		#filters['use_test_db'] = tbf['useTestDatabase']
		filters['qshot_activities'] = SHOW_QSHOT_ACTIVITIES
		return filters