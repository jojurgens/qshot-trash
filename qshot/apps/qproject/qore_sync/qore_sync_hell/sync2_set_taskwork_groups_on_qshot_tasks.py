"""
QORE TO QSHOT CONVERTER BOOM BOOM

AUTO GENERATED CODE, DO NOT EDIT!
Created by `pissparser` 0.0.0.01.31z.z.666 alpha beta gamma
May 35, 1937, Git SHA1 12-f0u-9ck-518-4473-qo-9982re
"""

# -*- coding: utf-8-*-

from sqlalchemy import update
from sqlalchemy import bindparam

from qshot import api, sdict
##from qshot.lib import prettytable
from qshot.sql.model import Task, TaskWork
from qshot.sql.session import get_engine
from qshot.sql.model import Task
from qshot.apps.qproject.qore_sync.qore_sync_hell.kill_me import FUCK_THIS, chunks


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
	#AND (Task.link_type IS NULL OR Task.link_type='' OR TaskWOrk.taskgroup_Id IS NULL)

	#AND Task.link_type is null

	AND (Task.sequence_id IS NOT NULL or Task.shot_id IS NOT NULL or task.asset_id IS NOT NULL)
    %s
ORDER BY Project.id, Task.link_type, Asset.type
"""  % (
     #' AND TaskWork.id IN (22557, 22617, 22619, 22614, 22621, 22615)'
     ''
     )
"""	AND (Task.link_type IS NULL
	     OR Task.link_type=''
		 OR TaskWOrk.taskgroup_Id IS NULL)
"""
#AND TaskWork.step != 'design'
#AND TaskWork.taskgroup_id is NULL
#AND Task.retired = 0

def _asset_type(asstype):
    asstype = (asstype or '').lower()
    if asstype and asstype not in ('char', 'prop', 'set'):
        return 'prop'
    return asstype

ARNTZENS_BEDRITNE_HACK = []
def update_tasks__taskworks__set_taskgroup():
    def get_taskgroups():
        taskgroup_list_query = (
            "SELECT * FROM TaskGroup"
            " WHERE qshot_type IN ('sequence', 'asset') AND step<>''"
            " AND project_id IS NOT NULL"
            " AND step != 'design'"
        )
        taskgroup_list = api.execute_query(taskgroup_list_query)

        #taskgroup_list = map(sdict, taskgroup_list)
        taskgroups = {}
        dupes = {}
        # Srparater
        for tg in taskgroup_list:
            key = (
                tg['project_id'],
                tg['qshot_type'].lower(), # type: ignore
                _asset_type(tg['asset_type']).lower(), # type: ignore
                tg['step'].lower() # type: ignore
            ) # type: tuple(int, str, str, str)
            tg['_KEY'] = key
            if key in taskgroups:
                ARNTZENS_BEDRITNE_HACK.append(tg['id'])
                dupes.setdefault(key, [])
                dupes[key].append(tg)
            else:
                taskgroups[key] = tg
        for key, dupe in dupes.items():
            tg_matching_dupe = taskgroups[key]
            print(u'DUPE: {projectname}, {code} - {created_at}'.format(**tg_matching_dupe))
            for entry in dupe:
                print('   {id} {label}'.format(**entry))

        giga = api.execute_query(TASKWORK_TASK_QUERY)
        #giga = map(sdict, giga)
        return giga, taskgroups, dupes
    giga, taskgroups, dupe_taskgroups = get_taskgroups()

    taskwork_params = []
    task_params = []
    taskgroups_used = {}

    for gig in giga:  ## gig = giga[2222]
        key = (gig['project_id'],
               gig['task_link_type'].lower(), # type: ignore
               _asset_type(gig['asset_type']), # type: ignore
               gig['task_step'].lower()) # type: ignore

        if key in taskgroups:
            taskgroups_used[key] = taskgroups.pop(key)

        if key in taskgroups_used:
            tg = taskgroups_used[key]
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
            print('NOTFOUND:', gig['project_code'], key, gig)


    taskwork_statement = \
        update(TaskWork).where(TaskWork.id==bindparam('_ID_')) \
                        .values(
                            asset_type    = bindparam('asset_type'),
                            step          = bindparam('step'),
                            link_type     = bindparam('link_type'),
                            taskgroup_id  = bindparam('taskgroup_id')
                        )

    for batch in chunks(taskwork_params, 5000):
        with get_engine().connect() as conn:
            conn.execute(taskwork_statement, batch)


    task_statement = \
        update(Task).where(Task.id==bindparam('_ID_')) \
                     .values(
                         taskgroup_id = bindparam('taskgroup_id')
                     )

    for batch in chunks(task_params, 5000):
        with get_engine().connect() as conn:
            conn.execute(task_statement, batch)


if __name__=='__main__':
    #sync1_qore_activities_to_taskgroups()
    update_tasks__taskworks__set_taskgroup()
