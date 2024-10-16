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
from projectal import Task
from qshot.api import execute_query
import qshot.apps.qrectal.bootstrap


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

PO_TASK = {
    'uuId': '3e1442d4-357a-4b11-b639-71dd6644ee13',
    'name': 'Comp',
    'startTime': 1730332800000, # 'Thursday, October 31 00:00'
    'closeTime': 1730678400000, # 'Monday, November 04 00:00'
    'duration': 960,
    'progress': 0.0,
    'priority': 'High',
    'taskType': 'Task',
    'description': 'Bid Days: 2.0',
    'actualCost': 0.0,
    'actualCostNet': 0.0,
    'estimatedCost': 0.0,
    'estimatedCostNet': 0.0,
    'estimatedTimeToComplete': 960,
    'plannedCost': 0.0,
    'plannedCostNet': 0.0,
    'fixedDuration': 960,
    'estimatedDuration': 960,
    'actualDuration': 0,
    'plannedProgress': 0.0,
    'fullPath': 'Flaklypa - Full Gass\n Sequences\n Act 1\n q002.0 - Solans ambisjoner 1/2\n Comp',
    'autoScheduling': True,
    'lockDuration': False,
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


# Note that while 'bid' is 2 days, start/end is thursday til monday cause of weekend
PO_START = dt.datetime.utcfromtimestamp(
    int(PO_TASK['startTime']) / 1000
).strftime('%A, %B %d %H:%M') # 'Thursday, October 31 00:00'
PO_END = dt.datetime.utcfromtimestamp(
    int(PO_TASK['closeTime']) / 1000
).strftime('%A, %B %d %H:%M') # 'Monday, November 04 00:00'


HOURS_PER_DAY = 8 # base calculations off this, fokkin importnat


from qshot.apps.qrectal.qshot_helpers import get_qshot_data
ERRORS = []
def sync_qshot_dates_to_projectal(
        projectcode,
        UPDATE_NAME = False,
        UPDATE_START = False,
        UPDATE_END = False,
        UPDATE_STAFF = True
    ):
    sequences = get_qshot_data(projectcode)

    for sequence in sequences:
        """
        sequence may look like this:

        {'id': 5217, 'code': 'q001.0', 'title': 'One man show 1/3', 'status': 'rev',
        'shot_count': 13, 'cut_duration': 1370, 'seconds': '57.08', 'sequence_type': 'Act 1',
        'pj': 'ea6e78da-40f9-4a68-ae1f-7806aa6a382b',
        'tasks': [<QsTask 'q001.0_anim'>, <QsTask 'q001.0_cfx'>, etc]}
                  """
        for task in sequence['tasks']:
            """task may look like this:
            {'id': 357413, 'code': 'q001.0_anim', 'step': 'anim', 'status': 'rev',
            'bid_days': 22.0,
            'days_adjust': None,
            'pj': '793ef1d4-83a1-410a-8a82-5097e18fc2ea',
            'start_date': datetime.datetime(2024, 9, 30, 0, 0),
            'due_date': datetime.datetime(2024, 11, 18, 0, 0),
            'users': [<QsUser 'chris.lampropoulos'>]}
            """
            print('{code}\nbid: {bid_days}, adjust: {days_adjust}\nstart-end: {start} -  {end}'
                  .format(start=task['start_date'].strftime('%A, %B %d') if task['start_date'] else 'x',
                          end=task['due_date'].strftime('%A, %B %d') if task['start_date'] else 'x', **task.__dict__))
            if not task['pj']:
                continue

            # Get the Projectal task
            try:
                po_task = Task.query(
                    filter=[["TASK.uuId", "eq", task['pj']]],
                    links = ['staff']
                )
            except Exception as e:
                print(f"Error fetching Projectal task with uuId {task['pj']}: {e}")
                continue
            if po_task is None:
                print(f"Projectal task not found for uuId {task['pj']}")
                continue
            po_task = po_task[0]
            need_update = False

            if UPDATE_START:
                task['start_date'].strftime('%Y-%m-%d %H:%M:%S')
                qshot_start_utc = task['start_date'].replace(tzinfo=timezone.utc)
                qshot_start_tstamp = int(qshot_start_utc.timestamp() * 1000)

                if qshot_start_tstamp != po_task.get('startTime'):
                    po_task['startTime'] = qshot_start_tstamp
                    print(task['code'], ' start: ', task['start_date'].strftime('%A, %B %d') )
                    need_update = True

            if UPDATE_END:
                task['due_date'].strftime('%Y-%m-%d %H:%M:%S')
                qshot_end_utc = task['due_date'].replace(tzinfo=timezone.utc)
                qshot_end_tstamp = int(qshot_end_utc.timestamp() * 1000)

                if qshot_end_tstamp != po_task.get('closeTime'):
                    po_task['closeTime'] = qshot_end_tstamp
                    print(task['code'], ' end: ', task['due_date'].strftime('%A, %B %d') )
                    need_update = True

            if UPDATE_STAFF:
                staff_list = []
                for user in task.get('users', []):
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

                if staff_list:# and po_task.get('staffList') != staff_list:
                    po_task['staffList'] = staff_list
                    need_update = True


            #if UPDATE_NAME:
            #    if po_task['name'].startswith('q'):
            #        name = po_task['name'].split(' - ')[-1].capitalize().replace('Shottd', 'ShotTD')
            #        print(po_task['name'], '>>', name)
            #        po_task['name'] = name
            #        po_task.save()

            if need_update:
                # WARNING:root:Entity links were modified but entity not fetched with links.
                # For better performance, include the links when getting the entity.
                try:
                    po_task.save()
                    print(f"Updated Projectal task {po_task['name']} ({po_task['uuId']}) with new dates.")
                except Exception as e:
                    print(f"Error saving Projectal task {po_task['name']} ({po_task['uuId']}): {e}")
            else:
                print(f"No update needed for Projectal task {po_task['name']} ({po_task['uuId']}).")

# Example usage:
if __name__ == '__main__':
    sync_qshot_dates_to_projectal('fullgass')
