import time
import qshot
from qshot.sql.model import Sequence, Task, User, Project, x_Task_User
from  qshot.config.tasks.step import sort_tasks_by_step

import sqlalchemy as sqa
from qshot.sql.helpers import execute_query
from collections import OrderedDict


USE_FUNKY_CLASSES = True
class QsTask(qshot.sdict):
    def __init__(self, data):
        self.id = data['id']
        self.code = data['code']
        self.step = data['step']
        self.status = data['status']
        self.bid_days = data['bid_days']
        self.days_adjust = data['days_adjust']
        self.pj = data['pj']

        if USE_FUNKY_CLASSES:
            self.users = list(map(QsUser, data['users']))
        else:
            self.users = data['users']

    def __repr__(self):
        text = f"<QsTask '{self.code}', '{self.status}', bid: {self.bid_days}"
        if self.users:
            text += ' - ' + ', '.join([u['login'] for u in self.users])
        text += ">"
        return text

class QsUser(qshot.sdict):
    __state__ = {}
    def __new__(cls, data):
        if data['id'] in cls.__state__:
            return cls.__state__[data['id']]
        return super(QsUser, cls).__new__(cls)

    def __init__(self, data):
        self.id = data['id']
        self.pj = data['pj']
        self.login = data['login']
        self.__state__[self.id] = self

    def __repr__(self):
        return f"<QsUser '{self.login}', {self.id}, {self.pj}>"


def get_qshot_data(projectcode):

    def dodingo():
        tm = time.time()
        seqs = Sequence.find(Sequence.projectname=='bukkene', joinedload=['tasks'])
        task_ids = []
        for seq in seqs:
            task_ids.extend([t.id for t in seq.tasks])
        # fetch tasks with users
        Task.find(Task.id.in_(task_ids), joinedload=['users'])
        print('Sqa Query:', time.time()-tm)
        return seqs




    # Execute the SQL query
    def do_raw():
        """Result looks like this:

        [PISS
        """
        tm = time.time()
        sqlquery = """SELECT
            seq.id            AS 'sequence.id',
            seq.code          AS 'sequence.code',
            seq.title         AS 'sequence.title',
            seq.status        AS 'sequence.status',
            seq.shot_count    AS 'sequence.shot_count',
            seq.cut_duration  AS 'sequence.cut_duration',
            seq.seconds       AS 'sequence.seconds',
            seq.sequence_type AS 'sequence.sequence_type',
            seq.pj        AS 'sequence.pj',
            t.id          AS 'task.id',
            t.code        AS 'task.code',
            t.step        AS 'task.step',
            t.status      AS 'task.status',
            t.bid_days    AS 'task.bid_days',
            t.days_adjust AS 'task.days_adjust',
            t.pj    AS 'task.pj',
            u.id    AS 'user.id',
            u.pj    AS 'user.pj',
            u.login AS 'user.login'
        FROM
            Sequence seq
        LEFT JOIN
            Task t ON t.sequence_id = seq.id
        LEFT JOIN
            x_Task_User linktable ON linktable.task_id = t.id
        LEFT JOIN
            User u ON u.id = linktable.user_id
        WHERE
            seq.projectname = '%s'
            AND Task.step in ('anim', 'cfx', 'fx', 'shottd', 'light', 'comp')
        ORDER BY
            seq.code, t.id;
        """ % projectcode

        rows = execute_query(sqlquery)
        print('Raw Query:', time.time()-tm)
        return rows

    def transform(rows):
        """
        Result looks like this: ::

            {'code': 'q001.5',
             'frames': 1258,
             'id': 4727,
             'seconds': '52',
             'shot_count': 6,
             'tasks': [{
                 'bid_days': 1.31042,
                 'code': 'q001.5_layout',
                 'days_adjust': None,
                 'id': 297871,
                 'link_type': 'Sequence',
                 'status': 'fin',
                 'step': 'layout',
                 'users': [{
                     'id': 35,
                     'login': 'morten.overlie',
                     'pj': 'd3687e3a-bf57-4b91-935b-3d72e9a9993d',
            }]}]}
        """
        tm = time.time()
        seq_dict = {}
        for row in rows:
            sequence_id = row['sequence.id']
            task_id = row['task.id']
            user_id = row['user.id']

            if sequence_id not in seq_dict:
                seq_entry = {
                    k.split('.')[-1]: v for k, v in row.items()
                    if k.startswith('sequence')
                }
                seq_entry['tasks'] = {}
                seq_dict[sequence_id] = seq_entry
            seq_entry = seq_dict[sequence_id]

            if task_id:
                if task_id and task_id not in seq_entry['tasks']:
                    seq_entry['tasks'][task_id] = {
                        k.split('.')[-1]: v for k, v in row.items()
                        if k.startswith('task')
                    }
                    seq_entry['tasks'][task_id].update({
                        'link_type': 'Sequence',
                        'users':  {}
                    })
                task_entry = seq_entry['tasks'][task_id]
                if user_id and user_id not in task_entry['users']:
                    task_entry['users'][user_id] = {
                        k.split('.')[-1]: v for k, v in row.items()
                        if k.startswith('user')
                    }

        seqlist = sorted(seq_dict.values(), key=lambda x: x['code'])
        for seq in seqlist:
            seq['tasks'] = sort_tasks_by_step(seq['tasks'].values())
            for task in seq['tasks']:
                task['users'] = sorted( task['users'].values(), key=lambda x: x['login'])
            if USE_FUNKY_CLASSES:
                seq['tasks'] = list(map(QsTask, seq['tasks']))
        print('Processed raw data:', time.time()-tm)

        return seqlist

    def print_balls():
        for seq in seqlist:
            """
            {'code':       'q001.5',
             'frames':     1258,
             'id':         4727,
             'seconds':    '52',
             'shot_count': 6,
             'tasks':      [{
                 '_metadata':   '[["fin", 6, 1258, 100.0]]',
                 'bid_days':    1.31042,
                 'code':        'q001.5_layout',
                 'days_adjust': None,
                 'id':          297871,
                 'link_type':   'Sequence',
                 'status':      'fin',
                 'step':        'layout',
                 'users':       [{
                     'id':    35,
                     'login': 'morten.overlie',
                     'pj':    'd3687e3a-bf57-4b91-935b-3d72e9a9993d',
             }]}]}"""
            print(f"{seq['code']} - {seq['title']} ({seq['shot_count']} shots)/{seq['frames']} frames")
            for task in seq['tasks']:
                users = [user['login'] for user in task['users']]
                print(f"    {task['step']} - {task['code']} ({task['status']}) - {users}")
                for user in task['users']:
                    print(f"        {user['login']}")



    rows = do_raw()
    seqlist = transform(rows)
    return seqlist
