"""
Redundancy and Clutter:
The sync_task method is overly long and mixes logic with error handling and output, reducing maintainability.

Inconsistent Error Handling:
Uses both self.ERRORS lists and direct print statements for errors. A structured logging or error-handling system would be cleaner.

Hardcoded Values:
For example, hour=9 is repeated, which should be a constant.

Code Style:
Mixed use of camelCase and snake_case. Inconsistent formatting in docstrings and comments.

Overuse of try/except:
Exception handling is scattered and not always specific, masking potential errors.

Unused Functions:
ts2dt and sec2days are defined but not used.
"""
import datetime as dt
from datetime import timezone
from typing import Optional

from projectal import Task as PoTask
from qshot.programs.projectal import bid_to_date, qshot_helpers
from qshot.programs.projectal.qshot_helpers import get_qshot_data

HOURS_PER_DAY = 7.5

class Config:
    hours_per_day = 7.5
    start_hour = 9
    start_minute = 0


class DateEntry:
    def __init__(self, qshot_date, po_timestamp):
        self.qs_date = qshot_date
        self.qs_date_utc = qshot_date.replace(tzinfo=timezone.utc)
        self.qs_timestamp = int(self.qs_date_utc.timestamp() * 1000)
        self.po_timestamp = po_timestamp
        self.po_date = dt.datetime.utcfromtimestamp(po_timestamp / 1000)
        self.po_timestamp_new = self.qs_timestamp
        self.po_date_new = dt.datetime.utcfromtimestamp(self.po_timestamp_new / 1000)
        self.equal = self.po_timestamp == self.qs_timestamp

    def __repr__(self):
        return (
            f"<{self.__class__.__name__} eq: {self.equal}"
            f"\n qs: {self.qs_date}  {self.qs_timestamp}"
            f"\n po: {self.po_date}  {self.po_timestamp}"
            f"\n po new: {self.po_date_new}  {self.po_timestamp_new}>"
        )

    def format_date(self, key, hours=True):
        date = getattr(self, key)
        if date:
            return date.strftime('%b %d %H:%M') if hours else date.strftime('%b %d')
        return 'x'


class StartDate(DateEntry):
    pass


class CloseDate(DateEntry):
    pass


class DurationEntry:
    def __init__(self, bid_days, hours_per_day):
        self.bid_days = bid_days
        self.hours_per_day = hours_per_day
        self.duration_minutes = int(hours_per_day * bid_days * 60)
        self.duration_seconds = self.duration_minutes * 60


