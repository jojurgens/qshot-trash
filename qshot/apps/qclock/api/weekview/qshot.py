from __future__ import absolute_import
import qshot
import qshot.lib.helpers as h
import datetime as dt
##from qshot import icons2 as qicons
from qshot.icons2 import Icon
from qshot import api
from qshot import constants as c
from qshot.sql import model as m
##from qshot.apps.fmsync import filemaker as fm
##import qshot.qt.spyder.icon_manager as ima


def get_qs_week(user_id, week, hide_empty=False):
	default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
	default_row.update({k: None for k in ('activity_label', 'activity_name',
	                                      'activity_number', 'activity_type')})

	# And now get the Qshot TaskWork records
	week_start = h.days_in_week(2022, week)[0]
	dates = [week_start + dt.timedelta(days=d) for d in range(7)]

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