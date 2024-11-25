from __future__ import annotations

import sys, time
import random
from six import reraise
import datetime as dt

from projectal import api
from projectal import Task, Staff, TaskTemplate
from projectal.enums import Currency, ConstraintType, TaskType
import qshot.programs.projectal.bootstrap
import qshot.programs.projectal.cache as cache

####from projectal import Staff
####Staff.query(
####    [["STAFF.identifier", "eq", '974']],
####)
####Staff.get(Staff.list())
##from qshot.sql.model import User
##usr = User.find(User.shortname.like('sondre%'))
##usr = usr[0]
##usr.pj = 'cf1590a5-c7c9-4b79-9a9c-64186458bb36'
##usr.commit()

def link_tasks(daddy, child):
    # Example (abbreviated):
    """
    {'name': 'anim',
    'seq': 'q666.0',
    'uuId': 'b0a1ae3e-d543-4613-9bc9-3012151d920b',
    'projectRef': 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93'}

    """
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
        # result example: [{'clue': 'OK', 'uuId': '94411b71-e239-4310-88a4-2feccb70ba30'}]
        result = api.post('/api/task/plan/task/add', payload=payload)
    except Exception as err:
        msg = str(err)
        if f'(Relationship "{daddy["uuId"]}" to "{child["uuId"]}" already exists.)' in msg:
            print(msg)
        else:
            reraise(*sys.exc_info())
        result = {}
    return result

from qshot.lib.timedate import seconds_to_string
from qshot.config.tasks.status import Status
from qshot.api import execute_query
from qshot.programs.projectal.bootstrap import ProjectIds
from qshot.programs.projectal.qshot_helpers import get_qshot_data
##from qshot.programs.projectal.simple_model import PoStaff, PoStage, Cache
from qshot.programs.projectal.cache import STAGES, STATUSES, PROJECT_UID, SEQTASK_ROOT


START = time.time()
import qshot.sql.model as m
qstask = m.Task.find_one(m.Task.id==319369)


PROJECTCODE = 'fullgass'
##PROJECT_UID = {
##    'bukkene2': 'f1c6b1c0-0c7d-402a-b5cb-ce2ed759ead1',
##    'sabeltann2': '47dc5c51-83cc-4aae-b5f2-df1e703b13a9',
##    'fullgass': 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93',
##}
##SEQTASK_ROOT = {
##    'bukkene2': 'fae7d21e-bf37-420b-b0d3-0848aa4eb37b',
##    'sabeltann2': '3b4f8d4c-de75-400a-a4a0-e24ec9cc27fe',
##    'fullgass': 'b2c17451-30c4-43cf-a0af-21427c5d25b8'
##}

# Get the Qshot data
ERRORS = []


class PissPusher:
    def __init__(self, projectcode:str):
        self.projectcode = projectcode
        self.qshot_data = []

    def fetch_qshot_data(self):
        """
        Qshot Data is list of dicts representing Qshot sequences like this: ::

          {'id': 5217,
          'code': 'q001.0',
          'title': 'One man show 1/3',
          'status': 'ip',
          'shot_count': 13,
          'cut_duration': 1370,
          'seconds': '57.08',
          'sequence_type': 'Act 1',
          'pj': 'ea6e78da-40f9-4a68-ae1f-7806aa6a382b',
          'tasks': [<QsTask 'q001.0_anim', 'ip', bid: 23.0 - chris.lampropoulos>,
                    <QsTask 'q001.0_cfx', 'wtg', bid: None>,
                    <QsTask 'q001.0_vfx', 'omt', bid: None>,
                    <QsTask 'q001.0_shottd', 'wtg', bid: 0.52>,
                    <QsTask 'q001.0_light', 'wtg', bid: 3.25>,
                    <QsTask 'q001.0_comp', 'wtg', bid: 3.25>]}

        Each sequence maps to a Summary Task in Projectal.

        Then the task objects in the Qshot data look like this: ::

          {'id': 357413,
          'code': 'q001.0_anim',
          'step': 'anim',
          'status': 'ip',
          'bid_days': 23.0,
          'days_adjust': None,
          'start_date': datetime.datetime(2024, 9, 30, 0, 0),
          'due_date': datetime.datetime(2024, 11, 18, 0, 0),
          'pj': '793ef1d4-83a1-410a-8a82-5097e18fc2ea',
          'users': [{'id': 1019,
                     'pj': '0cf44310-9532-4372-9974-0c4a761efcc4',
                     'login': 'chris.lampropoulos'}]}

        """
        self.qshot_data = get_qshot_data(self.projectcode)
        return self.qshot_data


