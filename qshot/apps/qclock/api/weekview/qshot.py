from __future__ import absolute_import
import qshot
##import qshot.lib.helpers as h
import datetime as dt
##from qshot import icons2 as qicons
from qshot import _entity_hash as _hash
from qshot.icons2 import Icon
from qshot import api
##from qshot import constants as c
from qshot.sql import model as m

from ..cache import Cache

##from qshot.apps.fmsync import filemaker as fm
##import qshot.qt.spyder.icon_manager as ima


def get_qs_hours(user_id, dates, pissebasj):
	# fixme:
	default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
	default_row.update({k: None for k in ('activity_label', 'activity_name',
	                                      'activity_number', 'activity_type')})

	# And now get the Qshot TaskWork records
	#Wweek_start = h.days_in_week(2022, week)[0]
	#Wdates = [week_start + dt.timedelta(days=d) for d in range(7)]
	#joined_load = ['project', 'task'])\
	from sqlalchemy.orm import joinedload
	from qshot.sql.helpers import print_query
	taskworks = (m.TaskWork.query()
	                       .filter(m.TaskWork.user_id==user_id,
	                              m.TaskWork.date.__ge__(str(dates[0])),
	                              m.TaskWork.date.__le__(str(dates[-1])))
	                       .options(joinedload(m.TaskWork.project))
	                       .options(joinedload(m.TaskWork.task)
	                                   .options(joinedload(m.Task.asset))
	                                   .options(joinedload(m.Task.sequence)))
	                       )
	print_query(taskworks)
	taskworks = taskworks.all()
	fetched = dt.datetime.now()

	#all_tasks = sorted(set([tw.task for tw in taskworks]))
	#taskworks_by_task_id = {tw.task_id: [] for tw in taskworks}
	#for tw in taskworks:
	#	taskworks_by_task_id[tw.task_id].append(tw)

	# We gonna merge in some Qore data, so that hour entries from QOre and
	#Qshot look the same

	# Do a whole bunch of cleaning so that we only return the data we may
	# actually have some use for in QClock. The queries above will be optimized
	# so that we don't fetch so much redundant data that we're just throwing
	# away here0
	rows = []
	for record in taskworks: # record = taskworks[0]
		entry = record.extract()
		pop_poop = ('ID', '_HASH', '_metadata', '_thumbnail', '_thumbnail2',
		            'DATA', 'thumbnail')
		[entry.pop(k, None) for k in pop_poop]
		entry.update({
		    'source': 'qshot',
		    'fetched': fetched,
		    #'entity_type': 'qclock',
		    'day_name': entry['date'].strftime('%a'),
		    'qore_crap': None,
		    'week': entry['date'].isocalendar()[1]
		})
		task = record.task
		if task.retired:
			entry['task'] = None
		else:
			taskdata = _hash(task,
				             extra_columns=['status', 'usernames', 'link_type'])
			taskdata['thumbnail'] = {k: task['thumbnail'].get(k, {})
				                     for k in ('thumbnail', 'filmstrip')}
			taskdata['users'] = _hash(task['users'],
				                      extra_columns=['fm'])
			taskdata['asset'] = _hash(task.asset,
				                      extra_columns=['type'])
			taskdata['sequence'] = _hash(task.sequence,
				                         extra_columns=[])
			entry['task'] = taskdata

		entry['qshot_project']  = _hash(record.project)
		entry['fm_project']     = Cache.get('fm_project', record.project.fm)
		entry['fm_employee']    = (Cache.get('fm_employee', task.users[0].fm)
		                          if task.users else None)
		entry['activity_label'] = task['code']

		## Figure out which QOre activity this task belongs to
		#activities = Cache.fm_activities()
		##if task
		rows.append(entry)

		# debug temp
		kuken = []
		for k in sorted(entry):
			if k not in pissebasj[0]:
				print('not in fm: '+k)
				kuken.append(k)
		for k in sorted(pissebasj[0].keys()):
			if k not in entry:
				print('not in qs: '+k)
	return rows
##		task_columns = ['status', 'bid_days', 'days_adjust'
##		entry['task'] = _hash(record.task,
##		                                   extra_columns=['status', '_thumbnail'])
##		entry['task']['users'] = _hash(record.task.users)
##		rop
##		#if task_id not in tasks_horizontal:
####			row = default_row.copy()
##		row['days'] = []
##		row.update({
##	        'dates':          dict(zip(('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'), dates)),
##	        'data_type':      'Qshot Task',
##	        "days":           [],
##	        "fm_project":     {},
##	        "fm_employee":    {},
##	        'qshot_project':  _hash(taskwork_records[0].project),
##	        'activity_label': taskwork_records[0].task.code,
##	        'fetched':        fetched,
##	        'qshot_task':     taskwork_records[0].task.extract(),
##	        'id':             task_id * -1,
##	        'icon':           get_project_icon(taskwork_records[0].project, None),
##	        #'_sourcedata':    []
##	        })
##			row['code'] = '{qshot_project[code]}/{activity_label}'.format(**row)
##			tasks_horizontal[task_id] = row
##		else:
##			row = tasks_horizontal[task_id]
##		for tw in taskwork_records:
##			row['days'].append(tw)
##			day = tw['date'].strftime('%a').lower()
##			row[day] = tw['hours'] or 0
##			task = tw.hours
##
##	if hide_empty:
##		result = []
##		for row in tasks_horizontal.values():
##			days = [row[d] for d in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')]
##			if any(days):
##				result.append(row)
##	else:
##		result = tasks_horizontal.values()
##	return result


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