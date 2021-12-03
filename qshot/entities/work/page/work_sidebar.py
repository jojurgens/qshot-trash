from qsix import *
import qshot
from qshot import odict, loggers, api
import qshot.config.tasks as config_tasks
import qshot.gui.sidebar.sidebar as sidebar
import qshot.gui.sidebar.sidebar_box2 as sidebar_box2
import qshot.gui.sidebar.sidebar_datebox as sidebar_datebox
import qshot.apps.fmsync.filemaker as fm
SHOW_QSHOT_ACTIVITIES = True
class SideBar(sidebar.SideBar):
	page_type = 'Work'
	_log = loggers.getLogger('qshot.SIDEBAR.SideBar(TaskWork)')

	def _boxConfig2018(self):
		pageConf = self.config_page
		fmHours = fm.get_hours(qshot_activities=SHOW_QSHOT_ACTIVITIES)

		##qsht_activities = []
		##qore_activities = []
		##if qshot.DEBUGMODE:
		##	# Arntzen: Whats the deal w some activites having name but not label
		##	for fh in fmHours:
		##		if fh['activity']['qs_entity_type']:
		##			qsht_activities.append(fh)
		##		else:
		##			qore_activities.append(fh)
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
		    'values': sorted(set([x['project_name'] for x in fmHours])),
		    'boxSuper': 'ListFilterBox',
			'height': 200
		}

		bx18['fm_activity_label'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Activity',
		    'values': sorted(set([x['activity_label']
								  for x in fmHours
								  if x['activity_label']])),
		    'boxSuper': 'ListFilterBox',
			'height': 300
		}

		##if qshot.DEBUGMODE:
		##	# Second box with filters for SAME column
		##	# Will need alias query in order to support querying on both - i done properly.
		##	# Too much hassle, so need to do some gui side magic to combine the values of both boxes
		##	bx18['fm_activity_label2'] = {
		##		'boxClass': sidebar_box2.ListFilterBox,
		##		'boxTitle': 'Qshot Activities',
		##		'values': sorted(set([x['activity_label'].capitalize()
		##							  for x in qsht_activities
		##							  if x['activity_label']])),
		##		'boxSuper': 'ListFilterBox',
		##		'height': 300,
		##		'boxCode': 'fm_activity_label'
		##	}

		bx18['fm_username'] = {
		    'boxClass': sidebar_box2.ListFilterBox,
		    'boxTitle': 'Users',
			'values': sorted(set([x['employee']['nickname']
								  for x in fmHours if x['employee']])),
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
			filters['filter_days'] = range(dayrange[0], dayrange[1]+1)
		elif dayrange[0]:
			filters['filter_days'] = range(dayrange[0], 32)
		elif dayrange[1]:
			filters['filter_days'] = range(1, dayrange[1]+1)

		#filters['use_test_db'] = tbf['useTestDatabase']
		filters['qshot_activities'] = SHOW_QSHOT_ACTIVITIES
		return filters