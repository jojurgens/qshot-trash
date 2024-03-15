from .taskwork import *
from qshot.apps.qclock.config import columnkeys  as _

# most of the following is some revolting shit code that will be
# completely removed once QClock row refactor is done, promise!



def convert_stupid_schema(rows, specific_day=None, timerange=None):
	# Turn list of hours into something nore readable and CoPilot'able
	def _shitballz(row):
		return {
			'taskgroup': {'code':      row[_.qr_taskgroup]['code'], 'id': row[_.qr_taskgroup]['id']},
			'project':   {'code':      row[_.qr_project]['code'],   'id': row[_.qr_project]['id']},
			'user':      {'shortname': row[_.qr_user]['shortname'], 'id': row[_.qr_user]['id']},
			'task':      {'code':      row[_.qr_task]['code'],      'id': row[_.qr_task]['id']}
		}

	def dayDingDong(day):
		if 'date' in day:
			return {
				'date': day.date,
				'hours': day.hours,
				'id': day.id,
				'code': day.code,
				#'comment': day.comment,
				'status': day.status,
				'day': day.date.strftime('%A')
			}
		else:
			return {
				'date': day.date,
				'hours': day.hours,
				'id': day.id,
				'code': day.code,
				#'comment': day.comment,
				'status': day.status,
				'day': day.date.strftime('%A')
			}

	print('[APR] Submit from qclock - get rows')
	data = []
	for row in rows:
		day_default = _shitballz(row)
		for day in row[_.qr_days].values():
			if specific_day and specific_day.date != day.date:
				continue
			day_data = dayDingDong(day)
			day_data.update(day_default)
			data.append(day_data)
	return data

def convert_stupid_schema2_hoursPage(rows, specific_day=None, timerange=None):
	#  More ugly code needed until we merge schemas
	def _shitballz(row):
		return {
			'taskgroup': {'code': row['taskgroup']['label'],'id': row['taskgroup']['id']},
			'project': {'code': row['project']['code'],'id': row['project']['id']},
			'user': {'shortname': row['user']['shortname'],'id': row['user']['id']},
			'task': {'code': row['task']['code'],'id': row['task']['id']}
		}
	def dayDingDong(day):
		day = day.copy()
		day['day'] = day['date'].strftime('%A')
		return day

	print('[APR] Submit from qclock - get rows')
	data = []
	for row in rows:
		day_default = _shitballz(row)
		for day in row['dates'].values():
			if day['id']:
				#if specific_day and specific_day.date != da['date']:
				#	continue
				day_data = dayDingDong(day)
				day_data.update(day_default)
				data.append(day_data)
	return data

def validate_hours_before_submit(rows, timerange):
	# type: (list[dict] , list[dt.date]) -> tuple[bool, str]
	# Still relies on silly QClock column names, but that will be fixed soon

	from qshot.apps.qclock.config import columnkeys as _
	message = []

	# Sum all hours
	all_hours = sum([day['hours'] for day in rows])
	approved_hours = sum([day['hours'] for day in rows if day['status']=='apr'])
##	#sum_by_day = (day['day'], day['hours']) for day in data}

	if not all_hours:
		return False, 'Found no hours to submit.'

	# FIX THIS:
	#List of days that are included in `timerange`
	workweek_days = [
		t.strftime('%A') for t in timerange
		  if t.strftime('%A') in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
	]
	weekend_days = [
		t.strftime('%A') for t in timerange
		  if t.strftime('%A') in ['Saturday', 'Sunday']
	]

	sum_by_day = {day: 0 for day in workweek_days + weekend_days}
	for entry in rows:
		if entry['day'] in sum_by_day: # meaning it's within the month we're interested in
			sum_by_day[entry['day']] += entry['hours']

	days_w_no_hours = [day for day in workweek_days if sum_by_day[day] == 0]
	days_w_less     = [day for day in workweek_days if sum_by_day[day] < 7.4
					   and day not in days_w_no_hours]
	days_w_more     = [day for day in workweek_days if sum_by_day[day] > 7.6]
	if days_w_no_hours:
		message.append('You have no hours on %s' % ', '.join(days_w_no_hours))

	if days_w_less:
		message.append('You have less than 7.5 hours on %s' % ', '.join(days_w_less))

	if days_w_more:
		message.append('You have more than 7.5 hours on %s' % ', '.join(days_w_more))

	if sum([sum_by_day[day] for day in weekend_days]):
		message.append('You have worked on a weekend')

	# Show how many hours have been logged combined
	if approved_hours and (all_hours - approved_hours) <= 0:
		message.append('All %s hours have already been approved' % approved_hours)
	else:
		if approved_hours:
			message.append(
				'Found %s hours to submit. (%s hours already approved)'
				% ((all_hours - approved_hours), approved_hours)
			)
		else:
			message.append('Found %s hours to submit' % (all_hours - approved_hours))

	# Total expected hours per week is 37.5, so warn if less or more -
	# but ONLY if all days are within the same month
	all_days_are_in_same_month = len(set([date.month for date in timerange])) == 1
	if all_days_are_in_same_month and len(timerange)==7:
		total_expected = 37.5
		if all_hours < total_expected:
			message.append('This is %s hours less than the required 37.5' % (total_expected - all_hours))
		elif all_hours > total_expected:
			message.append('This is %s hours more than the required 37.5' % (all_hours - total_expected))

	return True, '\n\n'.join(message).replace('.0 ', ' ')

