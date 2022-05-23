# ToDo:
#  Get fm and qs hours for specific time range, not just one week at a time

from __future__ import absolute_import

import datetime as dt
from qshot import helpers as h
from . import qshot as read_qshot
from . import qore as read_qore

if 'dev' in __file__:
	reload(read_qshot)
	reload(read_qore)

def merge_qshot_qore_hours(user, week, hide_empty=False):

	"""
	1. Fetch horizontal timesheet rows from Qore - with one column
	   for each day in the month
	2. Rotate so that we get individual entries per day.
	3. Merge that with corresponding data from Qshot (that is already
	   in a vertical fornat)
	4. Rotate that BACK to horizontal for display in gui
	5. Kill self
	"""
	week_start = h.days_in_week(2022, week)[0]
	week_dates = [week_start + dt.timedelta(days=d) for d in range(7)]
	del week_start

	# Get activity data in original Qore format
	months = sorted(set([d.month for d in week_dates]))
	filters = {
		'conditions': [['sheet_employee_id', 'is', user['fm']],
	                        ['sheet_year', 'is', 2022],
	                        ['sheet_month', 'is', months]],
		'operator': 'all'}
	fm_horizontal = read_qore.get_fm_hours(filters,
										   qshot_activities=False,
										   get_qshot_projects=True,
										   get_qshot_users=False)
	del months, filters

	#  Rotate original Qore rows so that one row with 31 day coluns is turned
	# into 28 to 31 individual rows
	fm_vertical = read_qore.rotate_fm_rows(fm_horizontal)
	del fm_horizontal,

	# Weed out entries that aren't part of requested date range
	fm_rows = sorted([row for row in fm_vertical if row['date'] in week_dates],
					 key=lambda x: (x['date'], x['activity_label']))
	del fm_vertical

	# Add a whole bunch of empty values to fm rows, so that they have the same
	# dict keys as the Qshot rows will have
	for row in fm_rows:
		row.update(
			{k:None for k in ['fm', 'project', u'project_id', 'user_id', 'username'
							  'created_at', 'created_by_id', 'created_by_str',
							  'entity_type', 'fetched', 'groupname', 'name',
							  'retired', 'status', 'step', 'task', 'task_id',
							  'updated_at', u'updated_by_id', 'updated_by_str']})

	# -------------------------------------------------------------------------
	# Same thing with Qshot. Data is vertical alrady
	qshot_day_entries = read_qshot.get_qs_hours(user['id'], week_dates, fm_rows)

	# -------------------------------------------------------------------------

	display_data = {}
	for i, row in enumerate(fm_rows):
		key = row['activity']['id']
		if key not in display_data:
			entry = display_data[key] = row.copy()
			entry['id'] = key
			[entry.pop(k, None) for k in ('day', 'date', 'qore_crap', 'day_name',
										  'created', 'qore_id', 'comment')]
			entry['days'] = {d.strftime('%a').lower(): {'date': d} for d in week_dates}
			entry['icon'] = read_qshot.get_project_icon(row['qshot_project'],
														row['fm_project'])
		else:
			entry = display_data[key]
		day = row['date'].strftime('%a').lower()
		entry['days'][day] = row
	#qshot_rows = read_qshot.get_qs_week(user['id'], week, hide_empty)
	#return qore_rows + qshot_rows

	# -------------------------------------------------------------------------

	for i, row in enumerate(qshot_day_entries):
		key = row['task']['id']
		if key not in display_data:
			entry = display_data[key] = row.copy()
			entry['id'] = key
			[entry.pop(k, None) for k in ('day', 'date', 'qore_crap', 'day_name',
										  'created', 'qore_id', 'comment')]
			entry['days'] = {}
			entry['icon'] = read_qshot.get_project_icon(row['project'], None)
		else:
			entry = display_data[key]
		day = row['date'].strftime('%a').lower()
		entry['days'][day] = row

	return display_data.values()

def _print_table(rows):
	from qshot.lib.prettytable import PrettyTable
	keys = ['activity_label', 'date', 'day_name', 'hours']
	table = PrettyTable(keys)
	table.align["activity_label"] = "r"
	for row in rows:
		table.add_row([row[k] for k in keys])
	print(table)