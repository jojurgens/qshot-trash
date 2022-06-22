# ToDo:
#  Get fm and qs hours for specific time range, not just one week at a time

from __future__ import absolute_import

import datetime as dt
import qshot
from qshot import helpers as h, constants as c
from . import qshot_hours as qs_read
from . import qore_hours as fm_read

##class FmActivityRow(qshot.sdict):
##	def __init__(self, data):
##		data = {k: v for k, v in data.items()
##				if k not in ('day', 'date', 'qore_crap', 'day_name',
##							 'created', 'qore_id', 'comment')}
##		super(FmActivityRow, self).__init__(data)
##
##	def __repr__(self):
##		return "<FmActivityRow '%s'>" % self.code
##
##class QsActivityRow(FmActivityRow):
##	def __repr__(self):
##		return "<QsActivityRow '%s'>" % self.name
##
##class FmDayEntry(qshot.sdict):
##	def __init__(self, data):
##		data2 = {k: data[k] for k in ('activity', 'date', 'code',
##									  'hours', 'comment')}
##		data2['daystr'] = data2['date'].strftime('%a').lower()
##		super(FmDayEntry, self).__init__(data2)
##
##	def __repr__(self):
##		return "<FmDayEntry '{code}' {daystr} {date}'>".format(**self)
##
##class QsDayEntry(qshot.sdict):
##	def __init__(self, data):
##		data = {k: data[k] for k in ('activity', 'activity_label', 'date',
##									 'code', 'hours', 'comment', )}
##		data['daystr'] = data['date'].strftime('%a').lower()
##		super(QsDayEntry, self).__init__(data)
##
##	def __repr__(self):
##		return ("<QsDayEntry '{activity_label} {username} {daystr} {hours}'>".format(**self))

FmActivityRow = QsActivityRow = FmDayEntry = QsDayEntry = dict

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
	# Same thing with Qshot. Data is vertical already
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

	def get_fm_qs_rows():
		hours = merge_qshot_qore_hours(user, week_dates)
		fm_rows = [row for row in hours if row['source'] == 'qore']
		qs_rows = [row for row in hours if row['source'] == 'qshot']
		return fm_rows, qs_rows
	fm_rows, qs_rows = get_fm_qs_rows()

	days_dict = {d.strftime('%a').lower(): {'date': d, 'placeholder': True}
				 for d in week_dates}

	merged_rows = {}
	# -------------------------------------------------------------------------

	def merge_fm_rows(fm_rows, merged_rows, days_dict):
		for i, fm_row in enumerate(fm_rows):
			key = fm_row['activity']['id']
			if key not in merged_rows:
				entry = FmActivityRow(fm_row)
				merged_rows[key] = entry
				entry['id'] = key
				entry['days'] = days_dict.copy()
				entry['icon'] = qs_read.get_project_icon(entry['qshot_project'],
														 entry['fm_project'])
				entry['qa_hours_id'] = fm_row['id']
			else:
				entry = merged_rows[key]

			day_entry = FmDayEntry(fm_row)
			day_entry['qa_hours_id'] = fm_row['id']
			day_entry['qs_taskwork_id'] = None
			daystr = fm_row['date'].strftime('%a').lower()
			entry['days'][daystr] = day_entry
	merge_fm_rows(fm_rows, merged_rows, days_dict)

	# -------------------------------------------------------------------------

	def merge_qs_rows(qs_row, merged_rows, days_dict):
		for i, qs_row in enumerate(qs_rows):
			key = qs_row['task']['id']
			if key not in merged_rows:
				entry = QsActivityRow(qs_row)
				merged_rows[key] = entry
				entry['id'] = key
				entry['days'] = days_dict.copy()
				entry['icon'] = qs_read.get_project_icon(qs_row['project'], None)
			else:
				entry = merged_rows[key]
			day = qs_row['date'].strftime('%a').lower()
			entry['days'][day] = QsDayEntry(qs_row)

			day_entry = QsDayEntry(qs_row)
			day_entry['qa_hours_id'] = qs_row['id']
			day_entry['qs_taskwork_id'] = None
			daystr = qs_row['date'].strftime('%a').lower()
			entry['days'][daystr] = day_entry
	merge_qs_rows(qs_rows, merged_rows, days_dict)

	# -------------------------------------------------------------------------

	for row in merged_rows.values():
		row['hello'] = 'kw2o02b2'
		row['entity_type'] = c.QCLOCK_DATA
		for day in row['days'].values():
			day['user'] = qshot._entity_hash(user)
			day['activity'] = row['activity']
			
	## cheap hack: add an extra summary row
	#import datetime
	#DAY =  {'activity': None,
    #    'activity_label': u'activity_label',
    #    'activity_name': u'activity_name',
    #    'code': u'code',
    #    'date': datetime.date(2022, 6, 24),
    #    'day_name': 'fri',
    #    'hours': 123.0,
    #    'week': 25,
	#	'icon': None}
	#merged_rows[-1] = {'activity': None,
	#				   'activity_label': u'activity_label',
	#				   'activity_name': u'activity_name',
	#				   'code': u'code',
	#				   'comment': None,
	#				   'days': {'fri': DAY,
	#				   
	#				   
	#							'mon': DAY,     
	#							'tue': DAY,
	#							'wed': DAY,     
	#							'thu': DAY,
	#							'sat': DAY,
	#							'sat': DAY,
	#							'sat': DAY,
	#							'sun': DAY
	#							},
	#				   'entity_type': 'QClock',
	#				   'fetched': None,
	#				   'fm': None,
	#				   'source': 'summary',}
    #
	if hide_empty:
		merged_rows2 = []
		for row in merged_rows.values():
			if any([d.get('hours') for d in row['days'].values()]):
				merged_rows2.append(row)
		return merged_rows2
	return merged_rows.values()