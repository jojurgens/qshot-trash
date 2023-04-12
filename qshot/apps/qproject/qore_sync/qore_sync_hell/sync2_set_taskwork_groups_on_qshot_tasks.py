"""
QORE TO QSHOT CONVERTER BOOM BOOM

AUTO GENERATED CODE, DO NOT EDIT!
Created by `pissparser` 0.0.0.01.31z.z.666 alpha beta gamma
May 35, 1937, Git SHA1 12-f0u-9ck-518-4473-qo-9982re
"""

# -*- coding: utf-8-*-

"""
+----------+----------------------+---------+-------------------------------------------------------------------------+---------+-----------+----------------------+--------------+----------------+-------------+--------------------+---------------+--------------+------------+------------+----------------+-------+-----------------------+
| asset_id | code                 | user_id | name                                                                    | task_id | task_step | asset_code           | project_code | user_shortname | sequence_id | task__taskgroup_id | sequence_code | taskgroup_id | asset_type | project_id | task_link_type |    id | TaskWork.taskgroup_id |
+----------+----------------------+---------+-------------------------------------------------------------------------+---------+-----------+----------------------+--------------+----------------+-------------+--------------------+---------------+--------------+------------+------------+----------------+-------+-----------------------+
| 12473    | ambulance            |      15 | bukkene / ambulance_design - Jo (2023-01-22) False                      |  289895 | design    | ambulance            | bukkene      | Jo             | None        |               1043 | None          |         1043 | Vehicle    |       1010 | Asset          | 20768 |                  1043 |
| 12473    | ambulance            |      15 | bukkene / ambulance_design - Jo (2023-01-16) False                      |  289895 | design    | ambulance            | bukkene      | Jo             | None        |               1043 | None          |         1043 | Vehicle    |       1010 | Asset          | 22178 |                  1043 |
| 12473    | ambulance            |      15 | bukkene / ambulance_design - Jo (2023-01-17) False                      |  289895 | design    | ambulance            | bukkene      | Jo             | None        |               1043 | None          |         1043 | Vehicle    |       1010 | Asset          | 22179 |                  1043 |

| None     | q018.0               |    1019 | spermageddon / q018.0_anim - Chris (2023-01-26) False                   |  297472 | anim      | None                 | spermageddon | Chris          | 4718        |               1291 | q018.0        |         1291 | None       |       1439 | Sequence       | 21477 |                  1291 |
| None     | q018.0               |     913 | spermageddon / q018.0_anim - David.b (2023-01-23 00:00:00) False        |  297472 | anim      | None                 | spermageddon | David.b        | 4718        |               1291 | q018.0        |         1291 | None       |       1439 | Sequence       | 21551 |                  1291 |
| None     | q021.0               |     967 | spermageddon / q021.0_anim - Karl (2023-03-03) False                    |  299488 | anim      | None                 | spermageddon | Karl           | 4740        |               1291 | q021.0        |         1291 | None       |       1439 | Sequence       | 83989 |                  1291 |
"""
from sqlalchemy import update
from sqlalchemy import bindparam

from qshot import api
from qshot.sql.model import Task, TaskWork
from qshot.sql.session import get_engine
from qshot.sql.model import Task
from qshot.apps.qproject.qore_sync.qore_sync_hell.kill_me import FUCK_THIS, chunks

from qshot.sql import events
events.NO_EVENTS2 = False

FAEN_I_HELVETE = ''

TASKWORK_TASK_QUERY = """
SELECT
	TaskGroup.id            AS "taskgroup_id",

	TaskWork.code,
	TaskWork.name,
	TaskWork.taskgroup_id,
	TaskWork.id,

	Project.id         AS "project_id",
	Project.code       AS "project_code",

	User.id            AS "user_id",
	User.shortname     AS "user_shortname",

	Task.id            AS "task_id",
	Task.step          AS "task_step",
	Task.link_type     AS "task_link_type",
	Task.taskgroup_id  AS "task__taskgroup_id",

	Sequence.id        AS "sequence_id",
	Sequence.code      AS "sequence_code",

	Asset.id           AS "asset_id",
	Asset.code         AS "asset_code",
	Asset.type         AS "asset_type"

FROM TaskWork
	LEFT OUTER JOIN Project          ON Taskwork.project_id           = Project.id
	LEFT OUTER JOIN USER             ON Taskwork.user_id              = User.id

	# Perhaps use INNER JOIN on Task - this will exclude orphaned TaskWorks that
	# aren't linked  to any Tasks but it's probably better to discover them as
	# part of the query so that we can deal with them,
	LEFT OUTER JOIN Task             ON Taskwork.task_id              = Task.id

	LEFT OUTER JOIN Sequence         ON Task.sequence_id              = Sequence.id
	LEFT OUTER JOIN Asset            ON Task.asset_id                 = Asset.id
	LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id         = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id

WHERE TaskWork.retired = 0
	AND (Task.sequence_id IS NOT NULL or Task.shot_id IS NOT NULL or task.asset_id IS NOT NULL)
    %s
ORDER BY Project.id, Task.link_type, Asset.type
"""  % FAEN_I_HELVETE

