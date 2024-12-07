"""
**Explanation:**

1. **get_qshot_tasks_with_pj**
   - `get_qshot_tasks_with_pj` fetches tasks from QShot where `pj` is not null.
   - It selects relevant fields, and transforms the result into a list of dicts.

2. **sync_qshot_dates_to_projectal**
   - Iterates over each task fetched from QShot.
   - It Retrieves the corresponding Projectal task using the `pj` field (which contains the Projectal `uuId`).
   - Parses the `start_date` and `due_date` from the QShot task, handling different date formats.
   - Compares the dates with those in the Projectal task and updates them if they differ.
   - Saves the updated Projectal task.

"""


import datetime
import datetime as dt
from datetime import timezone
import typing
from typing import Optional as opt
import projectal
from projectal import Task as PoTask
from qshot.api import execute_query
import qshot.programs.projectal.bootstrap
from qshot.programs.projectal import bid_to_date
from qshot.programs.projectal import qshot_helpers


# update_task.py

HOURS_PER_DAY = 7.5

class TaskDateTime:
	def __init__(self, qshot_date, po_timestamp):
		self.qs_date = qshot_date
		self.qs_date_utc = qshot_date.replace(tzinfo=timezone.utc)
		self.qs_timestamp = int(self.qs_date_utc.timestamp() * 1000)

		self.po_timestamp = po_timestamp
		self.po_date = dt.datetime.utcfromtimestamp(po_timestamp / 1000)

		#self.po_timestamp(_new = po_timestamp
		self.po_timestamp_new = self.qs_timestamp
		self.po_date_new = dt.datetime.utcfromtimestamp(self.po_timestamp_new / 1000)

		self.equal = self.po_timestamp == self.qs_timestamp

	def __repr__(self):
		return ("<TaskDateTime eq: {equal}"
				"\n qs: {qs_date}  {qs_timestamp}"
				"\n po: {po_date}  {po_timestamp}"
				"\n po new: {po_date_new}  {po_timestamp_new}>"
				).format(**self.__dict__)

	def format_date(self, key, hours=True):
		date = getattr(self, key)
		if date:
			return (
				date.strftime('%b %d %H:%M')
				if hours
				else date.strftime('%b %d')
			)
		return 'x'

from qshot.programs.projectal.qshot_helpers import get_qshot_data
ERRORS = []
WARNINGS = []

def sync_qshot_dates_to_projectal(
		projectcode,
		update_dates = False,
		update_staff = False,
		set_description = True,
		force = False
	):
	# Fetch seqs with tasks and users from Qshot
	sequences = get_qshot_data(projectcode)

	count = 0
	for sequence in sequences:
		"""
		Projectal Sequence (SummaryTask)  may look like this: ::

		   {'id': 5217, 'code': 'q001.0', 'title': 'One man show 1/3', 'status': 'rev',
		   'shot_count': 13, 'cut_duration': 1370, 'seconds': '57.08', 'sequence_type': 'Act 1',
		   'pj': 'ea6e78da-40f9-4a68-ae1f-7806aa6a382b',
		   'tasks': [<QsTask 'q001.0_anim'>, <QsTask 'q001.0_cfx'>, etc]}

		And a Task: ::

		   {'id': 357413, 'code': 'q001.0_anim', 'step': 'anim', 'status': 'rev',
		   'bid_days': 22.0,
		   'days_adjust': None,
		   'pj': '793ef1d4-83a1-410a-8a82-5097e18fc2ea',
		   'start_date': datetime.datetime(2024, 9, 30, 0, 0),
		   'due_date': datetime.datetime(2024, 11, 18, 0, 0),
		   'users': [<QsUser 'chris.lampropoulos'>]}
		"""
		for task in sequence['tasks']:
			sync_task(
				task, None, set_description, update_dates, update_staff, force
			)
			count += 1

def _fetch_po_task(uuId, staff=True):
	# type: (str) -> PoTask
	try:
		po_task = PoTask.query(
			filter=[["TASK.uuId", "eq", uuId]],
			links = ['staff'] if staff else None
		)
	except Exception as e:
		print(f"Error fetching Projectal task with uuId {uuId}: {e}")
		return
	if not po_task:
		print(f"Projectal task not found for uuId {uuId}")
		return
	po_task = po_task[0]
	return po_task

from  qshot.programs.projectal.cache import CALENDAR

