from __future__ import absolute_import

import datetime as dt
from qshot import helpers as h
from . import qshot as read_qshot
from . import qore as read_qore

def merge_qshot_qore_hours(user, week, hide_empty=False):
	week_start = h.days_in_week(2022, week)[0]
	dates = [week_start + dt.timedelta(days=d) for d in range(7)]

	qore_day_entries = read_qore.get_fm_week(user['fm'], week, hide_empty)
	display_data = {}
	for i, row in enumerate(qore_day_entries):
		#if row['date'] in dates:
		key = row['activity']['id']
		if key not in display_data:
			entry = display_data[key] = row.copy()
			entry['id'] = key
			[entry.pop(k, None) for k in ('day', 'date', 'qore_crap', 'day_name',
										  'created', 'qore_id', 'comment')]
			entry['days'] = {}
			entry['icon'] = read_qshot.get_project_icon(row['qshot_project'],
														row['fm_project'])
		else:
			entry = display_data[key]
		day = row['date'].strftime('%a').lower()
		entry['days'][day] = row
	#qshot_rows = read_qshot.get_qs_week(user['id'], week, hide_empty)
	#return qore_rows + qshot_rows
	return display_data.values()