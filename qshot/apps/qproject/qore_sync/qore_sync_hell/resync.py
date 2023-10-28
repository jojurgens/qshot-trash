"""
QORE TO QSHOT CONVERTER BOOM BOOM

AUTO GENERATED CODE, DO NOT EDIT!
Created by `pissparser` 0.0.0.01.31z.z.666 alpha beta gamma
May 35, 1937, Git SHA1 12-f0u-9ck-518-4473-qo-9982re
"""

# coding: utf-8
from __future__ import print_function

import sys
#sys.path.append(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\work\deprecated')

# FIXED Sun April 23


if __name__=='__main__':
    import os, sys, imp
    if not os.path.exists(__file__) and os.curdir=='.':
        rootdir = os.path.abspath('.')
    else:
        rootdir = os.path.dirname(__file__)

    while os.path.basename(rootdir) != 'qshot':
        print(rootdir)
        rootdir = os.path.dirname(rootdir)
    imp.load_module('startup',
                    *imp.find_module('startup', [rootdir])).startup()


from sqlalchemy import insert
from qshot.api.db import execute_query
from qshot.sql.model import TaskWork, TaskGroup
from qshot.sql.session import get_engine
import qshot.apps.qproject.qore_sync.qcock.qore_readers as fm
from qshot.apps.qproject.qore_sync.qore_sync_hell.kill_me import chunks
from qshot.sql import events
events.NO_EVENTS2 = False


# DELETE FROM taskwork WHERE created_by_str='qore'
ERRORS = []

ammefri = TaskGroup.find(TaskGroup.projectname=='ferie_fravaer')#=='Ferie, syk, etc')
ammefri = {tg.fm: tg for tg in ammefri}

from qshot import Path
from qshot.lib.helpers import days_in_week
FAEN_I_HELVETE = False
CACHE = 1

def get_stuff(year, week, user, nfi_number):
    dates = days_in_week(year, week)
    qs_users = execute_query('SELECT * FROM User')
    qs_users_by_id = {x['id']: x for x in qs_users}
    user_fm = qs_users_by_id[user]['fm']
    qs_projects = execute_query('SELECT * FROM Project WHERE fm IS NOT NULL')

    qs_taskworks = execute_query(
        "SELECT id, code, fm, project_id, user_id, date, taskgroup_id, hours "
        " FROM TaskWork"
        " WHERE retired=0"
        " AND user_id=%i"
        " AND date>='%s' "
        " AND date<='%s' "
        % (user,
           dates[0].strftime('%Y-%m-%d'),
           dates[-1].strftime('%Y-%m-%d'))
        )
    #if CACHE:
    #    qs_taskgroups = Path('C:/qvisten_pipeline/taskgroups.pickle').read(pickle=True)
    #else:
    qs_taskgroups = execute_query("""
        SELECT IF(LENGTH(tg.category)>0, tg.category, tgdef.category_label) AS "category",
               IF(LENGTH(tg.label)>0, tg.label, tgdef.label) AS "label",
               tg.id,
               tg.fm,
               tg.project_id,
               tg._nfi_number,
               tgdef.id AS taskgroupdefault_id
        FROM taskgroup AS tg
        INNER JOIN taskgroupdefault AS tgdef
        ON tg.taskgroupdefault_id = tgdef.id"""
    )

    users            = {x['fm']: x for x in qs_users}
    projects         = {x['fm']: x for x in qs_projects}
    taskgroups_by_fm = {x['fm']: x for x in qs_taskgroups}

    taskgroups_by_shit = {}
    for tg in taskgroups_by_fm.values():
        key = (tg['project_id'], tg['_nfi_number'])
        taskgroups_by_shit.setdefault(key, [])
        taskgroups_by_shit[key].append(tg)

    conditions = {
       'conditions': [
           ['sheet_employee_id', 'is', user_fm],
           ['sheet_year', 'is', 2023],
           #['sheet_month', 'is', 1]
           ],
       'operator': 'all'
    }
    if nfi_number:
        conditions['conditions'].append(
            ['activity_number', 'is', nfi_number]
        )

    hours = fm.normalize_hours(conditions, qshot_activities=True)
    hours2 = [d for d in hours if d['date'] >= dates[0] and d['date']<=dates[1]]
