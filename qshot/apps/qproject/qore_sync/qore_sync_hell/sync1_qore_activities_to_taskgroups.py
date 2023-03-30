"""
QORE TO QSHOT CONVERTER BOOM BOOM

AUTO GENERATED CODE, DO NOT EDIT!
Created by `pissparser` 0.0.0.01.31z.z.666 alpha beta gamma
August 31, 1937, Git SHA1 12-f0u-9ck-518-4473-qo-9982re
"""

# -*- coding: utf-8-*-
# pyright: reportGeneralTypeIssues=true

if __name__=='__main__':
    # Add this version of Qshot to top of sys.path when running this file directly
    import os, sys, imp; x = os.path.dirname(__file__)
    while os.path.basename(x) != 'qshot':
        x = os.path.dirname(x)
    imp.load_module('startup', *imp.find_module('startup', [x])).startup() # type: ignore
    del(x,imp)

import datetime as dt
from qshot.sql.model import TaskGroupDefault, TaskGroup, Project
from qshot.sql.helpers import print_query, format_query
import qshot.apps.fmsync.filemaker as fm
import qshot.api.db as db
from qshot.apps.qproject.qore_sync.qore_sync_hell.kill_me import prettify




class SyncParty(object):
    """
    Find all activities and create as taskgroups
    """
    def __init__(self):
        (self.activities,
        self.taskgroups,
        self.taskgroupsdefaults_num,
        self.projects) = self.get_stuff()

    def get_stuff(self):
        fm_query = 'SELECT * FROM Qa_activities'
        ##if FUCK_THIS:
        ##    fm_query += ' WHERE id = %s' % FUCK_THIS
        activities = fm.execute_fm_query(fm_query) # type: list[dict] # type: ignore

        ##if FUCK_THIS:
        ##    taskgroups = {tg.fm: tg
        ##                  for tg in TaskGroup.find(TaskGroup.fm==FUCK_THIS)}
        ##else:
        taskgroups = {tg.fm: tg for tg in TaskGroup.find()}

        taskgroupsdefaults = TaskGroupDefault.find() # type: list[TaskGroupDefault]

        #taskgroupsdefaults_fm  = {tgd['fm']: tgd for tgd in taskgroupsdefaults}
        taskgroupsdefaults_num = {tgd['number']: tgd for tgd in taskgroupsdefaults}

        projects = {p.fm: p for p in Project.find(Project.fm!=None)}

        return (activities, taskgroups, taskgroupsdefaults_num, projects)

    def main(self):
        activities, taskgroups, taskgroupsdefaults_num, projects \
            = (self.activities, self.taskgroups, self.taskgroupsdefaults_num, self.projects)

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

            if ac['id'] in taskgroups: # taskgroups are qshot's version of activities; keyed by fm
                tg = taskgroups[ac['id']]
                tg.__dict__['NEW'] = False
            else:
                tg = TaskGroup(code = ac['Name'],
                               project = projects.get(ac['project_id']),
                               created_by_str = 'Qore',
                               add_to_session=True)
                #print(u'\nCREATE NEW: {label}, {created}'.format(**ac))
                tg.__dict__['NEW'] = True
                NEW.append(tg)

            for fm_column, qs_column in MAPPING:
                fm_value, qs_value = tg[qs_column], ac[fm_column]
                if fm_value != qs_value:
                    #print(u"{tg}  {qs_column} > {fm_column}: '{fm_value}' > '{qs_value}'".format(**locals()))
                    SET_VALUE(tg, qs_column, ac[fm_column])

            self.do_dang_dang(projects, ac, tg,
                              [],
                              taskgroupsdefaults_num)
            tg.updated_by_str = 'Qshot'

        for tg in NEW:
            print('NEW: %s - %s (%s)' % (tg.code, tg.label, tg.created_at.strftime('%Y-%m-%d')))

        TaskGroup.commit()

    def do_dang_dang(self,
                     projects,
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
        tg.created_at = ac['created']
        tg.created_by_str = 'Qore'
        tg.updated_by_str = 'Qore'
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
                tg.code = '%s*' % ac['Name']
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

def SET_VALUE(taskgroup, column, new_value):
    old_value = taskgroup[column]
    if old_value != new_value and not taskgroup.NEW:
        if column not in ('start_date', 'end_date', 'code') \
           and (column, old_value, new_value)!=('ended', False, 1):
            # and new_value not in ('ANIM Ulrik Intern','ANIM Ulrik Animator3'
            try:
                print("setattr %s/%s %s: '%s'>'%s'"
                      % (taskgroup._nfi_category,
                         taskgroup.nfi_name,
                         column,
                         old_value,
                         new_value))
            except:
                taskgroup
        taskgroup[column] = new_value


if __name__=='__main__':
    buttfucker = SyncParty()
    buttfucker.main()

# FUCK:
"""
bukkene / ambulance_design - Jo (2023-01-16)
dragonride / Dragons_Hunderfossen_model - Bjarmi (2022-03-30)
elkompis / q002.0_anim - Mauro G. (2022-01-11)
elkompis / q003.0_anim - Mauro G. (2022-01-20)
kardemommeby / q002.0_light - Nimesh (2021-06-04)
krake / crow_design - Roy K. (2022-09-01) True
kutoppen2 / q083.0_anim - Mads (2021-09-16)
kutoppen3 / agatha_design - Simon.d (2022-01-19)
kutoppen3 / bernt_design - Simon.d (2022-01-19)
kutoppen3 / brushAgatha_design - Amund S. (2022-01-20)
kutoppen3 / buttonAgatha_design - Amund S. (2022-01-19)
kutoppen3 / cabinBase_design - Simon.d (2022-01-25)
kutoppen3 / cabinCorridor_design - Simon.d (2022-01-20)
kutoppen3 / cloche_design - Amund S. (2022-01-20)
kutoppen3 / detectivKit_design - Amund S. (2022-01-21)
kutoppen3 / evidenceBagAgatha_design - Amund S. (2022-01-21)
kutoppen3 / evidenceBagGaute_design - Amund S. (2022-01-20)
kutoppen3 / fingerprintKit_design - Amund S. (2022-01-21)
kutoppen3 / fork_design - Amund S. (2022-01-19)
kutoppen3 / hoofPrint_design - Tonje.m (2022-07-07)
kutoppen3 / knife_design - Amund S. (2022-01-19)
kutoppen3 / locomotiveInt_design - Simon.d (2022-01-24)
kutoppen3 / notebookGaute_design - Amund S. (2022-01-20)
kutoppen3 / officeAlbert_design - Simon.d (2022-01-18)
kutoppen3 / policeTape_design - Amund S. (2022-01-21)
kutoppen3 / prisonCargoHold_design - Simon.d (2022-01-18)
kutoppen3 / trainTrackExt_design - Simon.d (2022-01-21)
kutoppen3 / train_design - Simon.d (2022-01-25)
likefintsomfor / q001.0_anim - David.b (2021-06-07)
maskot / Bertil_design - Roy K. (2022-09-28) True
solan_tran / workoutMachine_design - Roy K. (2022-09-29) True
"""
