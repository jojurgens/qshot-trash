import time
import random
import datetime as dt
from projectal import Task, Staff
from projectal.enums import Currency, ConstraintType, TaskType
from qshot.lib.timedate import seconds_to_string
from qshot.api import execute_query
from qshot.apps.qrectal.bootstrap import ProjectIds
from qshot.apps.qrectal.qshot_helpers import get_qshot_data
from qshot.apps.qrectal.simple_model import PoStaff, PoStage, Cache
from qshot.apps.qrectal.stages import STAGES, STATUSES


START = time.time()

if False:
    Task.query(
        #filter=[["TASK.identifier", "eq", 'bukkene2/sequences']],
        filter=[["TASK.identifier", "eq", 'tsk/319918']], # morten+christos
        links=['staff', 'stage'],#, 'predecessor_task', 'stage ']
    )

# Constants (adjust these to match your actual project IDs)
PROJECT_UID = 'f1c6b1c0-0c7d-402a-b5cb-ce2ed759ead1'
SEQTASK_ROOT = 'fae7d21e-bf37-420b-b0d3-0848aa4eb37b'

# Get the Qshot data
QSHOT_DATA = get_qshot_data()
ERRORS = []

def ding_dong_daddy():
    for i, sequence in enumerate(QSHOT_DATA):
        if not sequence['pj']:
            po_seq = seq = _create_sequence_task(sequence)
            sequence['pj'] = po_seq['uuId']

        duration = random.randint(240, 3360)  # Random duration 0.5 and 7 days
        for qstask in sequence.get('tasks', []):
            create_tasky_task(qstask, duration, sequence)
    print("Task creation completed.")

def create_tasky_task(qstask, duration, sequence):
    """
        task_data = {
        'name': qstask['step'].capitalize(),
        'parent': 'wr344ite-533-so79-me491-54fu74ck4216-ing78-do93cs',
        'fixedDuration': 7, # bid days
        'identifier': 'tsk/%i' % qstask['id'],#qstask['code'],
        'taskType': TaskType.Task,
        'constraintType': ConstraintType.ASAP,
        'shotcount': sequence['shot_count'],
        'seq_seconds':  sequence['seconds'],
        'seq': sequence['code'],
        'staffList': {
            'uuId': '8339ae6d-bd51-4631-9a1f-a363cd8edd03',
            'resourceLink': {
                'utilization': 1.0,
                'duration': random.randint(60, duration)
            }
        },
        'stage': {'uuId': '3b8cc33b-8b94-4d24-9dc8-eaff401f231e'},
        'taskTemplate': {'uuId': 'f4d4a02b-2968-481b-b3d9-50e3cb304b3a'}
    }
    """
    tm = time.time()
    if qstask['pj']:
        return
    task_data = {
        'name': qstask['step'].capitalize(),
        'fixedDuration': duration, # actual duration
        #'estimatedDuration': duration,
        'identifier': 'tsk/%i' % qstask['id'],#qstask['code'],
        'taskType': TaskType.Task,
        'parent': sequence['pj'],
        'constraintType': ConstraintType.ASAP,
        'shotcount': sequence['shot_count'],
        'seq_seconds':  sequence['seconds'],
        'seq': sequence['code'],
    }

    staff_list = []
    for user in qstask.get('users', []):
        if not user['pj']:
            ERRORS.append('Missing pj on user {id} {login}'.format(**user))
            print(ERRORS[-1])
            continue
        staff_link = {
            'uuId': user['pj'],
            'resourceLink': {
                'utilization': 1.0,
                'duration': random.randint(60, duration)
            }
        }
        staff_list.append(staff_link)

    if staff_list:
        task_data['staffList'] = staff_list

    task_pj_task = Task.create(PROJECT_UID, task_data)
    execute_query(f"UPDATE task SET pj='{task_pj_task['uuId']}' WHERE id = {qstask['id']}")

    print_timing("Created Task", qstask['code'], time.time() - tm, task_pj_task['uuId'])

def _create_sequence_task(sequence):
    # https://projectal.com/docs/v1.5.6#tag/Task/paths/~1api~1task~1add/post
    tm = time.time()
    sequence_pj_task = Task.create(
        PROJECT_UID, {
            'name':           f"{sequence['code']} - {sequence['title']}",
            'identifier':     f"seq/{sequence['id']}",
            # 'projectRef': PROJECT_UID,
            'parent':         SEQTASK_ROOT,
            "constraintType": ConstraintType.ASAP,
            'taskType':       TaskType.Project,
            'shotcount':      sequence['shot_count'],
            'seq_seconds':    sequence['seconds'],
            'seq':            sequence['code']
        }
    )

    execute_query(
        f"UPDATE sequence SET pj='{sequence_pj_task['uuId']}' WHERE id = {sequence['id']}"
    )
    print_timing("Created Sequence", sequence['code'], time.time() - tm, sequence_pj_task['uuId'])
    return sequence_pj_task

def print_timing(action, name, duration, uuId):
    total_time = seconds_to_string(time.time() - START) + ' total'
    duration_str = f"{duration:.2f} sec,"
    print(
        f"{dt.datetime.now().strftime('%H:%M:%S')}"
        f" - {duration_str:>12} {total_time:<15}"
        f" - {action} '{name}'  ({uuId})"
    )

if __name__=='__main__':
    ding_dong_daddy()

    if ERRORS:
        print('\n'.join(ERRORS))