##    for x in hours2:
##        print(u'{date} {code}'.format(**x))

    return users, projects, taskgroups_by_fm, hours2, qs_taskworks

def check_dupes(qs_taskworks):
    qs_taskworks_dict = {}
    qs_taskworks_dupes = {}
    for tw in qs_taskworks:
        key = tuple([tw[k] for k in ('project_id', 'user_id', 'date', 'taskgroup_id')])
        if key in qs_taskworks_dict:
            #print('dupe', tw['code'])
            if key not in qs_taskworks_dupes:
                qs_taskworks_dupes[key] = [qs_taskworks_dict[key]]
            qs_taskworks_dupes[key].append(tw)
        qs_taskworks_dict[key] = tw
    if qs_taskworks_dupes:
        qs_taskworks_dupes
    return qs_taskworks_dupes

def get_existig_records(hours, user, dates, nfi_number):
    query = (
        TaskWork.query()
                .filter(TaskWork.user_id==user,
                        TaskWork.date.in_(dates),
                        TaskWork.retired==False)
                .join(TaskWork.taskgroup)
    )
    if nfi_number:
        query = query.filter(TaskGroup._nfi_number==nfi_number)
    ##from  qshot.sql.helpers import print_query
    ##print_query(query)
    taskworks = query.all()
    taskwork_fukkers = {}
    for tw in taskworks:
        #taskwork_fukkers.setdefault(tw.project_id, {})
        #taskwork_fukkers[tw.project_id].setdefault(str(tw.date), [])
        #taskwork_fukkers[tw.project_id][str(tw.date)].append(tw)
        taskwork_fukkers.setdefault(tw.name, [])
        taskwork_fukkers[tw.name].append(tw)

    if taskwork_fukkers:
        print('Already synced:')
        import pprint
        pprint.pprint(taskwork_fukkers)
        #for piss in hours:
        #    print(u"    {date}: {hours:>6} hrs on '{code}'".format(**piss))
    return taskwork_fukkers

def sync3_qore_activities_to_taskworks(year, week, user, nfi_number, preview=False):
    users, projects, taskgroups_by_fm, hours, qs_taskworks \
        = get_stuff(year, week, user, nfi_number)
    if not hours:
        return
    print('WEEK', week)

    qs_taskworks_dupes = check_dupes(qs_taskworks)
    entries = []
    #i = 0
    fails = {
        'orphans': {},
        'missing_project': [],
        'missing_user': []
    }
    dates = [h['date'].strftime('%Y-%m-%d') for h in hours]

    taskwork_fukkers = get_existig_records(hours, user, dates, nfi_number)

    for row in hours:
        if not row['qs_entity_type']:
            row
        if not row['hours']:# and row['date'].year == YEAR and row['date'].day in (27,28,29,30,31):
            continue

        user = users.get(row['fm_employee_id'])
        if not user:
            user = {'id': None,'shortname': 'qore user: %s' % row['fm_employee_id']}
            fails['missing_user'].append(row)

        project = projects.get(row['fm_project_id'])
        if not project:
            project = {'id': None,'code': 'qore project: %s' % row['fm_project_id']}
            fails['missing_project'].append(row)

        taskgroup = taskgroups_by_fm.get(row['fm_activity_id'])
        if not taskgroup:
            key = (row['fm_project_name'], row['fm_project_id'], row['fm_activity_label'])
            #if not any([key.startswith(x) for x in SKIP]):
            fails['orphans'].setdefault(key, [])
            fails['orphans'][key].append(row)
            continue

        NAME = (
            u'{project[code]}\\{taskgroup[category]}\\{taskgroup[label]}'
            u'\\{user[shortname]}\\{row[date]}'
        ).format(**locals())

        if NAME in taskwork_fukkers:
            #.get(project['id'], {}).get(str(row['date'])):
            if row['hours'] != taskwork_fukkers[NAME][0]['hours']:
                print(
                    u" MISMATCH - MUST BE FIXED MANUALLY:"
                    "\n    {qore_hrs}/{qcl_hrs} hours"
                    "\n{name}".format(
                        qore_hrs = row['hours'],
                        qcl_hrs = taskwork_fukkers[NAME][0]['hours'],
                        name = NAME
                    )
                )
            else:
                print(u"   ok     {}: {}".format(row['hours'], NAME.replace('\r', ' ')))
            continue

        params = {
            'project_id':     project['id'],
            'projectname':    project['code'],
            'username':       user['shortname'],
            'user_id':        user['id'],
            'comment':        row['comment'],
            'hours':          row['hours'],
            'fm':             row['fm'],
            'created_at':     row['created'],
            'date':           row['date'],
            'created_by_str': 'Qore',
            'groupname':      'FUCK',
            'code':           u'{taskgroup[category]} - {taskgroup[label]}'.format(**locals()),
            'taskgroup_id':   taskgroup['id'],
            'name':           NAME
        }
        entries.append(params)

    if entries:
        print('-'*80)
        print('SYNC...')
        for piss in entries:
            print(u"     {date}: {hours:>6} hrs on '{name}'".format(**piss))

    if preview:
        if entries:
            raw_input('\nPress Enter to apply changes...\n\n')
        else:
            raw_input('\nNo changes found')
            sys.exit(0)

    if entries:
        i = 0
        batch_size = 1000
        for batch in chunks(entries, batch_size):
            i += 1
            print('Chunk {chunknum}, {start}-{end} of {total} rows'
                  .format(chunknum = i,
                          start = batch_size * (i-1),
                          end = batch_size * (i-1) + len(batch) - 1,
                          total = len(entries)))

            with get_engine().connect() as conn:
                conn.execute(insert(TaskWork), batch)
    return entries

