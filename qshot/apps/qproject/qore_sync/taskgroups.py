"""
QORE TO QSHOT CONVERTER BOOM BOOM

AUTO GENERATED CODE, DO NOT EDIT!
Created by `pissparser` 0.0.0.01.31z.z.666 alpha beta gamma
August 31, 1937, Git SHA1 12-f0u-9ck-518-4473-qo-9982re
"""

# -*- coding: utf-8-*-
# pyright: reportGeneralTypeIssues=false

if __name__=='__main__':
    # Add this version of Qshot to top of sys.path when running this file directly
    import os, sys, imp; x = os.path.dirname(__file__)
    while os.path.basename(x) != 'qshot':
        x = os.path.dirname(x)
    imp.load_module('startup', *imp.find_module('startup', [x])).startup()
    del(x,imp)

import datetime as dt
from qshot.sql.model import TaskGroupDefault, TaskGroup, TaskWork, Task, Project
from qshot.sql.helpers import print_query, format_query
import qshot.apps.qclock.api.filemaker as fm
import qshot.api.db as db
from qshot.sql import events
events.NO_EVENTS2 = True

def prettify(what, value):
    if value is None:
        return ''
    if what=='category':
        value = ' '.join(value.split(' ')[1:])
    return value.replace(' / ', '/').capitalize()

def chunks(lst, n):
    """Yield successive n-sized chunks from lst."""
    for i in range(0, len(lst), n):
        yield lst[i:i + n]

from qshot.sql.model import TaskGroupDefault, TaskGroup, TaskWork, Task, Project


def sync1_qore_activities_to_taskgroups():
    fm_query = 'SELECT * FROM Qa_activities'
    activities = fm.execute_fm_query(fm_query, query_name='sync_acivities_taskwork')

    taskgroups = {tg.fm: tg for tg in TaskGroup.find()}
    taskgroupsdefaults = TaskGroupDefault.find()

    taskgroupsdefaults_fm  = {tgd['fm']: tgd for tgd in taskgroupsdefaults}
    taskgroupsdefaults_num = {tgd['number']: tgd for tgd in taskgroupsdefaults}

    projects = {p.fm: p for p in Project.find(Project.fm!=None)}

    MAPPING = {
        ('id',             'fm'),
        #('label',          'label'),
        ('Number',         '_fm_number'),
        ('ended_task',     'ended'),
        ('ending_date',    'end_date'),
        ('Billable',  'billable'),
    }
    NEW = []
    for ac in activities:
        if ac['Number'] not in taskgroupsdefaults_num:
            if not ac['Number']:
                ac['Number'] = 'NULL'
            if not  ac['activitiesstudio_id']:
                ac['activitiesstudio_id'] = 'NULL'
            print('INSERT INTO `qshot4`.`taskgroupdefault` '
                  '(`category`, `category_label`,          `code`,                  `label`, `number`,    `version`, `qvisten_custom`, `fm`, `qshot_type`, `asset_type`, `step`, `created_by_str`) '
                  "VALUES ('666 QVISTEN CUSTOM', '{Name}', 'qvisten_custom/{Name}', '{label}', {Number}, '1',        '1',            {activitiesstudio_id}, '', '', '', 'Qore');"
                  .format(**ac))
            continue

        if ac['id'] in taskgroups:
            tg = taskgroups[ac['id']]
        else:
            tg = TaskGroup(code = ac['Name'],
                           project = projects.get(ac['project_id']),
                           created_by_str = 'Qore',
                           add_to_session=True)
            NEW.append(tg)

        for fm_column, qs_column in MAPPING:
            fm_value, qs_value = tg[qs_column], ac[fm_column]
            if fm_value != qs_value:
                #print(u"{tg}  {qs_column} > {fm_column}: '{fm_value}' > '{qs_value}'".format(**locals()))
                SET_VALUE(tg, qs_column, ac[fm_column])

        do_dang_dang(projects, ac, tg,
                     taskgroupsdefaults_fm,
                     taskgroupsdefaults_num)
        tg.updated_by_str = 'Qshot'

    for tg in NEW:
        print('NEW: %s - %s' % (tg.code, tg.label))

    TaskGroup.commit()

def SET_VALUE(taskgroup, column, new_value):
    old_value = taskgroup[column]
    if old_value != new_value:
        #if column not in ('_fm_number', 'label', 'end_date',
        #    #              '_nfi_name', '_nfi_category', '_nfi_number'
        #    #              ):
        print("%s - %s = '%s' > '%s'" % (taskgroup, column, old_value, new_value))
        #
        taskgroup[column] = new_value

