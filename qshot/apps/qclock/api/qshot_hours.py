from __future__ import print_function, absolute_import

import qshot
import datetime as dt
from qshot import _entity_hash as _hash
from qshot.icons2 import Icon
from qshot import api
from qshot.sql import model as m

##from .cache import Cache
from .. import datatypes as qdbg
from .. import config

MEGA_FUNKY_NEW_QUERY_HO_HEY = False

def get_qs_hours(user_id, # type int | long
				 dates, # type: list[dt.datetime]
				 ):
	# fixme:
	# 2022-05-24: I don't know what I was gonna write above.
	#             But obviously, something needed fixing!
	default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
	default_row.update({k: None for k in ('activity_label', 'activity_name',
                                          'activity_number', 'activity_type')})

	if MEGA_FUNKY_NEW_QUERY_HO_HEY:
		from . import mega_shitball_query
		taskworks = mega_shitball_query.execute(
			start_date = dates[0],
			end_date = dates[-1],
			user_id = user_id
		) # type: list[MegaQueryRow]
	else:
		# And now get the Qshot TaskWork records
		from sqlalchemy.orm import joinedload
		from qshot.sql.helpers import print_query, format_query
		twquery =   m.TaskWork.query() \
							  .filter(m.TaskWork.user_id==user_id,
									  m.TaskWork.date.__ge__(str(dates[0])),
									  m.TaskWork.date.__le__(str(dates[-1]))) \
							  .options(joinedload(m.TaskWork.project)) \
							  .options(joinedload(m.TaskWork.task) \
											.options(joinedload(m.Task.asset))
											.options(joinedload(m.Task.sequence)))

		taskworks = twquery.all()
	fetched = dt.datetime.now()

	# Do some cleaning so that we only return the data we may actually have
	# some use for in QClock. The queries above will be optimized so that we
	# don't fetch so much redundant data that we're just throwing away here0
	rows = []
	for entry in taskworks: # record = taskworks[0]
		if MEGA_FUNKY_NEW_QUERY_HO_HEY:
			is_qshot_task = entry.qq_created_by_str != 'Qore'
			if is_qshot_task and entry.qq_task_retired:
				continue
			entry.update({
	            'source':    'qshot',
	            'fetched':   fetched,
	            'day_name':  entry.qq_date.strftime('%a'),
	            'qore_crap': None,
	            'week':      entry.qq_date.isocalendar()[1]
	        })
		else:
			record = entry
			if not record.task or record.task.retired:
				continue
			entry = record.extract()
			pop_poop = ('ID', '_HASH', '_metadata', '_thumbnail', '_thumbnail2',
	                    'DATA', 'thumbnail')
			[entry.pop(k, None) for k in pop_poop]
			entry.update({
	            'source': 'qshot',
	            'fetched': fetched,
	            'day_name': entry['date'].strftime('%a'),
	            'qore_crap': None,
	            'week': entry['date'].isocalendar()[1]
	        })
			task = record.task


		if not MEGA_FUNKY_NEW_QUERY_HO_HEY:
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
				entry['activity_label'] = task['code']



		# Figure out which Qore activity this task belongs to

		if not MEGA_FUNKY_NEW_QUERY_HO_HEY:
			activities = Cache.fm_qshot_activities()
			key = ()
			if task.link_type=='Sequence':
				key = ('sequence', task.step.lower(),
	                   '', record.project.fm)
			else:
				asset_type = task.asset.type.lower()
				if asset_type not in config.ASSET_TYPES:
					# Use prop as type for anything else, like vehicles
					asset_type = config.REPLACE_UNKNOWN_ASSET_TYPE
				key = ('asset', task.step.lower(), asset_type, record.project.fm)

			if key in activities:
				entry['activity'] = activities[key]
				entry['activity_name'] = activities[key]['label']
			else:
				entry['activity'] = None
				entry['activity_name'] = 'Error %s' % str(key)

		rows.append(entry)

	if qdbg.MAP_STUFF and not MEGA_FUNKY_NEW_QUERY_HO_HEY:
		rows = map(qdbg.QsTaskworkRow, rows)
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
