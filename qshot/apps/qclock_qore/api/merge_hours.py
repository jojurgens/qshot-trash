# ToDo:
#  Get fm and qs hours for specific time range, not just one week at a time

from __future__ import absolute_import
from qshot.qsix import range2, map2

import logging
import datetime as dt
import qshot
from qshot import helpers as h, constants as c
from . import qshot_hours as qs_read
from . import qore_hours as fm_read
from . import qore_activities
from . import _debug as qdbg
from .. import config
LOG = logging.getLogger(__name__)

def _merge_qshot_qore_hours(user, dates=None):
	"""
	1. Fetch horizontal timesheet rows from Qore - with one column
	   for each day in the month
	2. Rotate so that we get individual entries per day.
	3. Merge that with corresponding data from Qshot (that is already
	   in a vertical fornat)
	"""
	LOG.info('_merge_qshot_qore_hours')
	# Get activity data in original Qore format
	fm_horizontal = _get_fm_hours(user, dates)

	# Rotate original Qore rows so that one row with 31 day coluns is turned
	# into 28 to 31 individual rows
	fm_vertical = fm_read.rotate_fm_rows(fm_horizontal)
	#row for row in fm_vertical if row['s']
	if qdbg.MAP_STUFF:
		fm_vertical = map2(FmVerticalEntry, fm_vertical)

	# Debug: Remove all entries without values, just to make it easier to hunt down bugs
	#if qshot.DEBUGMODE:
	#	fm_vertical = [x for x in fm_vertical if x.hours]

	# Weed out entries that aren't part of requested date range
	fm_vertical_in_daterange = \
		sorted([row for row in fm_vertical if row['date'] in dates],
					 key=lambda x: (x['date'], x['activity_label']))


	## for row in fm_vertical_in_daterange: print('{id} - {date}: {activity_label} - {hours} hrs'.format(**row))

	# Add a whole bunch of empty values to fm rows, so that they have the same
	# dict keys as the Qshot rows will have
	for row in fm_vertical_in_daterange:
		row.update(
			{k:None for k in ['fm', 'project', u'project_id', 'user_id', 'username',
							  'created_by_id', 'created_by_str',
							  'entity_type', 'fetched', 'groupname', 'name',
							  'retired', 'status', 'step', 'task', 'task_id',
							  'updated_at', u'updated_by_id', 'updated_by_str']})
		row['created_at'] = row.pop('created')

	# -------------------------------------------------------------------------
	# Same thing with Qshot. Data is vertical already
	qs_rows = qs_read.get_qs_hours(user['id'], dates, fm_vertical_in_daterange)

	result = sorted(fm_vertical_in_daterange + qs_rows, key= lambda x: x['date'])
	## for row in result:print('{source} {date} ({day_name}) - {activity_label}  - {hours} hrs'.format(**row))

	return result

def _get_fm_hours(user, dates=None):
	# Get activity data in original Qore format
	LOG.info('_get_fm_hours')
	months = sorted(set([d.month for d in dates]))#type: ignore
	filters = {
		'conditions': [['sheet_employee_id', 'is', user['fm']],
					   ['sheet_year', 'is', config.YEAR],
					   ['sheet_month', 'is', months]],
		'operator': 'all'}
	# The original Qore/Filemaker row, with individual columns per day
	fm_horizontal = fm_read.get_fm_hours(filters,
										 qshot_activities=False,
										 get_qshot_projects=True,
										 get_qshot_users=False)
	for row in fm_horizontal:
		row['duplicate'] = False
	# for row in fm_horizontal: print('{id} - {sheet_month}: {activity_label}'.format(**row))
	grouped = {}
	for row in fm_horizontal:
		# I fucking hate this
		if any([x in row['code'] for x in qore_activities.TIME_OFF_ACTIVITIES]):
			continue # ferie etc
		key = (row['sheet_month'], row['activity_number'],
			   row['project_id'], row['activity']['label'])
		grouped.setdefault(key, [])
		grouped[key].append(row)

	text, duplicates = [], {}
	for key, entries in grouped.items():
		if len(entries)>1:
			for row in entries:
				row['duplicate'] = True
			text.append(u'{count} entries: {fm_employee[nickname]}'
						u' - {fm_project[code]}/{activity[label]}'
			            .format(count=len(entries), **row)) # type: ignore
			duplicates[key] = entries

	if duplicates:
		try:
			print(u'\n'.join(text))
			raise RuntimeError(u'Duplicate Qore rows on %s, %s'
							   % (user['code'],
								  dt.datetime.now().strftime('%Y-%m-%d')))
		except:
			from qshot.lib.qdebug import reporter
			reporter.report_exception()
	return fm_horizontal

