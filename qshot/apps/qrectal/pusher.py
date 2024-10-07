import time
import random
import datetime as dt
from projectal import Task, Staff, TaskTemplate
from projectal.enums import Currency, ConstraintType, TaskType
import qshot.apps.qrectal.bootstrap

from projectal import api
"""

class PredecessorTaskLinker(BaseLinker):
    _link_name = "predecessor_task"
    _link_key = "taskList"
    _link_data_name = "planLink"
    _link_entity = "Task"
"""
"""
a = Task.query(
    filter=[["TASK.identifier", "eq", 'task1']],
    links = ['predecessor_task']
)[0]
b = Task.query(
    filter=[["TASK.identifier", "eq", 'task2']],
    links = ['predecessor_task']
)[0]

a.link_predecessor_task(b)

Task.query(
    filter=[["TASK.identifier", "eq", 'TISSENISSE']],
    links = ['predecessor_task']
    )[0]
print(FUNKYTASK['uuId'], FUNKYTASK['identifier'])
# 'templateRef': '5816ee32-f40f-488a-a459-5dc4be2107d6'

payload = {
    'uuId': a['uuId'],
    'taskList': [{
            'uuId': b['uuId'],
            'planLink': {
                'type': 'Finish_to_start',
                'lag': 0
            }
        }
    ]
}
api.post('/api/task/plan/task/add', payload=payload)
"""
def link_tasks(daddy, child):
    payload = {
        'uuId': daddy['uuId'],
        'taskList': [{
                'uuId': child['uuId'],
                'planLink': {
                    'type': 'Finish_to_start',
                    'lag': 0
                }
            }
        ]
    }
    try:
        result = api.post('/api/task/plan/task/add', payload=payload)
    except Exception as err:
        msg = str(err)
        if f'(Relationship "{daddy["uuId"]}" to "{child["uuId"]}" already exists.)' in msg:
            print(msg)
        else:
            from six import reraise
            reraise(*sys.exc_info())
    return  result

ACTS = {
    'act1': '5a6f8dc4-a00f-43e6-a7ca-9a7642ad2c7c',
    'act2': '9407b228-81d1-4893-88c4-a5eb63109bdd',
    'act3': '1a2db00e-b4e9-4b4e-a032-2081a6e21478'
}
from qshot.lib.timedate import seconds_to_string
from qshot.config.tasks.status import Status
from qshot.api import execute_query
from qshot.apps.qrectal.bootstrap import ProjectIds
from qshot.apps.qrectal.qshot_helpers import get_qshot_data
from qshot.apps.qrectal.simple_model import PoStaff, PoStage, Cache
from qshot.apps.qrectal.cache.stages import STAGES, STATUSES


START = time.time()
import qshot.sql.model as m
qstask = m.Task.find_one(m.Task.id==319369)


PROJECTCODE = 'fullgass'
PROJECT_UID = {
    'bukkene2': 'f1c6b1c0-0c7d-402a-b5cb-ce2ed759ead1',
    'sabeltann2': '47dc5c51-83cc-4aae-b5f2-df1e703b13a9',
    'fullgass': 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93',
}
SEQTASK_ROOT = {
    'bukkene2': 'fae7d21e-bf37-420b-b0d3-0848aa4eb37b',
    'sabeltann2': '3b4f8d4c-de75-400a-a4a0-e24ec9cc27fe',
    'fullgass': 'b2c17451-30c4-43cf-a0af-21427c5d25b8'
}

# Get the Qshot data
QSHOT_DATA = get_qshot_data(PROJECTCODE)
ERRORS = []

