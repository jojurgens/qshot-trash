"""
QORE TO QSHOT CONVERTER BOOM BOOM

AUTO GENERATED CODE, DO NOT EDIT!
Created by `pissparser` 0.0.0.01.31z.z.666 alpha beta gamma
May 35, 1937, Git SHA1 12-f0u-9ck-518-4473-qo-9982re
"""
# -*- coding: utf-8-*-
# pyright: reportGeneralTypeIssues=true



"""
NEW: arctic_aqua_screen/PRODUSENT* -  (2023-04-03)
NEW: arctic_aqua_screen/PROSJEKTLEDER/LINE PRODUCER* - UTVIKLING: LINE PROD (2023-04-03)
NEW: arctic_aqua_screen/ANIMATØR 1* -  (2023-04-03)
NEW: arctic_aqua_screen/DESIGN* -  (2023-04-03)
NEW: sykehusbarn/DESIGN* - Plakater In-House (2023-04-11)
NEW: newposes/ANIMATØR 1* -  (2023-04-11)
NEW: newposes/COMP* -  (2023-04-11)
NEW: newposes/LIGHT* -  (2023-04-11)
NEW: newposes/PRODUKSJONSLEDER* -  (2023-04-11)
NEW: frode/ANDRE KOSTNADER* -  (2023-04-11)
NEW: 2023_sovgodt/PRODUKSJONSLEDER* -  (2023-04-11)
NEW: 2023_sovgodt/ANIMASJONSREGI* -  (2023-04-11)
NEW: 2023_sovgodt/MANUSKRIPT* -  (2023-04-11)
NEW: 2023_sovgodt/STORYBOARD* -  (2023-04-11)
NEW: newposes/ANIMASJONSREGI* -  (2023-04-11)
NEW: newposes/DESIGN* -  (2023-04-11)
NEW: lindgren_lystiggjok/LAYOUT* -  (2023-04-12)


[(tg.code, int(tg.id)) for tg in NEW]
[(u'PRODUSENT*', 1876),
 (u'PROSJEKTLEDER/LINE PRODUCER*', 1877),
 (u'ANIMAT\xd8R 1*', 1878),
 (u'DESIGN*', 1879),
 (u'DESIGN*', 1880),
 (u'ANIMAT\xd8R 1*', 1881),
 (u'COMP*', 1882),
 (u'LIGHT*', 1883),
 (u'PRODUKSJONSLEDER*', 1884),
 (u'ANDRE KOSTNADER*', 1885),
 (u'PRODUKSJONSLEDER*', 1886),
 (u'ANIMASJONSREGI*', 1887),
 (u'MANUSKRIPT*', 1888),
 (u'STORYBOARD*', 1889),
 (u'ANIMASJONSREGI*', 1890),
 (u'DESIGN*', 1891),
 (u'LAYOUT*', 1892)]
 """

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


##FAEN_I_HELVETE = u"""
##WHERE id IN (202859, # jotun - ANIMATOR 1
##	         202992, # 7 karakterer - CHAR MODEL
##	         202969 #  Rights & Brands - ANIMATOR 1
##	         )"""
FAEN_I_HELVETE = ''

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
        fm_query = 'SELECT * FROM Qa_activities' + FAEN_I_HELVETE
        activities = fm.execute_fm_query(fm_query) # type: list[dict] # type: ignore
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
            ('starting_date',   'start_date'),
            ('ending_date',    'end_date'),
            ('Billable',  'billable'),
        }
        NEW = []
        for ac in activities:
            #if ac['project_id']==395: # sperm

            if ac['Number'] not in taskgroupsdefaults_num:
                #ac['label']!='Eva\r\rAdministrasjon':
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
            print(u'NEW: %s %s/%s - %s (%s)'
                  % (tg.fm, tg.project.code, tg.code, tg.label, tg.created_at.strftime('%Y-%m-%d')))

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
                if tg.id==1290 and tg.projectname=='spermageddon' and tg.qshot_type=='Sequence':
                    print('Skip stupid anim hack')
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
    if column in ('start_date', 'end_date') and old_value:
        old_value = old_value.date()
    if old_value != new_value:
        if column not in ('start_date', 'end_date', 'code') \
            and not taskgroup.NEW:
            # and new_value not in ('ANIM Ulrik Intern','ANIM Ulrik Animator3'
            try:
                print(u"setattr %s %s/%s %s: %s > %s"
                      % (taskgroup.projectname,
                         taskgroup._nfi_category,
                         taskgroup._nfi_name,
                         column,
                         old_value,
                         new_value))
            except:
                print("setattr %s %s/%s %s (unicode fail)"
                      % (taskgroup.projectname,
                         taskgroup._nfi_category,
                         taskgroup._nfi_name,
                         column))
            taskgroup
        taskgroup[column] = new_value


        #and (column, old_value, new_value)!=('ended', False, 1)\
if __name__=='__main__':
    buttfucker = SyncParty()
    buttfucker.main()