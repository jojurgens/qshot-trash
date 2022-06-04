# ToDo:
#  Get fm and qs hours for specific time range, not just one week at a time

from __future__ import absolute_import

import datetime as dt
from qshot import helpers as h, constants as c
from . import qshot_hours as qs_read
from . import qore_hours as fm_read

if 'dev' in __file__:
	reload(qs_read)
	reload(fm_read)

def merge_qshot_qore_hours(user, dates=None):
	"""
	1. Fetch horizontal timesheet rows from Qore - with one column
	   for each day in the month
	2. Rotate so that we get individual entries per day.
	3. Merge that with corresponding data from Qshot (that is already
	   in a vertical fornat)
	"""
	# Get activity data in original Qore format
	months = sorted(set([d.month for d in dates]))
	filters = {
		'conditions': [['sheet_employee_id', 'is', user['fm']],
	                        ['sheet_year', 'is', 2022],
	                        ['sheet_month', 'is', months]],
		'operator': 'all'}
	fm_horizontal = fm_read.get_fm_hours(filters,
										 qshot_activities=False,
										 get_qshot_projects=True,
										 get_qshot_users=False)
	del months, filters

	#  Rotate original Qore rows so that one row with 31 day coluns is turned
	# into 28 to 31 individual rows
	fm_vertical = fm_read.rotate_fm_rows(fm_horizontal)
	del fm_horizontal,

	# Weed out entries that aren't part of requested date range
	fm_rows = sorted([row for row in fm_vertical if row['date'] in dates],
					 key=lambda x: (x['date'], x['activity_label']))
	del fm_vertical

	# Add a whole bunch of empty values to fm rows, so that they have the same
	# dict keys as the Qshot rows will have
	for row in fm_rows:
		row.update(
			{k:None for k in ['fm', 'project', u'project_id', 'user_id', 'username',
							  'created_by_id', 'created_by_str',
							  'entity_type', 'fetched', 'groupname', 'name',
							  'retired', 'status', 'step', 'task', 'task_id',
							  'updated_at', u'updated_by_id', 'updated_by_str']})
		row['created_at'] = row.pop('created')

	# -------------------------------------------------------------------------
	# Same thing with Qshot. Data is vertical alrady
	qs_rows = qs_read.get_qs_hours(user['id'], dates, fm_rows)

	return sorted(fm_rows + qs_rows, key= lambda x: x['date'])

def get_weekview_hours(user, week, hide_empty=False):
	"""
	Take the result from merge_qshot_qore_hours() and rotate it horizontally
	for gui display
	"""
	week_start = h.days_in_week(2022, week)[0]
	week_dates = [week_start + dt.timedelta(days=d) for d in range(7)]
	del week_start

	hours = merge_qshot_qore_hours(user, week_dates)
	fm_rows = [row for row in hours if row['source'] == 'qore']
	qs_rows = [row for row in hours if row['source'] == 'qshot']
	del hours

	days_dict = {d.strftime('%a').lower(): {'date': d, 'placeholder': True}
				 for d in week_dates}

	# -------------------------------------------------------------------------
	display_data = {}
	for i, row in enumerate(fm_rows):
		key = row['activity']['id']
		if key not in display_data:
			entry = display_data[key] = row.copy()
			entry['id'] = key
			[entry.pop(k, None) for k in ('day', 'date', 'qore_crap', 'day_name',
										  'created', 'qore_id', 'comment')]
			entry['days'] = days_dict.copy()
			entry['icon'] = qs_read.get_project_icon(row['qshot_project'],
													 row['fm_project'])
		else:
			entry = display_data[key]
		day = row['date'].strftime('%a').lower()
		entry['days'][day] = row

	# -------------------------------------------------------------------------

	for i, row in enumerate(qs_rows):
		key = row['task']['id']
		if key not in display_data:
			entry = display_data[key] = row.copy()
			entry['id'] = key
			[entry.pop(k, None) for k in ('day', 'date', 'qore_crap', 'day_name',
										  'created', 'qore_id', 'comment')]
			entry['days'] = days_dict.copy()
			entry['icon'] = qs_read.get_project_icon(row['project'], None)
		else:
			entry = display_data[key]
		day = row['date'].strftime('%a').lower()
		entry['days'][day] = row

	for row in display_data.values():
		row['qclock-eiw02jsj02'] = True
		row['entity_type'] = c.QCLOCK_DATA

	if hide_empty:
		display_data2 = []
		for row in display_data.values():
			if any([d.get('hours') for d in row['days'].values()]):
				display_data2.append(row)
		return display_data2
	return display_data.values()

def _print_table(rows):
	from qshot.lib.prettytable import PrettyTable
	keys = ['activity_label', 'date', 'day_name', 'hours']
	table = PrettyTable(keys)
	table.align["activity_label"] = "r"
	for row in rows:
		table.add_row([row[k] for k in keys])
	print(table)