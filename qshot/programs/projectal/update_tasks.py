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
import projectal
from projectal import Task as PoTask
from qshot.api import execute_query
import qshot.programs.projectal.bootstrap
from qshot.programs.projectal import bid_to_date


# update_task.py

HOURS_PER_DAY = 7.5 # base calculations off this, fokkin importnat

class TaskDateTime:
	def __init__(self, qshot_date, po_timestamp):
		self.qs_date = qshot_date
		self.qs_date_utc = qshot_date.replace(tzinfo=timezone.utc)
		self.qs_timestamp = int(self.qs_date_utc.timestamp() * 1000)

		self.po_timestamp = po_timestamp
		self.po_date = dt.datetime.utcfromtimestamp(po_timestamp / 1000)

		self.equal = self.po_timestamp == self.qs_timestamp

	def __repr__(self):
		return ("<TaskDateTime eq: {equal}"
				"\n qs: {qs_date}    {qs_timestamp}"
				"\n po: {po_date}    {po_timestamp}>"
				).format(**self.__dict__)

from qshot.programs.projectal.qshot_helpers import get_qshot_data
ERRORS = []
WARNINGS = []

def sync_qshot_dates_to_projectal(
		projectcode,
		UPDATE_DATES = False,
		UPDATE_STAFF = False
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
			sync_task(task, None, UPDATE_DATES=UPDATE_DATES, UPDATE_STAFF=UPDATE_STAFF)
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
		qs_task, po_task=None, set_description=True,
		UPDATE_DATES=False, UPDATE_STAFF=False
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
		#raise qshot.exc.FindOneError('nada')
		return
	po_previous_values = {k: po_task.get(k) for k in (
	    'startTime', 'closeTime', 'duration','fixedDuration', 'estimatedDuration',
	    'actualDuration', 'totalFixedDuration', 'uuId'
	)}
	if UPDATE_STAFF:
		po_previous_values['staffList'] = [{
			'uuId': stf['uuId'],
			'name': stf['name'],
			'resourceLink': {
				'utilization': stf['resourceLink']['utilization'],
				#'duration': stf['resourceLink']['duration']
			}
		}
		for stf in po_task['staffList']
	]

	# Example data at this point, for use in unit tests:
	__PO_TASK = {
		'uuId': '793ef1d4-83a1-410a-8a82-5097e18fc2ea',
		'name': 'Anim',
		'color': '#f86c6b',
		'startTime': 1245678912456789,
		'closeTime': 2245678912456789,
		'duration': 10560,
		'durationAUM': 'D',
		'progress': 0.9,
		'priority': 'High',
		'taskType': 'Task',
		'description': 'foo',
		'estimatedTimeToComplete': 4896,
		'fixedDuration': 10560,
		'estimatedDuration': 10560,
		'actualDuration': 5664,
		'plannedProgress': 1.0,
		'fullPath': 'Flaklypa - Full Gass\nSequences\nAct 1\nq001.0 - One man show 1/3\nAnim',
		'autoScheduling': False,
		'lockDuration': False,
		'staffList': [{'uuId': '0cf44310-9532-4372-9974-0c4a761efcc4',
					   'name': 'Christos Lampropoulos',
					   'resourceLink': {'uuId': '0126c573-bdc7-45e0-a749-b79a54925bb1',
										'utilization': 0.5,
										'duration': 5664,
										'durationAUM': 'D',
										'quantity': 1},
					   'identifier': '1019' # qshot database id
					   }],
		'order': -4606151995205277946,
		'constraintType': 'As_soon_as_possible',
		'projectRef': 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93',
		'parent': 'ea6e78da-40f9-4a68-ae1f-7806aa6a382b',
		'totalFixedDuration': 10560,
		'identifier': 'tsk/357413',
		'shotcount': 13,
		'seq_seconds': 57,
		'seq': 'q001.0'
	}

	__QS_TASK = {
		'id': 357413,
		'code': 'q001.0_anim',
		'step': 'anim',
		'status': 'rev',
		'bid_days': 23.0,
		'days_adjust': None,
		'start_date': datetime.datetime(2024, 9, 30, 0, 0),
		'due_date': datetime.datetime(2024, 11, 18, 0, 0),
		'pj': '793ef1d4-83a1-410a-8a82-5097e18fc2ea',
		'users': [{
			'id': 1019,
			'pj': '0cf44310-9532-4372-9974-0c4a761efcc4',
			'login': 'chris.lampropoulos'
		}]}


	need_update = []

	if UPDATE_DATES:
		if not all([qs_task['start_date'], qs_task['bid_days']]):
			WARNINGS.append(f"Missing start_date or bid_days on {qs_task['code']}")
			#print(WARNINGS[-1])
		else:
			qs_task['start_date'].strftime('%Y-%m-%d %H:%M:%S')
			#qstask_nineoclock = qs_task['start_date'].replace(
			#	hour=9, minute=0, second=0, microsecond=0
	##		)
			start_time = TaskDateTime(
				qs_task['start_date'].replace( # qshot start date set to 9:00
				    hour=9, minute=0, second=0, microsecond=0
				),
				po_task.get('startTime', 0)
			)
			start_time
			##qshot_start_utc = qs_task['start_date'].replace(tzinfo=timezone.utc)
			#qshot_start_tstamp = int(qstask_utc_nineoclock.timestamp() * 1000)
			#
			if start_time.qs_timestamp != start_time.po_timestamp:
				po_task['startTime'] = start_time.qs_timestamp
				need_update.append('startTime')

			qshot_endtime = bid_to_date.get_schedule(
				start_date=qs_task['start_date'],
				bid_days=qs_task['bid_days'],
				hours_per_day=HOURS_PER_DAY,
				calendar=bid_to_date.CALENDAR,
				print_=False
			)
			end_time = TaskDateTime(qshot_endtime, po_task.get('closeTime', 0))

			if end_time.qs_timestamp != end_time.po_timestamp:
				po_task['closeTime'] = end_time.qs_timestamp
				need_update.append('closeTime')

	if UPDATE_STAFF and qs_task.get('users', []):
		staff_list = []
		for user in qs_task.get('users', []):
			if not user['pj']:
				ERRORS.append('Missing pj on user {id} {login}'.format(**user))
				print(ERRORS[-1])
				continue
			staff_link = {
				'uuId': user['pj'],
				'resourceLink': {
					'utilization': 1.0,
					'duration': 1.0
				}
			}
			staff_list.append(staff_link)

		if sorted([st['uuId'] for st in staff_list]) != sorted([st['uuId'] for st in po_previous_values['staffList']]):
			po_task['staffList'] = staff_list
			need_update.append('staffList')

	#if UPDATE_NAME:
	#	if po_task['name'].startswith('q'):
	#		name = po_task['name'].split(' - ')[-1].capitalize().replace('Shottd', 'ShotTD')
	#		print(po_task['name'], '>>', name)
	#		po_task['name'] = name
	#		po_task.save()
	if need_update:
		if 'startTime' in need_update or 'closeTime' in need_update:
			print('{code}\n   bid: {bid_days}, adjust: {days_adjust}\n   start-end: {start} -  {end}'.format(
				start=qs_task['start_date'].strftime('%A, %B %d') if qs_task['start_date'] else 'x',
				end=qs_task['due_date'].strftime('%A, %B %d') if qs_task['start_date'] else 'x',
				**qs_task
				))
		if 'staffList' in need_update:
			print('{code}\n   previous staff: {prev_staff}, new staff: {new_staff}'.format(
				prev_staff = sorted([st['name'] for st in po_previous_values['staffList']]) ,
				new_staff = [usr['login'] for usr in qs_task['users']],
				**qs_task
				))
		sync_date = dt.datetime.now().strftime('%b %d, %Y - %H:%M:%S')
		if set_description:
			old_description = po_task['description'].split('synced from Qshot: ')[-1]

			po_task['description'] = ( # 'fixedDuration', 'estimatedDuration', 'actualDuration', 'totalFixedDuration'
				f"{ qs_task['code'] } - bid: { qs_task['bid_days']}"
				f'\nsynced from Qshot: { sync_date }'
				f"\n\n{ po_previous_values }"
				#f'\nPrevious duration: { sec2days(po_previous_values["duration"]) }'
				#f'\nPrevious estimatedDuration: { sec2days(po_previous_values["estimatedDuration"]) }'
				#f'\nPrevious actualDuration: { sec2days(po_previous_values["actualDuration"]) }'
				#f'\nPrevious totalFixedDuration: { sec2days(po_previous_values["totalFixedDuration"]) }'
			)
			if old_description:
				po_task['description'] += '\n%s\n%s' % ('-'*66, old_description)
		# WARNING:root:Entity links were modified but entity not fetched with links.
		# For better performance, include the links when getting the entity. qs_task

		try:
			po_task.save()
##			print(f"Updated Projectal qs_task {po_task['name']} ({po_task['uuId']}).")
		except Exception as e:
			ERRORS.append(f"Error saving Projectal qs_task {po_task['name']} ({po_task['uuId']}): {e}")
			print(ERRORS[-1])
##	elif ERRORS:
##		print('\n '.join(ERRORS))
####	else:
##		print(f"No update needed for Projectal qs_task {po_task['name']} ({po_task['uuId']}).")

def ts2dt(timestamp):
	return dt.datetime.utcfromtimestamp(timestamp / 1000).strftime("%A, %B %d %H:%M")
def sec2days(sec):
	return sec

if __name__ == '__main__':
	sync_qshot_dates_to_projectal('fullgass', UPDATE_STAFF=True, UPDATE_DATES=True)
	ERRORS
"""

	# TESTING THIS STUFF ON ONE TASK!
	QS_TASK = {
		'id': 370254,
		'code': 'q002.0_comp',
		'step': 'comp',
		'status': 'wtg',
		'bid_days': 2.0,
		'days_adjust': None,
		'start_date': datetime.datetime(2024, 10, 31, 0, 0),
		'due_date': datetime.datetime(2024, 11, 4, 0, 0),
		'pj': '3e1442d4-357a-4b11-b639-71dd6644ee13',
		'users': []
	}
##	PoTask.query(filter)
##	PoTask.query(
##			filter=[["TASK.identifier", "eq", 'tsk/370254']],
##			links = ['staff']
##		)

	PO_TASK = {
		'uuId': '3e1442d4-357a-4b11-b639-71dd6644ee13',
		'name': 'Comp',
		'color': '#e78eb7',
		'startTime': 1730332800000,
		'closeTime': 1730678400000,
		'duration': 960,
		#'progress': 0.0,
		#'priority': 'High',
		'taskType': 'Task',
		'description': 'Bid Days: 2.0',
		#'actualCost': 0.0,
		#'actualCostNet': 0.0,
		#'estimatedCost': 0.0,
		#'estimatedCostNet': 0.0,
		#'estimatedTimeToComplete': 960,
		#'plannedCost': 0.0,
		#'plannedCostNet': 0.0,
		'fixedDuration': 960,
		'estimatedDuration': 960,
		'actualDuration': 0,
		'plannedProgress': 0.0,
		'fullPath': 'Flaklypa - Full Gass\nSequences\nAct 1\nq002.0 - Solans ambisjoner 1/2\nComp',
		'autoScheduling': True,
		'lockDuration': False,
		'staffList': [{
			'uuId': 'c1481262-fa13-44a3-abc2-fd3be135e183',
			'name': 'Johannes Gustafsson',
			'resourceLink': {
				'uuId': '3397b35c-e8ce-4ba8-8e32-fd852969205e', 'utilization': 1.0, 'quantity': 1
				},
			'identifier': '995'
		}],
		'order': -4582171227909455544,
		'constraintType': 'As_soon_as_possible',
		'projectRef': 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93',
		'parent': '592ab1c6-2e12-4896-bd52-da6f314db94f',
		'totalFixedDuration': 960,
		'identifier': 'tsk/370254',
		'shotcount': 8,
		'seq_seconds': 44,
		'seq': 'q002.0'
	}
	PO_TASK = PoTask.query(
	    filter=[["TASK.uuId", "eq", '3e1442d4-357a-4b11-b639-71dd6644ee13']],
	    #links = ['staff']
	)[0]



	# Note that while 'bid' is 2 days, start/end is thursday til monday cause of weekend
	_PO_START = dt.datetime.utcfromtimestamp(
		int(PO_TASK['startTime']) / 1000
	).strftime('%A, %B %d %H:%M') # 'Thursday, October 31 00:00'

	_PO_END = dt.datetime.utcfromtimestamp(
		int(PO_TASK['closeTime']) / 1000
	).strftime('%A, %B %d %H:%M') # 'Monday, November 04 00:00'


	sync_task(QS_TASK, PO_TASK, UPDATE_DATES=True)
"""