class TaskSyncer:
    def __init__(self, projectcode):
        self.projectcode = projectcode
        self.ERRORS = []
        self.WARNINGS = []
        Config.hours_per_day = HOURS_PER_DAY

    def fetch_qshot_data(self):
        return get_qshot_data(self.projectcode)

    def fetch_po_task(self, uuId, staff=True):
        try:
            po_tasks = PoTask.query(
                filter=[["TASK.uuId", "eq", uuId]],
                links=['staff'] if staff else None
            )
            if po_tasks:
                return po_tasks[0]
            else:
                print(f"Projectal task not found for uuId {uuId}")
                return None
        except Exception as e:
            print(f"Error fetching Projectal task with uuId {uuId}: {e}")
            return None

    def sync_tasks(self, update_dates=False, update_staff=False, set_description=True, force=False):
        sequences = self.fetch_qshot_data()
        count = 0
        for sequence in sequences:
            for qs_task in sequence.get('tasks', []):
                self.sync_task(qs_task, set_description, update_dates, update_staff, force)
                count += 1

    def sync_task(
        self,
        qs_task: qshot_helpers.QsTask,
        set_description=True,
        update_dates=False,
        update_staff=False,
        force=False
    ):
        if not qs_task:
            self.WARNINGS.append('No Qshot task')
            return

        if not qs_task.get('pj'):
            self.WARNINGS.append('`pj` (projectal uuID) not set on Qshot task')
            return

        po_task = self.fetch_po_task(qs_task['pj'])
        if not po_task:
            self.ERRORS.append(f"No task found with uuId {qs_task['pj']}, for Qshot task {qs_task}")
            print(self.ERRORS[-1])
            return

        po_previous_values = {k: po_task.get(k) for k in (
            'startTime', 'closeTime', 'duration', 'fixedDuration', 'estimatedDuration',
            'actualDuration', 'totalFixedDuration', 'uuId'
        )}

        if update_staff:
            po_previous_values['staffList'] = [
                {
                    'uuId': stf['uuId'],
                    'name': stf['name'],
                    'resourceLink': {
                        'utilization': stf['resourceLink']['utilization'],
                        'duration': stf['resourceLink']['duration']
                    }
                }
                for stf in po_task.get('staffList', [])
            ]

        need_update = {}

        if update_staff and qs_task.get('users', []):
            staff_list = []
            for user in qs_task.get('users', []):
                if not user['pj']:
                    self.ERRORS.append(f"Missing pj on user {user['id']} {user['fm_nickname']}")
                    print(self.ERRORS[-1])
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
            new_uuids = sorted([st['uuId'] for st in po_previous_values.get('staffList', [])])
            if force or old_uuids != new_uuids:
                need_update['staffList'] = staff_list

        if update_dates:
            if not all([qs_task.get('start_date'), qs_task.get('bid_days')]):
                self.WARNINGS.append(f"Missing start_date or bid_days on {qs_task.get('code')}")
            else:
                start_date = qs_task['start_date'].replace(
                    hour=9, minute=0, second=0, microsecond=0
                )
                start_time = StartDate(start_date, po_task.get('startTime', 0))
                if force or (start_time.qs_timestamp != start_time.po_timestamp):
                    need_update['startTime'] = start_time.po_timestamp_new

                # Calculate end time
                endtime_args = {
                    'start_date': qs_task['start_date'],
                    'bid_days': qs_task['bid_days'],
                    'hours_per_day': Config.hours_per_day,
                    'calendar': bid_to_date.CALENDAR,
                    'print_': False
                }
                qshot_endtime = bid_to_date.get_schedule(**endtime_args)
                close_date = qshot_endtime.replace(
                    hour=9, minute=0, second=0, microsecond=0
                )
                end_time = CloseDate(close_date, po_task.get('closeTime', 0))
                if force or (end_time.qs_timestamp != end_time.po_timestamp):
                    need_update['closeTime'] = end_time.po_timestamp_new

                duration_entry = DurationEntry(qs_task['bid_days'], Config.hours_per_day)
                need_update['duration'] = duration_entry.duration_seconds
                need_update['fixedDuration'] = duration_entry.duration_seconds
                need_update['autoScheduling'] = False

                if set_description:
                    message = (
                        f"{qs_task['code']} (bid: {qs_task['bid_days']}{' + ' + str(qs_task['days_adjust']) + ' adjust' if qs_task.get('days_adjust') else ''})"
                        f" - synced {dt.datetime.now().strftime('%b %d, %Y - %H:%M:%S')}\n"
                        f"   START: qs:{start_time.format_date('qs_date', hours=False)}"
                        f" -  p old:{start_time.format_date('po_date', hours=True)}"
                        f" - p new:{start_time.format_date('po_date_new', hours=True)}\n"
                        f"       END: qs:{end_time.format_date('qs_date', hours=False)}"
                        f" -  p old:{end_time.format_date('po_date', hours=True)}"
                        f" - p new:{end_time.format_date('po_date_new', hours=True)}"
                    )
                    need_update['description'] = message
                    print(message)

        if need_update:
            for key, value in need_update.items():
                po_task[key] = value
            try:
                po_task.save()
            except Exception as e:
                self.ERRORS.append(f"Error saving Projectal task {po_task['name']} ({po_task['uuId']}): {e}")
                print(self.ERRORS[-1])
        elif self.ERRORS:
            print('\n'.join(self.ERRORS))
        else:
            print(f"No update needed for Projectal task {po_task['name']} ({po_task['uuId']}).")


def ts2dt(timestamp):
    return dt.datetime.utcfromtimestamp(timestamp / 1000).strftime("%A, %B %d %H:%M")


def sec2days(sec):
    return sec


if __name__ == '__main__':
    syncer = TaskSyncer('fullgass')
    syncer.sync_tasks(update_dates=True, update_staff=True)
"""
# //////////////////////////////////////////////////////////////
# BAckwards compatibility

def sync_task(
    qs_task: qshot_helpers.QsTask,
    po_task: PoTask = None,
    set_description = True,
    update_dates = False,
    update_staff = False,
    force = False
):
    syncer = TaskSyncer('fullgass')
    syncer.sync_tasks(update_dates=update_dates, update_staff=update_staff)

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
		for task in sequence['tasks']:
			sync_task(
				task, None, set_description, update_dates, update_staff, force
			)
			count += 1
"""
if __name__ == '__main__':
    syncer = TaskSyncer('fullgass')
    syncer.sync_tasks(update_dates=True, update_staff=True)