def _asset_type(asstype):
    asstype = (asstype or '').lower()
    if asstype and asstype not in ('char', 'prop', 'set'):
        return 'prop'
    return asstype

SPERM_ANIM_HACK = {}
FORPULTE_SPERMAGEDDON_ANIMTASK_HACK = {
    '_nfi_category': u'43 ANIMASJON',
    '_nfi_name': u'ANIMATOR 10',
    '_nfi_number': 432320,
    'code': u'ANIMATOR 10*',
    'end_date': None,
    'ended': 0,
    'fm': 202500,
    'id': 1291,
    'label': u'ANIM Insert Name',
    'project_id': 1439,
    'projectname': u'spermageddon',
    'taskgroupdefault_id': 1168
}
PROBABLY_QORE_ACTIVITY_ID_ERROR = {
    (1415, 'asset', 'char', 'design'): {'id':  573,  'task_link_type': 'Asset',     'asset_type': 'Char', 'task_step': 'design'}, # kutoppen3 design
    (1010, 'asset', 'char', 'design'): {'id': 1043,  'task_link_type': 'Asset',     'asset_type': 'Char', 'task_step': 'design'}, # Bukkene design
    (1010, 'asset', 'prop', 'design'): {'id': 1043,  'task_link_type': 'Asset',     'asset_type': 'Prop', 'task_step': 'design'}, # Bukkene design
    (1415, 'asset', 'prop', 'design'): {'id':  573,  'task_link_type': 'Asset',     'asset_type': 'Prop', 'task_step': 'design'},
    (1415, 'asset', 'set', 'design'):  {'id':  573,  'task_link_type': 'Asset',     'asset_type': 'Set',  'task_step': 'design'},

    (1420, 'asset', 'char', 'model'):  {'id':  584,  'task_link_type': 'Asset',     'asset_type': 'Char', 'task_step': 'model'}, # dragonride
    (1423, 'sequence', '', 'anim'):    {'id':  732,  'task_link_type': 'Sequence',  'asset_type': '',     'task_step': 'anim'}, # elkompis, ANIMATOR 1
    (1425, 'asset', 'char', 'design'): {'id':  808,  'task_link_type': 'Asset',     'asset_type': 'Char', 'task_step': 'design'}, # solan tran
    (1425, 'asset', 'prop', 'design'): {'id':  808,  'task_link_type': 'Asset',     'asset_type': 'Char', 'task_step': 'design'}, # solan tran
    (1365, 'sequence', '', 'render'):  {'id':  258,  'task_link_type': 'Sequence',  'asset_type': '',     'task_step': 'render'}, # rekorden render
    (1365, 'sequence', '', 'render'):  {'id':  258,  'task_link_type': 'Sequence',  'asset_type': '',     'task_step': 'render'}, # rekorden render
    (1477, 'asset', 'char', 'design'): {'id': 1064,  'task_link_type': 'Asset',     'asset_type': 'Char', 'task_step': 'design'} # krake
}
# (1202, 'sequence', '', 'anim') kutoppen2 anim