def do_dang_dang(projects,
                 ac,
                 tg, # type: TaskGroup
                 taskgroupsdefaults_fm, taskgroupsdefaults_num):
    # Remove values from TaskGroup if they match the TaskGroupDefault value
    SET_VALUE(tg, 'project', projects.get(ac['project_id']))

    tgd = taskgroupsdefaults_num[ac['Number']]
    SET_VALUE(tg, '_nfi_name', tgd.code)
    SET_VALUE(tg, '_nfi_category', tgd.category)
    SET_VALUE(tg, '_nfi_number', tgd.number)
    SET_VALUE(tg, '_fm_number', ac['Number'])
    tg.taskgroupdefault_id = tgd.id

    errors = []
    if tgd:

        # CATEGORY
        tg_category = prettify('', ac['category_label'])
        if tg_category==tgd.category_label:
            tg.category = ''
        else:
            tg.category = tg_category

        # CODE
        if ac['Name']==tgd.code:
            tg.code = '(%s)' % ac['Name']
        else:
            SET_VALUE(tg, 'code', ac['Name'])

        # LABEL
        if prettify('', ac['label'])==tgd.label:
            tg.label = ''
        else:
            SET_VALUE(tg, 'label', ac['label'])

        # qshot_type step asset_type
        for ac_col, tgd_col in [
            ('qs_entity_type', 'qshot_type'),
            ('qs_step',        'step'),
            ('qs_asset_type',  'asset_type')]:
            if not ac[ac_col]:
                ac[ac_col] = ''
            if (tgd[tgd_col] or '').lower() != ac[ac_col].lower():
                #errors.append("{tgd_col}: '{tgd_value}'/'{ac[ac_col]}'"
                #              .format(tgd_value=tgd[tgd_col], **locals()))
                errors.append('%s not set on Qore activity (%s)'
                              % (ac_col, tgd[tgd_col]))
            tg[tgd_col] = ac[ac_col]

        if errors:
            tg.errors = '; '.join(errors)

        if tg.qshot_type:
            if tg.qshot_type=='asset':
                tg.qshot_type = 'Asset'

            if tg.qshot_type=='sequence':
                tg.qshot_type = 'Sequence'

        elif tgd.category in ('61 ADMINISTRASJON', '61 ADMINISTRATION', '666 QVISTEN CUSTOM', '49 IT'):
            tg.qshot_type = 'Studio'
        else:
            tg.qshot_type = 'Project'

import qshot.api
from qshot.sql.helpers import print_query
from qshot.sql.helpers import format_query, replace_sessions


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
	INNER JOIN Task             ON Taskwork.task_id              = Task.id

	LEFT OUTER JOIN Sequence         ON Task.sequence_id              = Sequence.id
	LEFT OUTER JOIN Asset            ON Task.asset_id                 = Asset.id
	LEFT OUTER JOIN TaskGroup        ON TaskWork.taskgroup_id         = TaskGroup.id
	LEFT OUTER JOIN TaskGroupDefault ON TaskGroup.taskgroupdefault_id = TaskGroupDefault.id

WHERE TaskWork.retired = 0
	AND TaskWork.hours <> 0
	AND TaskWork.retired = 0
	AND Task.retired = 0
	AND (Task.sequence_id IS NOT NULL or Task.shot_id IS NOT NULL or task.asset_id IS NOT NULL)

ORDER BY TaskWork.date"""

from qshot import api, sdict
from qshot.sql.model import Task, TaskWork
from qshot.sql.model import TaskWork as TW
from qshot.sql.session import get_engine
from sqlalchemy import update
from sqlalchemy import bindparam

def sync2_set_taskwork_groups_on_qshot_tasks():
    taskgroup_list = api.execute_query(
        "SELECT * FROM TaskGroup"
        " WHERE qshot_type IN ('sequence', 'asset') AND step<>''"
        " AND project_id IS NOT NULL")
    taskgroup_list = map(sdict, taskgroup_list)
    taskgroups = {}
    dupes = []
    for tg in taskgroup_list:
        key = (tg.project_id,
               tg.qshot_type.lower(),
               tg.asset_type.lower(),
               tg.step.lower())
        if key in taskgroups:
            dupes.append(taskgroups[key].fm)
            dupes.append(tg.fm)
        else:
            taskgroups[key] = tg

    giga = api.execute_query(TASKWORK_TASK_QUERY)
    giga = map(sdict, giga)

    taskwork_params = []
    task_params = []

    for gig in giga:  # gig = giga[2222]
        key = (gig.project_id,
               gig.task_link_type.lower(),
               (gig.asset_type or '').lower(),
               gig.task_step.lower())
        if key in taskgroups:
            print(key)
            tg = taskgroups[key]
            taskwork_params.append({
                'asset_type':    gig.asset_type,
                'step':          gig.task_step,
                'link_type':     gig.task_link_type,
                'taskgroup_id':  tg.id,
                '_ID_':          gig.id
            })
            task_params.append({
                'taskgroup_id': tg.id,
                '_ID_': gig.task_id
            })


##    taskwork_statement = \
##        update(TaskWork).where(TaskWork.id==bindparam('_ID_')) \
##                        .values(
##                            asset_type    = bindparam('asset_type'),
##                            step          = bindparam('step'),
##                            link_type     = bindparam('link_type'),
##                            taskgroup_id  = bindparam('taskgroup_id')
##                        )
##
##    for batch in chunks(taskwork_params, 1000):
##        with get_engine().connect() as conn:
##            conn.execute(taskwork_statement, batch)


    task_statement = \
        update(Task).where(Task.id==bindparam('_ID_')) \
                     .values(
                         taskgroup_id = bindparam('taskgroup_id')
                     )

    for batch in chunks(task_params, 1000):
        with get_engine().connect() as conn:
            conn.execute(task_statement, batch)


if __name__=='__main__':
    #sync1_qore_activities_to_taskgroups()
    sync2_set_taskwork_groups_on_qshot_tasks()