class SequenceTask:
    """Represents a sequence task in Projectal."""
    """

    seqdata = {
        'name':           f"{sequence['code']} - {sequence['title']}",
        'identifier':     f"seq/{sequence['id']}",
        'parent':         (
            cache.ACTS.get(sequence['sequence_type'].replace(' ', '').lower())
            or cache.ACTS['other']
        ),
        "constraintType": ConstraintType.ASAP,
        'taskType':       TaskType.Project,
        'shotcount':      sequence['shot_count'],
        'seq_seconds':    sequence['seconds'],
        'seq':            sequence['code']
    }
    """

    def __init__(
            self,
            name: str,
            identifier: str,
            parent: str,
            shotcount: int,
            seq_seconds: int,
            seq: str,
            constraintType: str = ConstraintType.ASAP,
            taskType: str = TaskType.Project,
        ) -> None:
        self.name = name
        self.identifier = identifier
        self.parent = parent
        self.constraint_type = constraintType
        self.task_type = taskType
        self.shotcount = shotcount
        self.seq_seconds = seq_seconds
        self.seq = seq


REFACTOR_MEGA_BOO = True
def ding_dong_daddy(QSHOT_DATA:list[dict]=None):
    self = PissPusher(PROJECTCODE)
    QSHOT_DATA = self.fetch_qshot_data()
    #if not QSHOT_DATA:
    #    QSHOT_DATA = get_qshot_data(PROJECTCODE)
    def create_missing_seqs():
        new_sequences = []
        for i, sequence in enumerate(QSHOT_DATA):
            # Loop through all Qshot sequences and look for any seqs that need to be created in Projectal
##            seqtype = sequence['sequence_type']

            # Only include production sequences (redundant debug)
            if sequence['sequence_type']=='Qshot Test':
                continue

            if REFACTOR_MEGA_BOO:
                seq_object = SequenceTask(
                    name=sequence['title'],
                    identifier=sequence['code'],
                    parent=SEQTASK_ROOT[PROJECTCODE],
                    constraintType=ConstraintType.ASAP,
                    taskType=TaskType.Project,
                    shotcount=sequence['shot_count'],
                    seq_seconds=sequence['seconds'],
                    seq=sequence['code']
                )
                new_sequences.append(seq_object)

            if not sequence['pj']:
                # Create a sequence task if one doesnt exist
                if not sequence['pj']:
                    sequence = po_seq = seq = create_sequence(sequence)
                    sequence['pj'] = po_seq['uuId']
    new_sequences = create_missing_seqs()
    if new_sequences:
        # commit any new sequences to projectal. Or can that wait?
        new_sequences

    for i, sequence in enumerate(QSHOT_DATA):
        # Loop through sequences again, but this time, deal wioth the individual tasks on each sequence

        # Only include production sequences (redundant debug)
        if sequence['sequence_type']=='Qshot Test':
            continue

        seq_tasks = {}

        if all([t['pj'] for t in sequence.get('tasks', [])]):
            continue

        for i, qstask in enumerate(sequence.get('tasks', [])):
            if qstask['step'] == 'vfx':
                raise ValueError('vfx should be fx')#['step'] = 'fx'  # pragma: no cover

            # Create individual step tasks under the sequence task
            seq_tasks[qstask['step']] = create_task(qstask, sequence)

        # Once we have all the tasks for a sequence, we will link them together according
        # to a couple of task dependecy rules (currently hard coded)

        # Example of seq tasks (anbbreviated)
        """
        {'anim': {'name': 'anim',
                  'identifier': 'tsk/356862',
                  'stage': {'uuId': '7365087d-adae-4535-974f-239f63af9c7d'},
                  'staffList': [{'uuId': 'e3d92c13-6198-4270-aa76-51ce5115caa3'}],
                  'uuId': '70488018-0cf8-45ec-aa00-c5fc6b9d64ef',
                  'projectRef': 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93'},
          'cfx': {'name': 'cfx',
                  'identifier': 'tsk/376173',
                  'uuId': '12aa5015-97d4-4efe-bc1e-089401346998'},
          'shottd': {'name': 'shottd',
                     'identifier': 'tsk/380778',
                     'uuId': '818ced96-ce0f-4dbc-9461-053b4fa9b1cc'}}
        """
        if 'anim' in seq_tasks:
            if 'cfx' in seq_tasks:
                link_tasks(seq_tasks['anim'], seq_tasks['cfx'])
            if 'fx' in seq_tasks:
                link_tasks(seq_tasks['anim'], seq_tasks['fx'])
            #if 'vfx' in seq_tasks:
            #    link_tasks(seq_tasks['anim'], seq_tasks['vfx'])

        if 'cfx' in seq_tasks:
            if 'shottd' in seq_tasks:
                link_tasks(seq_tasks['cfx'], seq_tasks['shottd'])

        if 'light' in seq_tasks:
            for light_predecessor in ('fx', 'shottd'):
                if light_predecessor in seq_tasks:
                    link_tasks(seq_tasks[light_predecessor], seq_tasks['light'])

        if 'comp' in seq_tasks and 'light' in seq_tasks:
            link_tasks(seq_tasks['light'], seq_tasks['comp'])

    print("Task creation completed.")

