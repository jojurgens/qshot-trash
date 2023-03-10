"""
QORE TO QSHOT CONVERTER BOOM BOOM

AUTO GENERATED CODE, DO NOT EDIT!
Created by `pissparser` 0.0.0.01.31z.z.666 alpha beta gamma
August 31, 1937, Git SHA1 12-f0u-9ck-518-4473-qo-9982re
"""

# -*- coding: utf-8-*-

if __name__=='__main__':
    # Add this version of Qshot to top of sys.path when running this file directly
    import os, sys, imp; x = os.path.dirname(__file__)
    while os.path.basename(x) != 'qshot':
        x = os.path.dirname(x)
    imp.load_module('startup', *imp.find_module('startup', [x])).startup()
    del(x,imp)

import datetime as dt
from qshot.qsix import unicode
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

from qshot.sql.model import TaskGroupDefault, TaskGroup, TaskWork, Task, Project

"""
91100: RnD RESEARCH PERSONAL (uavhengig av prosjekt)
91101: RnD RESEARCH (prosjektrelatert)
434260: SET MODEL PREVIZ
434271: PROP MODEL PREVIZ
None: Egner presentasjon - poster
None: Promo - logo
None: Promo - logo engelsk
434271: PROP MODEL PREVIZ
91101: RnD RESEARCH (prosjektrelatert)
91101: RnD RESEARCH (prosjektrelatert)
999998: HEAD OF STUDIO
"""
FITTEFAUILURE = []
def qore_activities_to_taskgroups():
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
            #ac['Number'] = ac['Number'] or -666
            #print('%s: %s' % (ac['Number'], ac['Name']))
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
        #if column not in (12,22):
        #    #'_fm_number', 'label', 'end_date',
        #    #              '_nfi_name', '_nfi_category', '_nfi_number'
        #    #              ):
        #    print("%s - %s = '%s' > '%s'" % (taskgroup, column, old_value, new_value))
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


        if prettify('', ac['label'])==tgd.label:
            tg.label = ''
        else:
            SET_VALUE(tg, 'label', ac['label'])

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

def set_taskwork_groups_on_qshot_tasks():
    projects = qshot.api.execute_query('SELECT project_id FROM TaskWork WHERE project_id IS NOT NULL')
    projects = list(sorted(set([x['project_id'] for x in projects])))
    for project_id in projects:
        replace_sessions()
        qshot.api.find('Project', id=0) # force reconnect
        _do_set_taskwork_groups_on_qshot_tasks(project_id)


def _do_set_taskwork_groups_on_qshot_tasks(project_id):
    from sqlalchemy.orm import joinedload
    taskgrpups = TaskGroup.query()\
                          .filter(TaskGroup.project_id==project_id,
                                  TaskGroup.qshot_type.in_(['Sequence',
                                                            'Shot', 'Asset']))
    groupdict = {}
    for tg in taskgrpups:
        key = '{projectname} {qshot_type} {asset_type} {step}'.format(**tg.DATA).replace('  ', ' ').lower()
        if key in groupdict:
            key
        groupdict[key] = tg

    #     .filter(TaskWork.projectname=='tinseltown')\
    taskworks_query = TaskWork.query()\
                              .options(joinedload(TaskWork.task)\
                              .joinedload(Task.asset)
                              ).filter(Task.retired==1,
                                       TaskGroup.project_id==project_id)
    print_query(taskworks_query)
    taskworks = taskworks_query.all()
    no_task = []
    no_taskgroup = []

    for i, tw in enumerate(taskworks):
        print(tw.task, tw)
        task = tw.task
        ##if not task:
        ##    #print('    MISSING TaskGroup: ' + key)
        ##    no_task.append(key)

        if task:
            ##step = tw.step
            if task.asset_id:
                enttype = 'Asset'
                if not task.asset:
                    continue
                asstype = task.asset.type
                if asstype.lower() not in ('char', 'prop', 'set'):
                    asstype = 'prop'
            elif task.sequence_id:
                enttype = 'Sequence'
                asstype = ''
            else:
                no_task.append(tw)
                continue
            key = ('{projectname} {qshot_type} {asset_type} {step}'\
                   .format(projectname=tw.projectname,
                           qshot_type=enttype,
                           asset_type=asstype,
                           step=tw.step)).replace('  ', ' ').lower()
            taskgrop = groupdict.get(key)
            if taskgrop:
                tw.task.taskgroup = taskgrop
                tw.taskgroup = taskgrop
                tw.link_type = taskgrop.qshot_type
                tw.asset_type = asstype
            else:
                if key not in no_taskgroup:
                    print('MISSING TaskGroup: ' + key)
                    no_taskgroup.append(key)

            if i>0 and i % 1000 == 0:
                TaskWork.commit()
    TaskWork.commit()

if __name__=='__main__':
    #qore_activities_to_taskgroups()
    set_taskwork_groups_on_qshot_tasks()