def fuck_this(week, user_id):
    sync3_qore_activities_to_taskworks(2023, week, user_id, None, preview=True)
    import qshot.apps.qproject.qore_sync.qore_sync_hell.sync4_create_qore_activity_tasks as sync4
    sync4.sync4_create_qore_activity_tasks()
    raw_input('Done - reload QClock')


if __name__=='__main__':
    from  qshot import wing
    wing()
    print('-'*80)
    week, user_id = int(sys.argv[1]), int(sys.argv[2])
    fuck_this(week, user_id)
##    for i in range(1, 14):
##        # juilja 	LIGHT 434226
##        sync3_qore_activities_to_taskworks(2023, i, 938, None, preview=False)
##    #
##    #for i in range(1, 14):
##    #    # borja 	LIGHT 434226
##    #    sync3_qore_activities_to_taskworks(2023, i, 836, 434226, preview=False)
##    #
##    #for i in range(6, 8):
##    #    # borja promo berlin 431220
##    #    sync3_qore_activities_to_taskworks(2023, i, 836, 431220, preview=False)
##
##
##
##    ##for i in range(4, 14):
##    ##    # JAN Svein-otto	Vitaminbj rn	CHAR RIG 434224
##    ##    # FEB Svein-otto	Vitaminbj rn	CHAR RIG 434224
##    ##    # FEB Svein-otto	Bertel   Steen - reklamepus 1	CHAR RIG 434224
##    ##    # 434264 set rig
##    ##    #sync3_qore_activities_to_taskworks(2023, i, 827, 434224, preview=False)
##    ##    #sync3_qore_activities_to_taskworks(2023, i, 827, 434264, preview=False)
##    ##    #sync3_qore_activities_to_taskworks(2023, i, 827, 434273, preview=False)  # prop look
##    ##    #sync3_qore_activities_to_taskworks(2023, i, 827, 434263, preview=False)  # set look
##    ##    #sync3_qore_activities_to_taskworks(2023, i, 827, 434263, preview=False)  # prop model
##    ##    sync3_qore_activities_to_taskworks(2023, i, 827, None, preview=False)  # char model
##
##
##
##    import qshot.apps.qproject.qore_sync.qore_sync_hell.sync4_create_qore_activity_tasks as sync4
##    sync4.sync4_create_qore_activity_tasks()