def get_weekview_hours(user, week, hide_empty=False):
	"""
	Take the result from _merge_qshot_qore_hours() and rotate it horizontally
	for gui display
	"""
	week_start = h.days_in_week(config.YEAR, week)[0]
	week_dates = [week_start + dt.timedelta(days=d) for d in range2(7)]
	del week_start

	def get_fm_qs_rows():
		hours = _merge_qshot_qore_hours(user, week_dates)
		fm_rows = [row for row in hours if row['source'] == 'qore']
		qs_rows = [row for row in hours if row['source'] == 'qshot']
		return fm_rows, qs_rows
	fm_rows, qs_rows = get_fm_qs_rows()

	default_days_dict = {
		d.strftime('%a').lower(): {'date': d, 'placeholder': True ,'hello': '320292j'}
		for d in week_dates
	}


	merged_rows = {}
	# -------------------------------------------------------------------------

	def merge_fm_rows(fm_rows, merged_rows, default_days_dict):
		##print(u'\n'.join([u'{id} {projectname} {activity_label}'
		##				  ' (ac:{activity[id]}, hr: {id})'.format(**row)
		##				  for row in fm_rows if row['activity_label']=='TECH FIX']))
		for i, fm_row in enumerate(fm_rows):
			##if fm_row['id']==23330: # fuck 200820
			##	fm_row
			key = fm_row['activity']['id'] or 0
			if key not in merged_rows:
				fm_activity_row = qdbg.FmActivityRow(fm_row.copy()) \
					if qdbg.MAP_STUFF else fm_row.copy()
				merged_rows[key] = fm_activity_row
				fm_activity_row['id'] = int(key) * -1
				fm_activity_row['days'] = default_days_dict.copy()
				fm_activity_row['qa_hours_id'] = fm_row['id']
				fm_activity_row['icon'] = \
					qs_read.get_project_icon(fm_activity_row['qshot_project'],
											 fm_activity_row['fm_project'])
			else:
				fm_activity_row = merged_rows[key]

			day_entry = qdbg.FmDayEntry(fm_row) \
				if qdbg.MAP_STUFF else fm_row.copy()
			day_entry['qa_hours_id'] = fm_row['id']
			day_entry['qs_taskwork_id'] = None
			daystr = fm_row['date'].strftime('%a').lower()
			fm_activity_row['days'][daystr] = day_entry
	merge_fm_rows(fm_rows, merged_rows, default_days_dict)

	# -------------------------------------------------------------------------
	"""
	def merge_qs_rows(qs_row, merged_rows, default_days_dict):
		for i, qs_row in enumerate(qs_rows):
			taskwork_id = qs_row['id']
			task_id = qs_row['task']['id']
			#qlock_taskrow_copy =
			if task_id not in merged_rows:
				qlock_taskrow = qs_row#.copy()
				if qdbg.MAP_STUFF:
					qlock_taskrow = qdbg.QsActivityRow(qlock_taskrow)
				#qlock_taskrow = qdbg.QsActivityRow(qlock_taskrow) \
				#	if qdbg.MAP_STUFF else qs_row
				qlock_taskrow['FUCK YOUR FACE'] = 'hard'
				#if qdbg.MAP_STUFF:
				#	qlock_taskrow = qdbg.QsActivityRow(qs_row.copy())
				#else:
				#	qlock_taskrow = qs_row.copy()
				merged_rows[task_id] = qlock_taskrow
				#if qlock_taskrow['id'] == task_id:
				#	task_id
				#qlock_taskrow['qs_taskwork_id'] = None #qlock_taskrow['id']
				qlock_taskrow['id'] = task_id # oh no, this could be wrong but not sure of side effects

				qlock_taskrow['days'] = default_days_dict.copy()
				qlock_taskrow['icon'] = qs_read.get_project_icon(qs_row['project'], None)
			else:
				qlock_taskrow = merged_rows[task_id]

			day = qs_row['date'].strftime('%a').lower()
			qlock_taskrow['days'][day] = qdbg.QsDayEntry(qs_row) if qdbg.MAP_STUFF else qs_row

			day_entry = qdbg.QsDayEntry(qs_row) if qdbg.MAP_STUFF else qs_row
			day_entry['qa_hours_id'] = None
			day_entry['qs_taskwork_id'] = qs_row['id']
			assert taskwork_id == qs_row['id']
			# Even though day qlock_taskrow represents a TaskWork record, set it's id
			# to task id. This is due to an older bug, where I really don't know
			# what the side effects of fixing gthat bug will be
			day_entry['id'] = task_id
			#if qs_row['id']==task_id:
			#	task_id
			#else:
			#	qshot

			#day_entry['qs_taskwork_id'] = qs_row['id']
			daystr = qs_row['date'].strftime('%a').lower()
			qlock_taskrow['days'][daystr] = day_entry

			tw_ids = [d['qs_taskwork_id']
					  for d in qlock_taskrow['days'].values()
					  if d.get('qs_taskwork_id')]
			qlock_taskrow['qs_taskwork_ids'] = ','.join(map(str, tw_ids))
			#return qlock_taskrow

		# updates merged_rows:
		merge_qs_rows(qs_rows, merged_rows, default_days_dict)
		"""

	def merge_qs_rows(qs_row, merged_rows, default_days_dict):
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