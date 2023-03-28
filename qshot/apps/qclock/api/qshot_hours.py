from __future__ import print_function, absolute_import

import qshot
import datetime as dt
from qshot import _entity_hash as _hash
from qshot.icons2 import Icon
from qshot import api
from qshot.sql import model as m

from .cache import Cache
from . import _debug as qdbg
from .. import config

def get_qs_hours(user_id, dates, fm_rows):
	# fixme:
	# 2022-05-24: I don't know what I was gonna write above.
	#             But obviously, something needed fixing!
	default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
	default_row.update({k: None for k in ('activity_label', 'activity_name',
                                          'activity_number', 'activity_type')})

	# And now get the Qshot TaskWork records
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

	# Do some cleaning so that we only return the data we may actually have
	# some use for in QClock. The queries above will be optimized so that we
	# don't fetch so much redundant data that we're just throwing away here0
	rows = []
	for record in taskworks: # record = taskworks[0]
		if record.task.retired:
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
		if not task.users:
			entry['fm_employee'] = None
		elif not task.users[0].fm:
			msg = 'fm not set on user %s' % task.users[0].shortname
			print('FM USER FAIL: '+msg)
			qshot.report_message(msg)
			entry['fm_employee'] = None
		else:
			entry['fm_employee'] = Cache.get('fm_employee', task.users[0].fm)

		entry['activity_label'] = task['code']

		# Figure out which Qore activity this task belongs to
		activities = Cache.fm_qshot_activities()
		key = ()
		if task.link_type=='Sequence':
			key = ('sequence', task.step.lower(),
                   '', record.project.fm)
		elif task.asset:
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

		# debug temp
		if fm_rows:
			not_in_fm = []
			for k in sorted(entry):
				if k not in fm_rows[0]:
					print('not in fm: '+k)
					not_in_fm.append(k)
			for k in sorted(fm_rows[0].keys()):
				if k not in entry and k != 'hello':
					print('not in qs: '+k)

	if qdbg.MAP_STUFF:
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
