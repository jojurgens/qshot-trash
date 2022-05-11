##def merge_data(week, user):
##    if
##
import qshot.lib.helpers as h
import datetime as dt
##today = datetime.datetime.today()
##today.isocalendar()[1]
##
##days_in_week = h.days_in_week()
###(datetime.date(2022, 5, 2), datetime.date(2022, 5, 8))
from qshot import api
from qshot import constants as c
from qshot.sql import model as m
from qshot.apps.qclock import qore_readers

WEEK = 18 # split over 2 moths, so using for testing

def get_fm_week(user_fm, week):
	week_start = h.days_in_week(2022, week)[0]
	dates = [week_start + dt.timedelta(days=d) for d in range(7)]

	if dates[0].month == dates[6].month:
		month = dates[0].month
	else:
		month = [dates[0].month, dates[6].month]

	filters = {
	    'conditions': [
	        {'_hello': u'basjepung',
	         'conditions': [['sheet_employee_id', 'is', user_fm],
	                        ['sheet_year', 'is', 2022],
	                        ['sheet_month', 'is', month],
	                        ],

	         # fix if week split over several months
	         'operator': 'all'}]}
	fm_hours = qore_readers.normalize_hours_NEW(filters,
	                                            qshot_activities=False,
	                                            filter_dates=dates,
	                                            add_missing_days=True)
	for hr in fm_hours:
		hr['entity_type'] = 'qclock'
		hr['daystr'] = hr['date'].strftime('%a').lower()
	#got_dates = sorted(set([hr['date'] for hr in fm_hours]))
	return fm_hours


default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
default_row.update({k: '' for k in ('_thumbnail', 'fm_activity_label', 'fm_activity_name', 'fm_category_label',
                                    'fm_project_name', 'fm_username', 'hrs_activity_label',
                                    'hrs_activity_name', 'qs_asset_type', 'qs_entity_type', 'qs_step')})
default_row.update({k: -1 for k in ('fm_activity_id', 'fm_activity_number', 'fm_employee_id')})

def get_activity_project_icon(fm_name, fm_id):
	projects = {p.fm: p for p in api.ProjectCache.active_projects}
	if fm_id in projects:
		return projects[fm_id]._thumbnail
	return ''

def shitBallzsBanana(user, week, hide_empty=False):
	shitshaker = get_fm_week(user['fm'], week)
	rows = {}
	default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
	default_row.update({
	    #'_thumbnail': None,
	    'type': 'Qore Activity',
	    'entity_type': c.QCLOCK_DATA,
	    'fetched': dt.datetime.now(),
	    'data_type': 'Qore Activity'
	})
	for hr in shitshaker:
		row = default_row.copy()
		rows[hr['fm']] = row# default_row.copy())
		row.update(hr)
		row.update({
		    hr['daystr']: float(hr['hours'] or 0),
		    'id': hr['fm'],
		    '_thumbnail': get_activity_project_icon(hr['fm_project_name'], hr['fm_project_id'])
		})
		if hr['qs_entity_type'] and hr['qs_step']:
			row['data_type'] = 'Qore Task'

	# And now get the Qshot tasks
	week_start = h.days_in_week(2022, week)[0]
	dates = [week_start + dt.timedelta(days=d) for d in range(7)]

	taskworks = m.TaskWork.query(joined_load = ['task'])\
	                      .filter(m.TaskWork.user_id==user['id'],
	                              m.TaskWork.date.__ge__(str(dates[0])),
	                              m.TaskWork.date.__le__(str(dates[-1])))
	taskworks = taskworks.all()
	fetched = dt.datetime.now()

	all_tasks = sorted(set([tw.task for tw in taskworks]))
	taskworks_by_task_id = {tw.task_id: [] for tw in taskworks}
	for tw in taskworks:
		taskworks_by_task_id[tw.task_id].append(tw)

	tasks_horizontal = {}
	for task_id, task_entries in taskworks_by_task_id.items():
		if task_id not in tasks_horizontal:
			row = default_row.copy()
			row['data_type'] = 'Qshot Task'
			row['fm_project_name'] = task_entries[0].task.projectname
			row['hrs_activity_label'] = task_entries[0].task.code
			row['fetched'] = fetched
			row['code'] = '{fm_project_name}/{hrs_activity_label}'.format(**row)
			row['_thumbnail'] = task_entries[0].task._thumbnail
			row['id'] = task_id * -1
			tasks_horizontal[task_id] = row
		else:
			row = tasks_horizontal[task_id]
		for tw in task_entries:
			day = tw['date'].strftime('%a').lower()
			row[day] = tw['hours'] or 0
			task = tw.hours
	rows.update(tasks_horizontal)
	rows = rows.values()

	if hide_empty:
		rows2 = []
		for row in rows:
			days = [row[d] for d in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')]
			if any(days):
				rows2.append(row)
		rows = rows2

	return rows

if __name__=='__main__':
	shitBallzsBanana({'id': 15, 'fm': 375}, 19)