def update_tasks__taskworks__set_taskgroup():
    def get_taskgroups():
        taskgroup_list_query = ("""
            SELECT * FROM TaskGroup
            WHERE qshot_type IN ('sequence', 'asset') AND step<>''
            AND project_id IS NOT NULL
            AND step != 'design'
            """)
        # WHERE project_id=1007
        #" WHERE qshot_type IN ('sequence', 'asset') AND step<>''"
        #" AND project_id IS NOT NULL"
        #" AND step != 'design'"
        #)
        taskgroup_list = api.execute_query(taskgroup_list_query)

        #taskgroup_list = map(sdict, taskgroup_list)
        taskgroups = {}
        dupes = {}

        for tg in taskgroup_list:
            key = (
                tg['project_id'],
                tg['qshot_type'].lower(), # type: ignore
                _asset_type(tg['asset_type']).lower(), # type: ignore
                tg['step'].lower() # type: ignore
            ) # type: tuple(int, str, str, str)
            tg['_KEY'] = key
            if key in taskgroups:
                SPERM_ANIM_HACK[tg['id']] = tg
                dupes.setdefault(key, [])
                dupes[key].append(tg)
                #if tg['_nfi_number']==432312 and tg['projectname']=='spermageddon':
            else:
                taskgroups[key] = tg
        for key, dupe in dupes.items():
            tg_matching_dupe = taskgroups[key]
            #print(u'DUPE: {projectname}, {code} - {created_at}'.format(**tg_matching_dupe))
            #for entry in dupe:
            #    print('   {id} {label}'.format(**entry))

        giga = api.execute_query(TASKWORK_TASK_QUERY)
        #giga = map(sdict, giga)
        return giga, taskgroups, dupes
    giga, taskgroups, dupe_taskgroups = get_taskgroups()

    taskwork_params = []
    task_params = []
    taskgroups_used = {}

    for gig in giga:  ## gig = giga[2222]
        tg = None
        if gig['project_code'] == 'spermageddon' and gig['task_step']=='anim':
            #print(gig['name'])
            tg = FORPULTE_SPERMAGEDDON_ANIMTASK_HACK
        else:
            key = (gig['project_id'],
                   gig['task_link_type'].lower(), # type: ignore
                   _asset_type(gig['asset_type']), # type: ignore
                   gig['task_step'].lower()) # type: ignore

            if key in taskgroups:
                taskgroups_used[key] = taskgroups.pop(key)
                tg = taskgroups_used[key]
            elif key in taskgroups_used:
                tg = taskgroups_used[key]
            elif key in PROBABLY_QORE_ACTIVITY_ID_ERROR:
                tg = PROBABLY_QORE_ACTIVITY_ID_ERROR[key]
                assert '{task_link_type} {task_step}'.format(**gig) \
                       == '{task_link_type} {task_step}'.format(**tg)
            else:
                tg
        if tg:
            taskwork_params.append({
                'asset_type':    gig['asset_type'],
                'step':          gig['task_step'],
                'link_type':     gig['task_link_type'],
                'taskgroup_id':  tg['id'],
                '_ID_':          gig['id'],
                '_TASK_ID_':     gig['task_id']
            })
            task_params.append({
                'taskgroup_id': tg['id'],
                '_ID_': gig['task_id']
            })
        else:
            # Ignore silly entries that are obviously wrong - probably just some random tests
            blodig_burger = ((gig['task_link_type'] or '').lower(),
                             (gig['asset_type'] or '').lower(),
                              gig['task_step'].lower())
            if blodig_burger in (('asset', 'set', 'cloth'),
                                 ('asset', 'prop', 'shapes'),
                                 ('sequence', '', 'block')):
                continue
            if gig['project_code'] is None:
                continue
            print('NOTFOUND: %s - %s' % (gig['project_code'], key))


    taskwork_statement = \
        update(TaskWork).where(TaskWork.id==bindparam('_ID_')) \
                        .values(
                            asset_type    = bindparam('asset_type'),
                            step          = bindparam('step'),
                            link_type     = bindparam('link_type'),
                            taskgroup_id  = bindparam('taskgroup_id')
                        )
    print('Apply %i TaskWorks changes' % len(taskwork_params))
    for batch in chunks(taskwork_params, 5000):
        with get_engine().connect() as conn:
            conn.execute(taskwork_statement, batch)


    task_statement = \
        update(Task).where(Task.id==bindparam('_ID_')) \
                     .values(
                         taskgroup_id = bindparam('taskgroup_id')
                     )

    print('Apply %i Task changes' % len(task_params))
    for batch in chunks(task_params, 5000):
        with get_engine().connect() as conn:
            conn.execute(task_statement, batch)


if __name__=='__main__':
    #sync1_qore_activities_to_taskgroups()
    update_tasks__taskworks__set_taskgroup()


"""
NOTFOUND: bukkene - (1010L, u'asset', 'prop', u'shapes')
NOTFOUND: kutoppen2 - (1202L, u'sequence', '', u'anim')
NOTFOUND: kutoppen2 - (1202L, u'sequence', '', u'anim')
NOTFOUND: ving_cg_asset - (1387L, u'asset', u'char', u'shapes')
NOTFOUND: likefintsomfor - (1406L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
NOTFOUND: maskot - (1429L, u'asset', u'char', u'design')
NOTFOUND: nordlys_pilot - (1440L, u'asset', u'char', u'assfx')
"""