# ToDo:
#  Get qs hours for specific time range, not just one week at a time

from __future__ import absolute_import
from qshot.qsix import range2, map2

import logging
import datetime as dt
import qshot
from qshot import helpers as h, constants as c
from . import qshot_hours as qs_read
from .. import datatypes as qdbg
from .. import config
from ..api.mega_shitball_query import MegaQueryRow

LOG = logging.getLogger(__name__)

def get_weekview_hours(user, week, hide_empty=False):
	"""
	Take the result from _merge_qshot_qore_hours() and rotate it horizontally
	for gui display
	"""
	week_start = h.days_in_week(config.YEAR, week)[0]
	week_dates = [week_start + dt.timedelta(days=d) for d in range2(7)]
	del week_start
	qs_rows = qs_read.get_qs_hours(user['id'], week_dates)
	qs_rows = sorted(qs_rows, key= lambda x: x['date'])

	default_days_dict = {
		d.strftime('%a').lower(): {'date': d, 'placeholder': True ,'hello': '320292j'}
		for d in week_dates
	}

	merged_rows = {}

	def merge_qs_rows(qs_row, # type: MegaQueryRow
					  merged_rows,
					  default_days_dict):
		for i, qs_row in enumerate(qs_rows):
			qs_taskwork_id = qs_row['id']
			task_id = qs_row['task']['id']
			if task_id not in merged_rows:
				entry = qdbg.QsActivityRow(qs_row) \
					if qdbg.MAP_STUFF else qs_row.copy()

				merged_rows[task_id] = entry
				entry['id'] = task_id

				entry['days'] = default_days_dict.copy()
				entry['icon'] = qs_read.get_project_icon(qs_row['project'], None)
			else:
				entry = merged_rows[task_id]

			day = qs_row['date'].strftime('%a').lower()
			entry['days'][day] = qdbg.QsDayEntry(qs_row) if qdbg.MAP_STUFF else qs_row

			day_entry = qdbg.QsDayEntry(qs_row) \
				if qdbg.MAP_STUFF else qs_row.copy()
			day_entry['qa_hours_id'] = None
			day_entry['qs_taskwork_id'] = qs_taskwork_id
			daystr = qs_row['date'].strftime('%a').lower()
			entry['days'][daystr] = day_entry

		for bollebasj in merged_rows.values():
			tw_ids = [d['qs_taskwork_id']
					  for d in bollebasj['days'].values()
					  if d.get('qs_taskwork_id')]
			bollebasj['qs_taskwork_ids'] = tw_ids#','.join(map(str, tw_ids))

	merge_qs_rows(qs_rows, merged_rows, default_days_dict)

	# -------------------------------------------------------------------------

	for row in merged_rows.values():
		row['hello'] = 'kw2o02b2'
		row['entity_type'] = c.QCLOCK_DATA
		for day in row['days'].values():
			day['user'] = qshot._entity_hash(user)
			day['activity'] = row['activity']

	if hide_empty:
		merged_rows2 = []
		for row in merged_rows.values():
			if any([d.get('hours') for d in row['days'].values()]):
				merged_rows2.append(row)
		return merged_rows2
	return list(merged_rows.values())