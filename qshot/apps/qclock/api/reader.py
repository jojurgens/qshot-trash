from qshot.qsix import range2
import qshot
import datetime as dt
from qshot.icons2 import Icon
from qshot import api

# ToDo:
#  Get qs hours for specific time range, not just one week at a time


import logging
import datetime as dt
import qshot
from qshot import helpers as h, constants as c
from .. import datatypes as datatypes
from .. import config
from . import mega_shitball_query

LOG = logging.getLogger(__name__)

if qshot.TYPE_CHECKING:
	from qshot.sql import model as m
	from qshot import api
	from .mega_shitball_query import MegaQueryRow
	from ..datatypes import QsActivityRow, DayPlaceHolder


def get_weekview_hours(user, # type: dict | m.User | api.UserEntity
					   week, # type: int
					   hide_empty=False
					   ):
	week_start = h.days_in_week(config.YEAR, week)[0] # type: dt.datetime # type: ignore
	week_dates = [week_start + dt.timedelta(days=d) for d in range2(7)]
	del week_start
	qs_rows = _get_qs_hours(user['id'], week_dates) # type: list[MegaQueryRow]
	qs_rows = sorted(qs_rows, key= lambda x: x.qq_date)

	default_days_dict = {
		d.strftime('%a').lower(): {
			'date': d,
			'qq_date': d,
			'qq_hours': 0,
			'placeholder': True,
			'hello': '320292j'
		}
		for d in week_dates
	}
	default_days_dict = datatypes.DayPlaceHolder(default_days_dict)

	merged_rows = {} # type: dict[int, QsActivityRow]

	for qs_row in qs_rows:
##		qs_taskwork_id = qs_row.qq_id
		task_id = qs_row.qq_task_id

		if task_id not in merged_rows:
			entry = datatypes.QsActivityRow(qs_row) \
				if datatypes.MAP_STUFF else qs_row.copy()

			merged_rows[task_id] = entry
			entry['id'] = task_id

			entry['days'] = default_days_dict.copy()
			entry['icon'] = get_project_icon(qs_row.qqq_project, None)
		else:
			entry = merged_rows[task_id]

		daystr = qs_row.qq_date.strftime('%a').lower()
		entry['days'][daystr] = qs_row

		#day_entry =  qs_row.copy()
		#day_entry['qa_hours_id'] = None
##		qs_row['qs_taskwork_id'] = qs_taskwork_id
##		daystr = day_entry.qq_date.strftime('%a').lower() # type: str
##		entry['days'][daystr] = day_entry

	for bollebasj in merged_rows.values():
		tw_ids = [d['qs_taskwork_id']
				  for d in bollebasj['days'].values()
				  if d.get('qs_taskwork_id')] # type: list[int]
		bollebasj['qs_taskwork_ids'] = tw_ids #','.join(map(str, tw_ids))

	# -------------------------------------------------------------------------

	for row in merged_rows.values():
		row['hello'] = 'kw2o02b2'
		row['entity_type'] = c.QCLOCK_DATA
		for day in row['days'].values():
			day['user'] = qshot._entity_hash(user)
			day['activity'] = {
				'label': row.qq_taskgroup_label,
				'category': row.qq_taskgroup_category
				}

	if hide_empty:
		merged_rows2 = []
		for row in merged_rows.values():
			if any([d.get('qq_hours') for d in row.days.values()]):
				merged_rows2.append(row)
		return merged_rows2
	return list(merged_rows.values())


def _get_qs_hours(user_id, # type int | long
				 dates, # type: list[dt.datetime]
				 ):
	# fixme:
	# 2022-05-24: I don't know what I was gonna write above.
	#             But obviously, something needed fixing!
	default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
	default_row.update({k: None for k in ('activity_label', 'activity_name',
                                          'activity_number', 'activity_type')})

	taskworks = mega_shitball_query.execute(
		start_date = dates[0],
		end_date = dates[-1],
		user_id = user_id
	) # type: list[MegaQueryRow]
	fetched = dt.datetime.now()

	# Do some cleaning so that we only return the data we may actually have
	# some use for in QClock. The queries above will be optimized so that we
	# don't fetch so much redundant data that we're just throwing away here
	rows = []
	for entry in taskworks: # record = taskworks[0]
		entry.update({
			'source':    'qshot',
			'fetched':   fetched,
			'day_name':  entry.qq_date.strftime('%a'),
			'qore_crap': None,
			'week':      entry.qq_date.isocalendar()[1]
		})
		rows.append(entry)
	return rows # type: list[MegaQueryRow]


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
