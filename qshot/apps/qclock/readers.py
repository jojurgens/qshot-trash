"""
Fetches data from both Qore and Qshot and combines the results into
one format that is used for display in QClock's WeekView. This code is
kind of ugly, and will remain so, since we're deprecating Qore and
spending more time on it than absolutely necessary is just wasted effort
"""

import qshot
import qshot.lib.helpers as h
import datetime as dt
from qshot import icons2 as qicons
from qshot.icons2 import Icon
from qshot import api
from qshot import constants as c
from qshot.sql import model as m
from qshot.apps.fmsync import filemaker as fm
import qshot.qt.spyder.icon_manager as ima

FM_HOURS_QUERY = """
SELECT hr.*,
       empl.shortname  AS `fm_employee.name`,
       empl.firstname  AS `fm_employee.firstname`,
       empl.middlename AS `fm_employee.middlename`,
       empl.lastname   AS `fm_employee.lastname`,
       empl.shortname  AS `fm_employee.shortname`,
       empl.nickname   AS `fm_employee.nickname`,
       empl.id         AS `fm_employee.id`,

       ac.id             AS `activity.id`,
       ac.Name           AS `activity.name`,
       ac.label          AS `activity.label`,
       ac.number         AS `activity.number`,
       ac.ended_task     AS `activity.ended_task`,
       ac.category_label AS `activity.category_label`,
       ac.qs_entity_type AS `activity.qs_entity_type`,
       ac.qs_asset_type  AS `activity.qs_asset_type`,
       ac.qs_step        AS `activity.qs_step`,

       pr.code     AS `fm_project.code`,
       pr.name     AS `fm_project.name`,
       pr.campaign AS `fm_project.campaign`,
       pr.status   AS `fm_project.status`,
       pr.type     AS `fm_project.type`,
       pr.state    AS `fm_project.state`
FROM `qa_hours` AS hr
    LEFT JOIN `qa_employees_safe` AS empl ON  empl.id = hr.sheet_employee_id
    LEFT JOIN `qa_projects`       AS pr   ON  pr.id   = hr.project_id
    LEFT JOIN `qa_activities`     AS ac   ON  ac.id   = hr.sheet_activity_id
""".strip().strip()

def get_fm_hours(conditions=None, get_qshot_users=True, get_qshot_projects=None,
			  qshot_activities=False, use_test_db=False):
	"""
	Get mega list of all hours from Filemaker, with names merged in from
	qa_employees_safe and qa_activities. Add Qshot user records where match found
	"""
	# Always recycle connection
	fm.reconnect_fm()

	querystr = FM_HOURS_QUERY
	if conditions:
		# Use Qshot's SqlAlchemy query bulder for filters, and then cobble the
		# compiled query together with the query we'll execute on Filemaker's database
		api_query = api.QuerySet('Qa_hours',
		                         secret_argument='fm_hours',
		                         conditions=conditions)
		api_querystr = api_query.format_query()
		api_clause = api_querystr.split('WHERE ')[-1].split('ORDER BY')[0].strip()

		querystr += '\n  WHERE %s' % api_clause.replace('`Qa_hours`.', 'hr.')

	if not qshot_activities:
		querystr +=  "\n    AND " if conditions else "\n   WHERE "
		querystr += ("(qs_entity_type IS NULL OR qs_entity_type ='')"
					 "\n    AND (qs_step IS NULL OR qs_step='')")

	fmhours = fm.execute_fm_query(querystr, use_test_db=use_test_db)

	if get_qshot_users:
		qs_users = {x['fm']: qshot._entity_hash(x)
		            for x in api._gui_find('User', [['fm', 'is_not', None]])}
	if get_qshot_projects:
		qs_projects = {x['fm']: qshot._entity_hash(x)
		               for x in api._gui_find('Project', [['fm', 'is_not', None]])}

	fmhours2 = []
	for fh in fmhours:
		## massage fm data before converting to Row entries
		#fh2 = {k: fh[k] for k in ('activity_label', 'activity_name',
		#                         'created',  'id')}
		#fh2['qore_days'] = {}
		#for i in range(1,32):
		#	fh2['qore_days']['sheet_day']
		#
		#{k: fh[k] for k in fh.keys() if k.startswith('sheet_day')
		#fh2['qore_columns_im_not_sure_about'] = \
	    ##    {k: fh[k] for k in ('activity_type', 'billable', 'approve_hr',
	    ##                        'approve_pm', 'approve_user', )}
		###fh2['year'] =
        #
		assert fh['sheet_activity_id'] == fh['activity.id']
		assert fh['sheet_employee_id'] == fh['fm_employee.id']
		fh2 = {}
		for k, v in fh.items():
			if '.' in k:
				key, subkey = k.split('.')
				fh2.setdefault(key, {})
				fh2[key][subkey] = v
			else:
				# Sam's stupid column naming
				if ' ' in k:
					fh2[k.replace(' ', '_')] = v
				else:
					fh2[k] = v
			#fh2.update({k: fh[k] for k in ('activity_label', 'activity_name',
			#                               'created',  'id')})
			#fh2['qore_columns_im_not_sure_about'] = \
			#    {k: fh[k] for k in ('activity_type', 'billable', 'approve_hr',
			#                        'approve_pm', 'approve_user', )}

		if get_qshot_users:
			fh2['qshot_user'] = qs_users.get(fh['sheet_employee_id'], {})
		if get_qshot_projects:
			fh2['qshot_project'] = qs_projects.get(fh['project_id'],{})
		fh2['code'] = (u'{sheet_year}/{sheet_month} - {project_name} - '
					   u'{fm_employee[nickname]} - {activity_label}'
					   .format(**fh2))
		#fh2['code'] = 's'
		fmhours2.append(fh2)
	return fmhours2


