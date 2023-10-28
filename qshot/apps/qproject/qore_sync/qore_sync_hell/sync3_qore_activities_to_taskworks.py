"""
QORE TO QSHOT CONVERTER BOOM BOOM

AUTO GENERATED CODE, DO NOT EDIT!
Created by `pissparser` 0.0.0.01.31z.z.666 alpha beta gamma
May 35, 1937, Git SHA1 12-f0u-9ck-518-4473-qo-9982re
"""

# coding: utf-8
from __future__ import print_function

import sys
sys.path.append(r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-beta\work\deprecated')

from sqlalchemy import insert
from qshot.api.db import execute_query
from qshot.sql.model import TaskWork, TaskGroup
from qshot.sql.session import get_engine
import qshot.apps.qproject.qore_sync.qcock.qore_readers as fm
from qshot.apps.qproject.qore_sync.qore_sync_hell.kill_me import chunks


# DELETE FROM taskwork WHERE created_by_str='qore'
ERRORS = []

ammefri = TaskGroup.find(TaskGroup.projectname=='ferie_fravaer')#=='Ferie, syk, etc')
ammefri = {tg.fm: tg for tg in ammefri}

from qshot import Path

FAEN_I_HELVETE = False
CACHE = False

def get_stuff():
    qs_users = execute_query('SELECT * FROM User')
    qs_projects = execute_query('SELECT * FROM Project WHERE fm IS NOT NULL')

    if CACHE:
        qs_taskworks = Path('C:/qvisten_pipeline/taskworks.pickle').read(pickle=True)
    else:
        qs_taskworks = execute_query("SELECT id, code, fm, project_id, user_id, date, taskgroup_id "
                                     " FROM TaskWork"
                                     " WHERE retired=0"
                                     " AND hours>0"
                                     " AND link_type in ('', 'Qore')")
        Path('C:/qvisten_pipeline/taskworks.pickle').write(qs_taskworks, pickle=True)

    if CACHE:
        qs_taskgroups = Path('C:/qvisten_pipeline/taskgroups.pickle').read(pickle=True)
    else:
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
        ON tg.taskgroupdefault_id = tgdef.id
        """)
        Path('C:/qvisten_pipeline/taskgroups.pickle').write(qs_taskgroups, pickle=True)

    #WHERE tg.qshot_type NOT IN ('Sequence', 'Asset')
    #  AND tG.retIred=0""")
    # AND tg.id in (5549, 1010, 109131)

    users = {x['fm']: x for x in qs_users}
    projects = {x['fm']: x for x in qs_projects}
    taskgroups_by_fm = {x['fm']: x for x in qs_taskgroups}

    taskgroups_by_shit = {}
    for tg in taskgroups_by_fm.values():
        key = (tg['project_id'], tg['_nfi_number'])
        taskgroups_by_shit.setdefault(key, [])
        taskgroups_by_shit[key].append(tg)

    if FAEN_I_HELVETE:
        conditions = {
           'conditions': [
               ['sheet_activity_id', 'is', (202859, # jotun - ANIMATØR 1
                                            202992, # 7 karakterer - CHAR MODEL
                                            202969 #  Rights & Brands - ANIMATØR 1
                                            )],
               ],
           'operator': 'all'
        }
    else:
        conditions = {}

    if CACHE and not conditions:
        hours = Path('C:/qvisten_pipeline/qa_hours.pickle').read(pickle=True)
    else:
        fm.get_hours
        hours = fm.normalize_hours(conditions, qshot_activities=False)
        if not conditions:
            Path('C:/qvisten_pipeline/qa_hours.pickle').write(hours, pickle=True)
    return users, projects, taskgroups_by_fm, hours, qs_taskworks

def sync3_qore_activities_to_taskworks():
    users, projects, taskgroups_by_fm, hours, qs_taskworks = get_stuff()
    qs_taskworks_dict = {}
    qs_taskworks_dupes = {}
    for tw in qs_taskworks:
        key = tuple([tw[k] for k in ('project_id', 'user_id', 'date', 'taskgroup_id')])
        if key in qs_taskworks_dict:
            print('dupe', tw['code'])
            if key not in qs_taskworks_dupes:
                qs_taskworks_dupes[key] = [qs_taskworks_dict[key]]
            qs_taskworks_dupes[key].append(tw)
        qs_taskworks_dict[key] = tw
    # dildodupes = qs_taskworks_dupes.values()[-222:]

    entries = []
    #i = 0
    orphaned_suckers = {}
    missing_project = []
    missing_user = []

    for row in hours: # hrs = hours[-100:]
        #key = [row[k] for k in ('project_id', 'user_id', 'date', 'taskgroup_id')]
        if row['qs_entity_type']:
            row
        if not row['hours']:# and row['date'].year == YEAR and row['date'].day in (27,28,29,30,31):
            continue

        user = users.get(row['fm_employee_id'])
        if not user:
            user = {
                'id': None,
                'shortname': 'qore user: %s' % row['fm_employee_id']
            }# NOTFOUND: medeier - (1428L, u'sequence', '', u'anim')
            missing_user.append(row)
        #if row['fm_project_id'] == 732:
        #    project = projects.get(723) # ikutoppen3 boeker
        #else:
        project = projects.get(row['fm_project_id'])
        if not project:
            if row['fm_activity_id'] in (ammefri):
                tg = ammefri[row['fm_activity_id']]

                params = {
                    'project_id':     tg.project_id,
                    'projectname':    tg.projectname,
                    'username':       user['shortname'],
                    'user_id':        user['id'],
                    'comment':        row['comment'],
                    'hours':          row['hours'],
                    'fm':             row['fm'],
                    'created_at':     row['created'],
                    'date':           row['date'],
                    'created_by_str': 'Qore',
                    'code':           tg['label'],
                    'taskgroup_id':   tg.id,
                    'name':           u'%s/%s' % (tg.label, row['fm_activity_label'])
                }
                entries.append(params)
                continue
            else:
                project = {
                    'id': None,
                    'code': 'qore project: %s' % row['fm_project_id']
                }
                missing_project.append(row)

        taskgroup = taskgroups_by_fm.get(row['fm_activity_id'])
        if not taskgroup:
            key = (row['fm_project_name'], row['fm_project_id'], row['fm_activity_label'])
            #if not any([key.startswith(x) for x in SKIP]):
            orphaned_suckers.setdefault(key, [])
            orphaned_suckers[key].append(row)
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
            'code':           u'{taskgroup[category]} - {taskgroup[label]}'.format(**locals()),
            'taskgroup_id':   taskgroup['id'],
            'name':           (u'{project[code]}\\{taskgroup[category]}\\{taskgroup[label]}'
                               u'\\{user[shortname]}\\{row[date]}').format(**locals()),

        }
        entries.append(params)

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

if __name__=='__main__':
    sync3_qore_activities_to_taskworks()