def sync_task(
		qs_task: qshot_helpers.QsTask,
		po_task: opt[PoTask] = None,
		set_description = True,
		update_dates = False,
		update_staff = False,
		force = False
	):
	if not qs_task:
		WARNINGS.append('No Qshot task')
		return
	if not qs_task.get('pj'):
		WARNINGS.append('`pj` (projectal uuID) not set on Qshot task')
		return
	# Get the Projectal qs_task
	if not po_task:
		po_task = _fetch_po_task(qs_task['pj'])
	if not po_task:
		ERRORS.append(f"No task found with uuId {qs_task['pj']}, for Qshot task {qs_task}")
		print(ERRORS[-1])
		return
	po_previous_values = {k: po_task.get(k) for k in (
	    'startTime', 'closeTime', 'duration','fixedDuration', 'estimatedDuration',
	    'actualDuration', 'totalFixedDuration', 'uuId'
	)}
	if update_staff:
		po_previous_values['staffList'] = [{
			'uuId': stf['uuId'],
			'name': stf['name'],
			'resourceLink': {
				'utilization': stf['resourceLink']['utilization'],
				'duration': stf['resourceLink']['duration']
			}
		}
		for stf in po_task['staffList']
	]

	need_update = {}

	if update_staff and qs_task.get('users', []):
		staff_list = []
		for user in qs_task.get('users', []):
			if not user['pj']:
				ERRORS.append('Missing pj on user {id} {fm_nickname}'.format(**user))
				print(ERRORS[-1])
				continue
			staff_link = {
				'uuId': user['pj'],
				'name': user['fm_nickname'],
				'resourceLink': {
					'utilization': 0,
					'duration': 0
				}
			}
			staff_list.append(staff_link)

		old_uuids = sorted([st['uuId'] for st in staff_list])
		new_uuids = sorted([st['uuId'] for st in po_previous_values['staffList']])
		if force or old_uuids != new_uuids:
			#po_task['staffList'] = staff_list
			need_update['staffList'] = staff_list

	if update_dates:
		if not all([qs_task['start_date'], qs_task['bid_days']]):
			WARNINGS.append(f"Missing start_date or bid_days on {qs_task['code']}")
			#print(WARNINGS[-1])
		else:
			qs_task['start_date'].strftime('%Y-%m-%d %H:%M:%S')

			start_time = TaskDateTime(
				qs_task['start_date'].replace( # qshot start date set to 9:00
				    hour=9, minute=0, second=0, microsecond=0
				),
				po_task.get('startTime', 0)
			)

			if force or (start_time.qs_timestamp != start_time.po_timestamp):
				assert start_time.po_timestamp_new == start_time.qs_timestamp
				#po_task['startTime'] = start_time.po_timestamp_new
				need_update['startTime'] = start_time

##			qs_task['bid_days']  = 0.5
			endtime_args = {
				'start_date': qs_task['start_date'],
				'bid_days': qs_task['bid_days'],
				'hours_per_day': HOURS_PER_DAY,
				'calendar': bid_to_date.CALENDAR,
				'print_': False
			}
			qshot_endtime = bid_to_date.get_schedule(**endtime_args)

			end_time = TaskDateTime(
				qshot_endtime,
				po_task.get('closeTime', 0) #po_task.get('closeTime', 0)
			)

			if force or (end_time.qs_timestamp != end_time.po_timestamp):
				assert end_time.po_timestamp_new == end_time.qs_timestamp
				#po_task['closeTime'] = end_time.qs_timestamp
				need_update['closeTime'] = end_time

			#start_time = datetime.datetime(2024, 12, 3, 9, 0)# qs_task['start_date']
			#bid_days = 0.5
			#hours_per_day = 7.5

			if 'startTime' in need_update or 'closeTime' in need_update:
				duration = dt.timedelta(minutes=HOURS_PER_DAY * qs_task['bid_days'])
				need_update['duration'] = duration.seconds # Bid days in minutes

	"""
	from datetime import datetime, timedelta
	hours_per_day = 7.5
	bid = 0.52
	start_time = datetime.strptime("09:00", "%H:%M")
	duration = timedelta(minutes=hours_per_day * bid * 60)
	end_time = start_time + duration
	print('End:', end_time.strftime("%H:%M"))
	"""
	if need_update:
		message = ''
		if any([x in need_update for x in ('startTime', 'closeTime', 'duration')]):
			start, end = need_update.get('startTime'), need_update.get('closeTime')
			message = (
				'{qs[code]} (bid: {qs[bid_days]}{adjust}) - synced {sync_date}\n'
				'   START: qs:{qs_start} -  p old:{po_start} - p new:{po_start_new}\n'
				'       END: qs:{qs_start} -  p old:{po_end} - p new:{po_end_new}'.format(
					qs = qs_task,
					qs_start = start.format_date('qs_date', hours=False),
					po_start = start.format_date('po_date', hours=True),
					sync_date = dt.datetime.now().strftime('%b %d, %Y - %H:%M:%S'),
					po_start_new = start.format_date('po_date_new', hours=True),
					qs_end = end.format_date('qs_date', hours=False),
					po_end = end.format_date('po_date', hours=True),
					po_end_new = end.format_date('po_date_new', hours=True),
					adjust = f" + {qs_task['days_adjust']} adjust" if qs_task['days_adjust'] else ""
				)
			)
			po_task['startTime'] = start.po_timestamp_new
			po_task['closeTime'] = end.po_timestamp_new
			po_task['duration'] = need_update['duration']
			po_task['fixedDuration'] = need_update['duration']
			po_task['autoScheduling'] = False
			po_task['description'] = message

		if 'staffList' in need_update:
			#print('\n   previous staff: {prev_staff}, new staff: {new_staff}'.format(
			#	prev_staff = sorted([
			#		st['name'] for st in po_previous_values['staffList']
			#		]) ,
			#	new_staff  = sorted([usr['name'] for usr in need_update['staffList']]),
			#	**qs_task
			#	))
			po_task['staffList'] = need_update['staffList']
		print(message)

		# WARNING:root:Entity links were modified but entity not fetched with links.
		# For better performance, include the links when getting the entity. qs_task
		try:
			po_task.save()
##			print(f"Updated Projectal qs_task {po_task['name']} ({po_task['uuId']}).")
		except Exception as e:
			ERRORS.append(f"Error saving Projectal qs_task {po_task['name']} ({po_task['uuId']}): {e}")
			print(ERRORS[-1])
	elif ERRORS:
		print('\n '.join(ERRORS))
	else:
		print(f"No update needed for Projectal qs_task {po_task['name']} ({po_task['uuId']}).")

def ts2dt(timestamp):
	return dt.datetime.utcfromtimestamp(timestamp / 1000).strftime("%A, %B %d %H:%M")
def sec2days(sec):
	return sec

if __name__ == '__main__':
	sync_qshot_dates_to_projectal('fullgass', update_staff=True, update_dates=True)
	ERRORS