def get_fm_week(user_fm, week, hide_empty=False):
	"""The main Qore reader for data that will be shown in the Week View."""
	# FIXME: Weeks that contain two months
	# DONTFIXME: The year 2022 is hard coded here. If we're still using this
	#            module in 2023, we've failed miserably
	week_start = h.days_in_week(2022, week)[0]
	dates = [week_start + dt.timedelta(days=d) for d in range(7)]
	days = [d.day for d in dates]
	day_names = ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')

	if dates[0].month == dates[6].month:
		month = dates[0].month
	else:
		month = [dates[0].month, dates[6].month]

	filters = {
	    'conditions': [
	        {'_hello': u'wfqf2w3',
	         'conditions': [['sheet_employee_id', 'is', user_fm],
	                        ['sheet_year', 'is', 2022],
	                        ['sheet_month', 'is', month]],
	         'operator': 'all'}]}
	fm_hours = get_fm_hours(filters,
							qshot_activities=False,
							get_qshot_projects=True,
							get_qshot_users=False)

	qore_rows = []
	for fmhr in fm_hours: # fmhr = fm_hours[0]
		entry = {k: fmhr[k] for k in ['id', 'activity', 'activity_label',
		                              'activity_name', 'code', 'created',
		                              'fm_employee', 'fm_project', 'qshot_project']}
		entry['projectname'] = fmhr['fm_project']['name']

		entry['qore_columns_im_not_sure_about'] = \
		    {k: fmhr[k] for k in ['sheet_flag',  'imported_hours', 'payment_type',
		                          'activity_number', 'activity_type', 'approve_hr',
		                          'approve_pm', 'approve_user', 'billable',
		                          'days_locked']}
		entry['dates'] = dict(zip(day_names, dates))
		entry['days'] = []
		for i in range(7):
			entry['days'].append({
				'date': dates[i],
				'day': days[i],
				'name': day_names[i],
				'hours': float(fmhr['sheet_day_%i' % days[i]] or 0),
				'comment': fmhr['sheet_day_%i_text' % days[i]],
			})
			entry[day_names[i]] =  float(fmhr['sheet_day_%i' % days[i]] or 0)
			entry.update({
				#'_thumbnail': '',
				'fetched': dt.datetime.now(),
				'entity_type': 'qclock',
				'data_type': 'Qore Activity',
				'icon': get_project_icon(fmhr['qshot_project'],
										 fmhr['fm_project'],
										 fmhr['activity_label'])
			})
		qore_rows.append(entry)

	if hide_empty:
		qore_rows2 = []
		for row in qore_rows:
			days = [row[d] for d in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')]
			if any(days):
				qore_rows2.append(row)
		qore_rows = qore_rows2
	return qore_rows


def get_qs_week(user_id, week, hide_empty=False):
	default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
	default_row.update({k: None for k in ('activity_label', 'activity_name',
	                                      'activity_number', 'activity_type')})

	# And now get the Qshot TaskWork records
	#default_row = {k:None for k in qore_rows[0]}
	week_start = h.days_in_week(2022, week)[0]
	dates = [week_start + dt.timedelta(days=d) for d in range(7)]
	#day_names = ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')
	#days_dates = dict(zip(('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'), dates))


	taskworks = m.TaskWork.query(joined_load = ['task'])\
	                      .filter(m.TaskWork.user_id==user_id,
	                              m.TaskWork.date.__ge__(str(dates[0])),
	                              m.TaskWork.date.__le__(str(dates[-1])))
	taskworks = taskworks.all()
	fetched = dt.datetime.now()

	all_tasks = sorted(set([tw.task for tw in taskworks]))
	taskworks_by_task_id = {tw.task_id: [] for tw in taskworks}
	for tw in taskworks:
		taskworks_by_task_id[tw.task_id].append(tw)

	tasks_horizontal = {}
	for task_id, taskwork_records in taskworks_by_task_id.items():
		if task_id not in tasks_horizontal:
			row = default_row.copy()
			row['days'] = []
			row.update({
			    'dates':          dict(zip(('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'), dates)),
				'data_type':      'Qshot Task',
				"days":           [],
				"fm_project":     {},
				"fm_employee":    {},
				'qshot_project':  qshot._entity_hash(taskwork_records[0].project),
				'activity_label': taskwork_records[0].task.code,
				'fetched':        fetched,
				'qshot_task':     taskwork_records[0].task.extract(),
				'id':             task_id * -1,
				'icon':           get_project_icon(taskwork_records[0].project, None),
				#'_sourcedata':    []
				})
			row['code'] = '{qshot_project[code]}/{activity_label}'.format(**row)
			tasks_horizontal[task_id] = row
		else:
			row = tasks_horizontal[task_id]
		for tw in taskwork_records:
			row['days'].append(tw)
			day = tw['date'].strftime('%a').lower()
			row[day] = tw['hours'] or 0
			task = tw.hours

	if hide_empty:
		result = []
		for row in tasks_horizontal.values():
			days = [row[d] for d in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')]
			if any(days):
				result.append(row)
	else:
		result = tasks_horizontal.values()
	return result

def merge_qshot_qore_hours(user, week, hide_empty=False):
	qore_rows = get_fm_week(user['fm'], week, hide_empty)
	qshot_rows = get_qs_week(user['id'], week, hide_empty)
	return qore_rows + qshot_rows

def get_project_icon(qs_project, fm_project, activity=''):
	icon = None
	if qs_project:
		icon = api.project.get_project_logo(qs_project['code'])
	if not icon and fm_project:
		icon = api.project.get_project_logo(fm_project['name'] or fm_project['code'])
	if not icon and activity:
		icon = api.project.get_project_logo(activity)
	if not icon and (fm_project and fm_project['name']) or activity:
		prj = (fm_project['name'] or '').lower() + activity.lower()
		if 'pipeline' in prj:
			return Icon(r"S:\pipeline\qscripts\qlaunch\qlaunch-master\qlaunch\icons\pipe.png")
		elif 'administrasjon' in prj:
			return Icon(r"S:\pipeline\qscripts\qlaunch\qlaunch-master\qlaunch\icons\management2.png")
		elif 'sykdom' in prj:
			return Icon(r"S:\pipeline\qscripts\qlaunch\qlaunch-master\qlaunch\icons\sick.png")

 	return icon

if __name__=='__main__':
	shitBallzsBanana({'id': 15, 'fm': 375}, 19)