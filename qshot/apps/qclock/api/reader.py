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
# ToDo:
#  Get qs hours for specific time range, not just one week at a time

from qshot.qsix import range2, map2

import logging
import datetime as dt
import qshot
from qshot import helpers as h, constants as c
from . import qshot_hours as qs_read
from .. import datatypes as qdbg
from .. import config

LOG = logging.getLogger(__name__)


from qshot.sql import session
from sqlalchemy.sql import text
import sqlalchemy.engine.base

if qshot.TYPE_CHECKING:
	from .mega_shitball_query import MegaQueryRow
	from ..datatypes import QsActivityRow

class DayPlaceHolder(qshot.sdict):
	pass

def get_weekview_hours(user, week, hide_empty=False):
	"""
	Take the result from _merge_qshot_qore_hours() and rotate it horizontally
	for gui display
	"""
	week_start = h.days_in_week(config.YEAR, week)[0] # type: dt.datetime # type: ignore
	week_dates = [week_start + dt.timedelta(days=d) for d in range2(7)]
	del week_start
	qs_rows = get_qs_hours(user['id'], week_dates)
	qs_rows = sorted(qs_rows, key= lambda x: x.qq_date)

	default_days_dict = {
		d.strftime('%a').lower(): {
			'date': d,
			'qq_date': d,
			'placeholder': True,
			'hello': '320292j'
		}
		for d in week_dates
	}
	default_days_dict = DayPlaceHolder(default_days_dict)

	merged_rows = {} # type: dict[int, QsActivityRow]

	def merge_qs_rows(qs_row, # type: MegaQueryRow
					  merged_rows,
					  default_days_dict):
		if merged_rows:
			qshot.RAISE_HELL(';lwskp-wddk')
		for i, qs_row in enumerate(qs_rows):
			qs_taskwork_id = qs_row.qq_id
			task_id = qs_row.qq_task_id

			if task_id not in merged_rows:
				entry = qdbg.QsActivityRow(qs_row) \
					if qdbg.MAP_STUFF else qs_row.copy()

				merged_rows[task_id] = entry
				entry['id'] = task_id

				entry['days'] = default_days_dict.copy()
				entry['icon'] = qs_read.get_project_icon(qs_row.qqq_project, None)
			else:
				entry = merged_rows[task_id]

			day = qs_row.qq_date.strftime('%a').lower()
			entry['days'][day] = qs_row # qdbg.QsDayEntry(qs_row) if qdbg.MAP_STUFF else qs_row

			#day_entry = qdbg.QsDayEntry(qs_row) \
			#	if qdbg.MAP_STUFF else qs_row.copy()
			day_entry =  qs_row.copy()
			day_entry['qa_hours_id'] = None
			day_entry['qs_taskwork_id'] = qs_taskwork_id
			daystr = day_entry.qq_date.strftime('%a').lower() # type: str
			entry['days'][daystr] = day_entry

		for bollebasj in merged_rows.values():
			tw_ids = [d['qs_taskwork_id']
					  for d in bollebasj['days'].values()
					  if d.get('qs_taskwork_id')] # type: list[int]
			bollebasj['qs_taskwork_ids'] = tw_ids#','.join(map(str, tw_ids))

	merge_qs_rows(qs_rows, merged_rows, default_days_dict)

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



def get_qs_hours(user_id, # type int | long
				 dates, # type: list[dt.datetime]
				 ):
	# fixme:
	# 2022-05-24: I don't know what I was gonna write above.
	#             But obviously, something needed fixing!
	default_row = {day: 0 for day in ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')}
	default_row.update({k: None for k in ('activity_label', 'activity_name',
                                          'activity_number', 'activity_type')})

	from . import mega_shitball_query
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
		is_qshot_task = entry.qq_created_by_str != 'Qore'
		if is_qshot_task and entry.qq_task_retired: # data_type in
			continue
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
