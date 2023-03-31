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
import qclock_old.qore_readers as fm
from qshot.apps.qproject.qore_sync.qore_sync_hell.kill_me import chunks


ERRORS = []

SKIP = [
	'1 Egen sykdom (egenmelding) (hele dager)',
	'10 Ikke godkjent fravær (trekk i lønn)',
	'11 Off Work (freelancer)',
	'2 Egen sykdom (sykemelding)',
	'3 Sykt barn',
	'4 Ferie (Permanent employees only)',
	'5 Ferie (Freelancers)',
	'6 Godkjent avspasering (hele dager)',
	'7 Godkjent permisjon (uten lønn)',
	'8 Godkjent permisjon m/lønn',
	'9 Ammefri',
	'Egenreklame (med kommentar)',
	'Eva\r\rAdministrasjon',
	'Fagsjef',
	'Forhåndsgodkjent av studio man. (m kommentar)',
	'Personalmøte',
	'Produsentforeningen',
	'Service (med kommentar)',
	'Tillitsvalgt',
	'plakat til bil'
 ]

ammefri = TaskGroup.find(TaskGroup.projectname=='qclock_hack2')#=='Ferie, syk, etc')
ammefri = {tg.fm: tg for tg in ammefri}

##fuckyeah = {
##    '1 Egen sykdom (egenmelding) (hele dager)' : ammefri['sykdom_egenmelding'],
##	'10 Ikke godkjent fravær (trekk i lønn)'   : ammefri['ikke_godkjent_fravaer'],
##	'11 Off Work (freelancer)'                 : ammefri['off_work_freelancer'],
##	'2 Egen sykdom (sykemelding)'              : ammefri['egen_sykdom'],
##	'3 Sykt barn'                              : ammefri['sykdom_sykemelding'],
##	'4 Ferie (Permanent employees only)'       : ammefri['ferie_employees'],
##	'5 Ferie (Freelancers)'                    : ammefri['ferie_freelancers'],
##	'6 Godkjent avspasering (hele dager)'      : ammefri['avspasering'],
##	'7 Godkjent permisjon (uten lønn)'         : ammefri['permisjon_u_loenn'],
##	'8 Godkjent permisjon m/lønn'              : ammefri['permisjon_m_loenn'],
##	'9 Ammefri'                                : ammefri['ammefri'],
##
##
##}
from qshot import Path
CACHE = True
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
        ON tg.taskgroupdefault_id = tgdef.id""")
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

    conditions = {}
    #conditions = {
    #   'conditions': [
    #       ['sheet_activity_id', 'is', 1],
    #       ],
    #   'operator': 'all'
    #}

    if CACHE:
        hours = Path('C:/qvisten_pipeline/qa_hours.pickle').read(pickle=True)
    else:
        hours = fm.normalize_hours(conditions, qshot_activities=False)
        Path('C:/qvisten_pipeline/qa_hours.pickle').write(hours, pickle=True)
    return users, projects, taskgroups_by_fm, hours, qs_taskworks
BALLELAIKA = []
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
            }
            missing_user.append(row)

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
                    #'code':          u'{taskgroup[id]}/{user[id]}/{row[date]}'.format(**locals()),
                    'code':           tg['label'],
                    'taskgroup_id':   tg.id,
                    'name':           u'%s/%s' % (tg.label, row['fm_activity_label'])
                }
                BALLELAIKA.append(params)
                #entries.append(params)
                #i += 1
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
        #'Eva\r\rAdministrasjon'
        # DELETE FROM taskwork WHERE created_by_str='qore'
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
            #'code':          u'{taskgroup[id]}/{user[id]}/{row[date]}'.format(**locals()),
            'code':           u'{taskgroup[category]} - {taskgroup[label]}'.format(**locals()),
            'taskgroup_id':   taskgroup['id'],
            'name':           (u'{project[code]}\\{taskgroup[category]}\\{taskgroup[label]}'
                               u'\\{user[shortname]}\\{row[date]}').format(**locals()),

        }
        #entries.append(params)
        #i += 1
        #print('{row[fm_activity_label]} / {taskgroup[label]}'.format(**locals()))

    i = 0
    batch_size = 1000
    for batch in chunks(entries, batch_size):
        i += 1
        print('\nChunk {chunknum}, {start}-{end} of {total} rows'
              .format(chunknum = i,
                      start = batch_size * (i-1),
                      end = batch_size * (i-1) + len(batch) - 1,
                      total = len(entries)))
        #for basj in batch:
        #    print('   ' + basj['name'])

        with get_engine().connect() as conn:
            conn.execute(insert(TaskWork), batch)
    conn

if __name__=='__main__':
    sync3_qore_activities_to_taskworks()


# ORHPAN SUCKERS
"""
[(u'Administrasjon Q', 269, u'Eva\r\rAdministrasjon'),
 (u'Paradox - 360 opptak', 767, u'ANDRE KOSTNADER'),
 (u'Pitch Reklame', 383, u'plakat til bil'),
 (u'Rottefangeren utv', 421, u'PUPPET WORKSHOP'),
 (u'Meta Valen - Galleri Valen', 768, u'PRODUSENT'),
 (u'Rottefangeren utv', 421, u'ASSET RnD'),
 (u'Spermageddon', 395, u'MEETINGS'),
 (u'Rottefangeren utv', 421, u'RIG RnD'),
 (u'Kapt. Sabeltann - Grevinnens Trolldom', 644, u'KONSULENTER'),
 (u'Rights & Brands - Aukrust', 775, u'PRODUKSJONSLEDER'),
 (u'Lollo & Bernie Company - Sov s\xe5 godt', 771, u'PRODUKSJONSLEDER'),
 (u'Bukkene Bruse', 275, u'WRANGLING'),
 (u'We Are Learning - 7 Karakterer', 778, u'PRODUKSJONSLEDER'),
 (u'Mocap', 772, u'UTVIKLING: LINE PROD'),
 (u'Fl\xe5klypa - Jorda Rundt p\xe5 8 dager', 461, u'UTVIKLING: LINE PROD')]
 """