def hours_page_message(rows2):
	year, month = rows2[0]['date'].year, rows2[0]['date'].month
	entries_by_date = {}
	entries_with_hours = []
	for day in rows2:
		date = day['date']
		datestr = date.strftime('%Y-%m-%d')
		entries_by_date.setdefault(datestr, [])
		entries_by_date[datestr].append(day)
		if day['hours']:
			entries_with_hours.append(day)

	import datetime as dt
	grouped_by_weeknumber = {}
	for datestr, day_entries in entries_by_date.items():
		weeknumber = day_entries[0]['date'].isocalendar()[1]
		grouped_by_weeknumber.setdefault(weeknumber, []).extend(day_entries)

	messages_by_week = {}
	for weeknumber, rows in grouped_by_weeknumber.items():
		monday = dt.datetime.strptime('{year}-W{week}-1'.format(
			year=rows[0]['date'].year, week=weeknumber), "%Y-W%W-%w"
		)
		dates_in_week = [
			monday + dt.timedelta(days=i)
			for i in range(7)
		]
		dates_in_week_this_month = [
			d for d in dates_in_week if
			d <= dt.datetime.now() and (d.year, d.month) == (year, month)
		]
		# Remove any dates that are in the future
		if dates_in_week_this_month:
			valid, message = validate_hours_before_submit(
				rows, dates_in_week_this_month
			)
			messages_by_week[weeknumber] = (valid, message, dates_in_week_this_month)

	message_text_by_week = ['<table>']
	for weeknumber in sorted(messages_by_week):
		(valid, message, dates_in_week) = messages_by_week[weeknumber]
		html = (
			'<tr>'
			'<td valign=top><b>Week %s</b><br>%s-%s</td>'
			'<td> </td>'
			'<td>%s</td>'
			'</tr>'
			'<tr><td></td><td></td></tr>'
		) % (
			 weeknumber,
			 dates_in_week[0].strftime('%B %d'),
			 dates_in_week[-1].strftime('%d'),
			 message.replace('\n\n', '<br>').replace('\n', '<br>')
		)
		message_text_by_week.append(html)

	return (
		any([w[0] for w in messages_by_week.values()]),
		'\n'.join(message_text_by_week) + '\n</table>'
	)

def submit_to_db(self, rows, status):
	"""
	for example:

	rows = [{
	    'date': datetime.date(2024, 3, 1),
	    'day': 'Friday',
	    'hours': 19.0,
	    'id': 159896,
		'code': 'fullgass/Animasjon - Char model/Julian/ip',
	    'project': {'code': 'fullgass', 'id': 1692},
	    'status': 'apr',
	    'task': {'code': 'lPen_model', 'id': 345704},
	    'taskgroup': {'code': '46: Animasjon / Prop model (462073))', 'id': 2209},
	    'user': {'id': 15, 'shortname': 'Jo'}}]
	status = rev

	valod status names/values:
	(
		('Submit to Approval', 'rev'),
		('Revoke Submit', ''),
		('Start Reviewing', 'chk'),
		('Reject', 'rej'),
		('Approve', 'apr'),
		)
	"""
	text = []
	rows = sorted(rows, key=lambda x: x['date'])
	for row in rows:
		if not row['id']:
			text.append(
				u"[apr]    skip {project[code]}/{task[code]}, {day}"
				.format(new_status=status, **row)
			)
		else:
			if row['status'] != 'rev':
				text.append(
					u"[apr]    UPDATE {task[code]}/{id}, {day}, {date}: '{status}' > 'rev' ({hours} hours)"
					.format(new_status=status, **row)
				)
	print('\n'.join(text))

	from qshot.sql.model import TaskWork

	ids = [row['id'] for row in rows]
	taskworks = TaskWork.find(TaskWork.id.in_(ids))
	print(u"[APR] Set status '%s' on %i shitballs" % (status, len(taskworks)))
	for tw in taskworks:
		tw.status = status

	TaskWork.commit()

	print(u"[APR] Refresh gui")
	if hasattr(self.app18, '_set_qclock_context'):
		self.app18._set_qclock_context(why='reloadClicked', force=True)
	else:
		self.reloadGridFromPage()

