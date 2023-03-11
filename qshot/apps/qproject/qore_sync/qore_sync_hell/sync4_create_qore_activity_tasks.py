# coding: utf-8

from sqlalchemy import update
from sqlalchemy import bindparam
from qshot.api.db import execute_query
from qshot.sql.session import get_engine
from qshot.sql.model import Task, User, TaskWork, TaskGroup
from qshot.apps.qproject.qore_sync.qore_sync_hell.kill_me import prettify, chunks # type: ignore



ERRORS = []
DRITT_QUERY = """
SELECT
    IF (LENGTH(TaskGroup.category) > 0, TaskGroup.category, TaskGroupDefault.category_label) AS "tg.category",
    IF (LENGTH(TaskGroup.label) > 0, TaskGroup.label, TaskGroupDefault.label) AS "tg.label",
    TaskGroupDefault.number AS "tg.number",
    TaskGroup.id            AS "tg.id",
    TaskGroup.ended         AS "tg.ended",
    TaskWork.name ,
    TaskWork.id   ,
    Project.id      AS "prj.id",
    Project.code    AS "prj.code",
    User.id         AS "usr.id",
    User.shortname  AS "usr.shortname",
    Task.id         AS "task.id"
FROM TaskWork
    LEFT OUTER JOIN Project          ON Taskwork.project_id           = Project.id
    LEFT OUTER JOIN User             ON Taskwork.user_id              = User.id
    LEFT OUTER JOIN Task             ON Taskwork.task_id              = Task.id
    LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id         = TaskGroup.id
    LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id

WHERE TaskWork.retired = 0
ORDER BY TaskWork.date
""".strip()

def sync4_create_qore_activity_tasks():
    stuff = execute_query(DRITT_QUERY)
    users = {usr.id: usr for usr in User.find()}

    tasks = Task.find(Task.asset_id==None,
                      Task.shot_id==None,
                      Task.sequence_id==None,
                      Task.project_id.notin_([213, 66, 1001]), # ignore bunch of very old tasks
                      Task.custom_task==False,
                      joined_load=['users']
                      ) # type: list[Task]
    taskdict = {}
    for t in tasks:
        if not t.users:
            continue
        key = (t.taskgroup_id, t.project_id, t.users[0].id)
        taskdict[key] = t

    new_tasks = []
    for tw in stuff:
        key = (tw['tg.id'], tw['prj.id'], tw['usr.id'])
        if key in taskdict:
            task = taskdict[key]
        else:
            task = Task('yolo')
            task.add_to_session()
            taskdict[key] = task
            new_tasks.append(task)

        user = users.get(tw['usr.id'])
        if user:
            task_users = [user]
        else:
            task_users = []
        task.code         =  '%s - %s' % (tw['tg.category'], tw['tg.label'])
        task.taskgroup_id =  tw['tg.id']
        task.users        =  task_users
        task.project_id   =  tw['prj.id']
        task.projectname  =  tw['prj.code']
        task.link_type    =  'Qore'
        task.status       =  'fin' if tw['tg.ended'] else 'ip'

##        tw.task = task

    Task.commit()

    #replace_sessions()
    taskwork_query = (
        'SELECT  id, `code`, project_id, user_id, taskgroup_id, task_id'
        ' FROM `TaskWork`'
        ' WHERE TaskWork.retired=0'
        "   AND TaskWork.`date` >= '2023-02-20'"
        "   AND TaskWork.`date` <= '2023-02-26'"
        "   AND TaskWork.user_id = 828"
    )
    taskworks = execute_query(taskwork_query)
    from qshot.lib import prettytable
    prettytable.main(list(taskworks[0].keys()), taskworks)

    suckers = []
    params = []
    for tw in taskworks:
        key = (tw['taskgroup_id'], tw['project_id'], tw['user_id'])
        if key in taskdict:
            params.append({
                '_ID_': tw['id'],
                'task_id': tw['task_id']
            })
        else:
            suckers.append(tw)

    statement = \
        update(TaskWork).where(TaskWork.id==bindparam('_ID_')) \
                        .values(
                            task_id = bindparam('task_id')
                        )
    with get_engine().connect() as conn:
        conn.execute(statement, params)



if __name__=='__main__':
    sync4_create_qore_activity_tasks()