def create_sequence(sequence):
    """
    example:
       sequence = {
          'id': 5200, 'code': 'q666.0', 'title': 'Car footage',
          'status': 'omt',  'pj': '', 'shot_count': 143, 'cut_duration': 13293, 'seconds': '553',
          'tasks': [<QsTask 'q666.0_anim', 'wtg', bid: 123.083>,
                    <QsTask 'q666.0_cfx', 'wtg', bid: None>,
                    <QsTask 'q666.0_shottd', '', bid: None>]
       }
    """
    tm = time.time()
    seqdata = {
        'name':           f"{sequence['code']} - {sequence['title']}",
        'identifier':     f"seq/{sequence['id']}",
        'parent':         (
            cache.ACTS.get(sequence['sequence_type'].replace(' ', '').lower())
            or cache.ACTS['other']
        ),
        "constraintType": ConstraintType.ASAP,
        'taskType':       TaskType.Project,
        'shotcount':      sequence['shot_count'],
        'seq_seconds':    sequence['seconds'],
        'seq':            sequence['code']
    }
    """
    For example:
     seqdata = {
         'name': 'q666.0 - Car footage',
         'identifier': 'seq/5200',
         'parent': 'c2dde1c7-1734-4284-a044-b72da1def4b2',
         'constraintType': 'As_soon_as_possible',
         'taskType': 'Project',
         'shotcount': 143, 'seq_seconds': '553', 'seq': 'q666.0'
    }
    """
    try:
        # projectal.errors.ProjectalException: BAD_REQUEST - Clue: Bad_request (Cannot deserialize JSON to model.)
        seqdata['seq_seconds'] = int(float(sequence['seconds']))
    except:
        print('Failed to convert seconds to float: %s' % sequence['seconds'])
    sequence_pj_task = Task.create(
        cache.PROJECT_UID[PROJECTCODE], seqdata
    )
    """
    Result example:
       {'name': 'q666.0 - Car footage',
        'identifier': 'seq/5200',
        'parent': 'c2dde1c7-1734-4284-a044-b72da1def4b2',
        'constraintType': 'As_soon_as_possible',
        'taskType': 'Project',
        'shotcount': 143,
        'seq_seconds': 553,
        'seq': 'q666.0',
        'uuId': '870b7f17-fbf2-42ca-a371-e416532c562b',
        'projectRef': 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93'
    }
    """
    # Save id of Projectal entry to local database, to avoid getting duplicates in the future
    execute_query(
        f"UPDATE sequence SET pj='{sequence_pj_task['uuId']}' WHERE id = {sequence['id']}"
    )
    print_timing("Created Sequence", sequence['code'], time.time() - tm, sequence_pj_task['uuId'])
    return sequence_pj_task

def create_task(qstask, sequence, force=False):
    """
    Input example:

    qstask = {
       'id': 356862,
       'code': 'q666.0_anim',
       'step': 'anim',
       'status': 'wtg',
       'bid_days': 123.083,
       'days_adjust': None,
       'start_date': None,
       'due_date': None,
       'pj': None,
       'users': [{
          'id': 967, 'pj': 'e3d92c13-6198-4270-aa76-51ce5115caa3', 'login': 'karl.erlandsen'
          }]
    }

    sequence = {
        'id': 5200,
        'code': 'q666.0',
        'title': 'Car footage',
        'status': 'omt',
        'shot_count': 143,
        'cut_duration': 13293,
        'seconds': '553',
        'sequence_type': 'Qshot Test',
        'pj': '870b7f17-fbf2-42ca-a371-e416532c562b',
        'tasks': [
           <QsTask 'q666.0_anim', 'wtg', bid: 123.083 - karl.erlandsen>,
            <QsTask 'q666.0_cfx', 'wtg', bid: None>,
            <QsTask 'q666.0_shottd', '', bid: None>]}
    """
    tm = time.time()
    if qstask['pj'] and not force:
        return
    task_data = {
        'name': qstask['step'],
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

    """
    # When saving a task, data set to server might look like this:
    {'name': 'anim',
     'identifier': 'tsk/356862',
     'taskType': 'Task',
     'parent': '870b7f17-fbf2-42ca-a371-e416532c562b',
     'constraintType': 'As_soon_as_possible',
     'shotcount': 143,
     'seq': 'q666.0',
     'fixedDuration': 59079.84,
     'seq_seconds': 553,
     'stage': {'uuId': '7365087d-adae-4535-974f-239f63af9c7d'},
     'duration': 59079.84,
     'description': 'Bid Days: 123.083',
     'staffList': [
         {'uuId': 'e3d92c13-6198-4270-aa76-51ce5115caa3',
          'resourceLink': {'utilization': 1.0, 'duration': 1.0}}
     ]}
    """

    # When creating task, first arg is 'holder' - which can be a summary task or the project itself
    task_pj_task = Task.create(
        cache.PROJECT_UID[PROJECTCODE], task_data
    )
    """
    # Returned result is same, but with uuId and projectRef added
    {  'name': 'anim',
       'identifier': 'tsk/356862',
       ...
       'uuId': 'a7ccee5c-d0ac-4590-88f5-46948d0680b6',
       'projectRef': 'cb3856ce-b7ce-4ba8-a0b5-36c268f63c93'
    }
    """
    execute_query(f"UPDATE task SET pj='{task_pj_task['uuId']}' WHERE id = {qstask['id']}")
    #for k, v in task_pj_task.items():
    #if k not in task_data:
    #    print(k)
    #elif v != task_data[k]:
    #    print(k, v)

##    task_pj_task.save()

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
