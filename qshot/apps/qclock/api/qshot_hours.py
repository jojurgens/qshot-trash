from __future__ import absolute_import
import qshot
import datetime as dt
from qshot import _entity_hash as _hash
from qshot.icons2 import Icon
from qshot import api
from qshot.sql import model as m

from .cache import Cache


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

	# We gonna merge in some Qore data, so that hour entries from QOre and
	# Qshot look the same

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