import time
import random
import datetime as dt
from projectal import Task, Staff, TaskTemplate
from projectal.enums import Currency, ConstraintType, TaskType
import qshot.apps.qrectal.bootstrap

##if False:
##filters = [["TASK.identifier", "eq", 'sabeltann2/sequense']]
filters = [["TASK.identifier", "eq", 'seq/5217']]
FUNKYTASK = Task.query(
    filter=filters,
    #links=['task_template']
    )[0]
print(FUNKYTASK['uuId'], FUNKYTASK['identifier'])
# 'templateRef': '5816ee32-f40f-488a-a459-5dc4be2107d6'

ACTS = {
    'act1': '5a6f8dc4-a00f-43e6-a7ca-9a7642ad2c7c',
    'act2': '9407b228-81d1-4893-88c4-a5eb63109bdd',
    'act3': '1a2db00e-b4e9-4b4e-a032-2081a6e21478'
} # 5a6f8dc4-a00f-43e6-a7ca-9a7642ad2c7c
Task.query([["TASK.uuId", "eq", '86e55927-0cee-4c1c-a054-f4c8952fc37e']])
##tpl = task_templates = TaskTemplate.list(expand=True)
from qshot.lib.timedate import seconds_to_string
from qshot.api import execute_query
from qshot.apps.qrectal.bootstrap import ProjectIds
from qshot.apps.qrectal.qshot_helpers import get_qshot_data
from qshot.apps.qrectal.simple_model import PoStaff, PoStage, Cache
from qshot.apps.qrectal.cache.stages import STAGES, STATUSES


START = time.time()
import qshot.sql.model as m
qstask = m.Task.find_one(m.Task.id==319369)

##    task['duration'] / 60 / 8
##    #links=['staff', 'stage'],#, 'predecessor_task', 'stage ']
####     'estimatedTimeToComplete': 4800,
#### 'fixedDuration': 960,
#### 'estimatedDuration': 5280,
#### 'actualDuration': 480,
##
##    print('fix: {fixedDuration}, est: {estimatedDuration}, cmpl: {estimatedTimeToComplete}'.format(**task))
##    task['duration'] = 123
##    task['fixedDuration'] = 456
##    task.save()
##    task = Task.query(filter=filters)[0]
##    print('fix: {fixedDuration}, est: {estimatedDuration}, cmpl: {estimatedTimeToComplete}'.format(**task))
##
##    task.save()
##    # estimatedTimeToComplete
### Constants (adjust these to match your actual project IDs)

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
            po_seq = seq = _create_sequence_task(sequence)
            sequence['pj'] = po_seq['uuId']

        #duration = random.randint(240, 3360)  # Random duration 0.5 and 7 days
        for qstask in sequence.get('tasks', []):
            create_tasky_task(qstask, sequence)
    print("Task creation completed.")

def create_tasky_task(qstask, sequence):
    """task_data = {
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
##        'fixedDuration': duration, # actual duration
        #'estimatedDuration': duration,
        'identifier': 'tsk/%i' % qstask['id'],#qstask['code'],
        'taskType': TaskType.Task,
        'parent': sequence['pj'],
        'constraintType': ConstraintType.ASAP,
        'shotcount': sequence['shot_count'],
        'seq_seconds':  sequence['seconds'],
        'seq': sequence['code'],
        'fixedDuration': qstask['bid_days']
    }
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
                'duration': random.randint(60, duration)
            }
        }
        staff_list.append(staff_link)

    if staff_list:
        task_data['staffList'] = staff_list

    task_pj_task = Task.create(PROJECT_UID[PROJECTCODE], task_data)
    execute_query(f"UPDATE task SET pj='{task_pj_task['uuId']}' WHERE id = {qstask['id']}")


    task_pj_task['fixedDuration'] = task_pj_task['duration'] = (qstask['bid_days'] * 60) * 8
    task_pj_task.save()

    print_timing("Created Task", qstask['code'], time.time() - tm, task_pj_task['uuId'])

def _create_sequence_task(sequence):
    # https://projectal.com/docs/v1.5.6#tag/Task/paths/~1api~1task~1add/post
    # [t for t in sequence['tasks'] if t['bid_days']]
    tm = time.time()

    """
{'name': 'q001.0 - One man show 1/3',
 'identifier': 'seq/5217',
 'parent': '5a6f8dc4-a00f-43e6-a7ca-9a7642ad2c7c',
 'constraintType': 'As_soon_as_possible',
 'taskType': 'Project',
 'shotcount': 13,
 'seq_seconds': 57.08,
 'seq': 'q001.0'}
 """
    seqdata = {
        'name':           f"{sequence['code']} - {sequence['title']}",
        'identifier':     f"seq/{sequence['id']}",
        #'projectRef': PROJECT_UID[PROJECTCODE],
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

##    act = ACTS.get(sequence['type'].replace(' ', '')).lower()
##    if act:
##        seqdata['parent'] = act
##    else:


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