def ding_dong_daddy():
    for i, sequence in enumerate(QSHOT_DATA):
        if not sequence['pj']:
            # Create a sequence task if one doesnt exist
            po_seq = seq = create_sequence(sequence)
            sequence['pj'] = po_seq['uuId']

        seq_tasks = {}

        if all([['pj'] for t in sequence.get('tasks', [])]):
            continue

        for i, qstask in enumerate(sequence.get('tasks', [])):
            # Create individual step tasks uncer the sequence task
            seq_tasks[qstask['step']] = create_task(qstask, sequence)
        #seq_tasks_by_step = {ts['name']: ts for ts in seq_tasks}
        #if seq_tasks['anim'] and seq_tasks['cfx']:

        if 'anim' in seq_tasks:
            if 'cfx' in seq_tasks:
                link_tasks(seq_tasks['anim'], seq_tasks['cfx'])
            if 'fx' in seq_tasks:
                link_tasks(seq_tasks['anim'], seq_tasks['fx'])
            if 'vfx' in seq_tasks:
                link_tasks(seq_tasks['anim'], seq_tasks['vfx'])

        if 'cfx' in seq_tasks:
            if 'shottd' in seq_tasks:
                link_tasks(seq_tasks['cfx'], seq_tasks['shottd'])

        if 'light' in seq_tasks:
            for light_predecessor in ('fx', 'vfx', 'shottd'):
                if light_predecessor in seq_tasks:
                    link_tasks(seq_tasks[light_predecessor], seq_tasks['light'])

        if 'comp' in seq_tasks and 'light' in seq_tasks:
            link_tasks(seq_tasks['light'], seq_tasks['comp'])

    print("Task creation completed.")

def create_sequence(sequence):
    tm = time.time()
    seqdata = {
        'name':           f"{sequence['code']} - {sequence['title']}",
        'identifier':     f"seq/{sequence['id']}",
        'parent':         (
            ACTS.get(sequence['sequence_type'].replace(' ', '').lower())
            or SEQTASK_ROOT[PROJECTCODE]
        ),
        "constraintType": ConstraintType.ASAP,
        'taskType':       TaskType.Project,
        'shotcount':      sequence['shot_count'],
        'seq_seconds':    sequence['seconds'],
        'seq':            sequence['code']
    }
    try:
        # projectal.errors.ProjectalException: BAD_REQUEST - Clue: Bad_request (Cannot deserialize JSON to model.)
        seqdata['seq_seconds'] = int(float(sequence['seconds']))
    except:
        print('Failed to convert seconds to float: %s' % sequence['seconds'])
    sequence_pj_task = Task.create(PROJECT_UID[PROJECTCODE], seqdata)

    execute_query(
        f"UPDATE sequence SET pj='{sequence_pj_task['uuId']}' WHERE id = {sequence['id']}"
    )
    print_timing("Created Sequence", sequence['code'], time.time() - tm, sequence_pj_task['uuId'])
    return sequence_pj_task

def create_task(qstask, sequence):
    tm = time.time()
##    if qstask['pj']:
##        return
    task_data = {
        'name': qstask['step'].capitalize(),
        'identifier': 'tsk/%i' % qstask['id'],#qstask['code'],
        'taskType': TaskType.Task,
        'parent': sequence['pj'],
        'constraintType': ConstraintType.ASAP,
        'shotcount': sequence['shot_count'],
        'seq': sequence['code'],
        'fixedDuration': qstask['bid_days']
    }
    if sequence['seconds']:
        # Kept getting `BAD_REQUEST - Clue: Bad_request (Cannot deserialize JSON to model.)`
        # beacause THAT is the most sensible error to have for a type error (was passing str, not int)
        task_data['seq_seconds'] = int(float(sequence['seconds']))

    if qstask['status']:
        task_data['stage'] = {'uuId': STATUSES[qstask['status']].uuId}

    if qstask['bid_days']:
        task_data['fixedDuration'] = task_data['duration'] = (qstask['bid_days'] * 60) * 8
        task_data['description'] = 'Bid Days: %s' % qstask['bid_days']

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
                'duration': 1.0
            }
        }
        staff_list.append(staff_link)

    if staff_list:
        task_data['staffList'] = staff_list

    task_pj_task = Task.create(PROJECT_UID[PROJECTCODE], task_data)
    execute_query(f"UPDATE task SET pj='{task_pj_task['uuId']}' WHERE id = {qstask['id']}")

    task_pj_task.save()

    print_timing("Created Task", qstask['code'], time.time() - tm, task_pj_task['uuId'])
    return task_pj_task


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
