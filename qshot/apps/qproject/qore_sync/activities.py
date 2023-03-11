# coding: utf-8
from __future__ import print_function

import qshot
from qshot.api.db import execute_query
from qshot.sql.model import TaskGroup, TaskWork, Task, User
from qshot.sql import events
events.NO_EVENTS2 = True


YEAR = 2022

MAPPING = [
	# qore                 # triptex            # qshot
	['code'                , 'code'             , 'code'       ],
	['comment'             , 'kommentar'        , 'comment'    ],
	['date'                , 'DATE'             , 'date'       ],
	['day'                 , 'DAY'              , 'day'        ],
	['entity_type'         , ''                 , ''           ],
	['fm'                  , ''                 , 'fm'         ],
	[''                    , 'LINE'             , 'tt'         ],
	['fm_activity_id'      , ''                 , 'ac_id'      ],
	['fm_activity_number'  , 'aktivitet nummer' , 'ac_number'  ],

	# Arntzen Party:
	['fm_activity_label'   , 'aktivitet navn'   , 'ac_label'   ],
	['hrs_activity_label'  , 'aktivitet navn'   , 'hrs_label'  ],
	['fm_activity_name'    , 'aktivitet navn'   , 'ac_name'    ],
	['hrs_activity_name'   , 'aktivitet navn'   , 'hrs_name'   ],

	['fm_category_label'   , ''                 , 'ac_category'],
	#['fm_employee_id'      , ''                 , 'user_fm'    ],
	['fm_project_id'       , ''                 , 'fm_project_id'],
	['fm_project_name'     , 'prosjektnavn'     , 'projectname'],
	['fm_username'         , 'username'         , 'username'   ],
	['hours'               , 'HOURS'            , 'hours'      ],
	['key'                 , 'key'              , 'key'        ],
	['month'               , 'MONTH'            , 'month'      ],
	['status'              , ''                 , ''           ],
	['user_id'             , 'user_id'          , 'user_id'    ],
	['year'                , 'YEAR'             , 'year'       ],
	['fm_employee_id'      , 'user_id'          , 'user_id'    ],
	['project_id'          , 'project_id'       , 'project_id' ],
	['fm_project_id'       , ''                 , 'project_fm' ],
]

TRIPPER_PROJECTS = {
	'ga': 'ho'
}


# ------------------------------------------------------------------------------
# tripletex column names. These may change at any point without warning!
NAME          = 'aktivitet navn'
USER          = 'ansatt'
DATE          = 'dato'
HOURS         = 'timer'
COMMENT       = 'kommentar'
EMPLOYEE_ID   = 'ansattnummer'
DEFAULT_STEPS = ['anim','light','comp']
HOURS_DAY     = 7.5


##from qshot import Path

HERE = r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\entities\skattefunn\scripts'
FILENAME = 'tt2021-utf-8'

def get_qs_stuff():
	users = execute_query('SELECT * FROM User')
	projects = execute_query('SELECT * FROM Project WHERE fm IS NOT NULL')

	taskgroups = execute_query("""
SELECT IF(LENGTH(tg.category)>0, tg.category, tgdef.category_label) AS "category",
       IF(LENGTH(tg.label)>0, tg.label, tgdef.label) AS "label",
	   tg.id, tg.fm, tg.project_id, tg._nfi_number, tgdef.id AS taskgroupdefault_id
FROM taskgroup AS tg
       INNER JOIN taskgroupdefault AS tgdef ON tg.taskgroupdefault_id = tgdef.id
 WHERE tg.qshot_type NOT IN ('Sequence', 'Asset')
   AND tG.retIred=0""")

##	taskworks =

	return users, projects, taskgroups


def chunks(lst, n):
	"""Yield successive n-sized chunks from lst."""
	for i in range(0, len(lst), n):
		yield lst[i:i + n]


from qshot import Path
from qshot.sql.session import init
import qshot.apps.qclock_old.qore_readers as fm
from sqlalchemy import insert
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


def sync3_qore_activities_to_taskworks(qs_users, qs_projects, qs_taskgroups, cached=False):
	users = {x['fm']: x for x in qs_users}
	projects = {x['fm']: x for x in qs_projects}
	taskgroups_by_fm = {x['fm']: x for x in qs_taskgroups}

	taskgroups_by_shit = {}
	for tg in taskgroups_by_fm.values():
		key = (tg['project_id'], tg['_nfi_number'])
		taskgroups_by_shit.setdefault(key, [])
		taskgroups_by_shit[key].append(tg)
	multi = {k: v for k, v in taskgroups_by_shit.items() if len(v)>1}

	conditions = {
		'conditions': [
			['sheet_year', 'is', 2022],
			['sheet_month', 'is', 3],
			],
		'operator': 'all'
	}
	conditions = {}

	hours = fm.normalize_hours(conditions, qshot_activities=False)

	entries = []
	i = 0
	orphaned_suckers = {}
	missing_project = []
	missing_user = []
	for row in hours:
		if row['fm_activity_label'] in SKIP:
			continue
		if row['qs_entity_type']:
			row
		if not row['hours']:# and row['date'].year == YEAR and row['date'].day in (27,28,29,30,31):
			continue

		project = projects.get(row['fm_project_id'])
		if not project:
			project = {
				'id': None,
				'code': row['fm_project_id']
			}
			missing_project.append(row['fm_project_id'])

		user = users.get(row['fm_employee_id'])
		if not user:
			user = {
				'id': None,
				'shortname': row['fm_employee_id']
			}
			missing_user.append(row['fm_employee_id'])

		taskgroup = taskgroups_by_fm.get(row['fm_activity_id'])
		if not taskgroup:
			key = row['fm_activity_label']
			orphaned_suckers.setdefault(key, [])
			orphaned_suckers[key].append(row)
			continue

		# DELETE FROM taskwork WHERE created_by_str='qore'
		tw = TaskWork
		params = {
			tw.project_id.key:     project['id'] if project else None,
			tw.projectname.key:    project['code'] if project else None,
			tw.username.key:       user['shortname'],
			tw.user_id.key:        user['id'],
			tw.comment.key:        row['comment'],
			tw.hours.key:          row['hours'],
			tw.fm.key:             row['fm'],
			tw.created_at.key:     row['created'],
			tw.date.key:           row['date'],
			tw.created_by_str.key:  'Qore',
			#tw.code.key:          '{taskgroup[id]}/{user[id]}/{row[date]}'.format(**locals()),
			tw.code.key:           u'{taskgroup[category]} - {taskgroup[label]}'.format(**locals()),
			tw.taskgroup_id.key:   taskgroup['id'],
			tw.name.key:           (u'{project[code]}\\{taskgroup[category]}\\{taskgroup[label]}'
								    u'\\{user[shortname]}\\{row[date]}').format(**locals()),

		}
		# kardemommeby / q063.0_anim - Joachim B. (2021-06-02) False
		entries.append(params)
		i += 1

	from qshot.sql.session import get_engine

	i = 0
	for batch in chunks(entries, 1000):
		i += 1
		print('\nChunk {chunknum}, {start}-{end} of {total} rows'
			  .format(chunknum = i,
					  start = 40 * (i-1),
					  end = 40 * (i-1) + len(batch) - 1,
					  total = len(entries)))
		for basj in batch:
			print('   ' + basj['name'])

		with get_engine().connect() as conn:
			pung = conn.execute(insert(TaskWork), batch)
			##conn.commit() # sqa 2

def sync4_create_qore_activity_tasks():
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
	/*AND TaskWork.hours <> 0 # exclude records with 0 or NULL hours
	AND TaskWork.date >= '2023-01-01'
	AND TaskWork.date <  '2023-03-01'
	AND `User`.shortname = 'frode'*/
	AND TaskGroup.qshot_type not in ('Sequence', 'Asset')
	#AND TaskGroupDefault.id IN (1076, 1135, 1236, 1849)
ORDER BY TaskWork.date"""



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

##	taskdict =
##	for t in tasks:
##		print(t.project)

##	print(tasks)
	new_tasks = []
	for tw in stuff:
		key = (tw['tg.id'], tw['prj.id'], tw['usr.id'])
		if key in taskdict:
			task = taskdict[key]
		else:
			user = users.get(tw['usr.id'])
			if user:
				user = [user]
			else:
				user = []
			data = {
				'code': '%s - %s' % (tw['tg.category'], tw['tg.label']),
				'taskgroup_id': tw['tg.id'],
				'users':        user,
				'project_id':   tw['prj.id'],
				'projectname':  tw['prj.code'],
				'link_type':    'Qore',
				'status':       'fin' if tw['tg.ended'] else 'ip'
				}
			task = Task(**data)
			task.add_to_session()
			taskdict[key] = task
			tw.task = task
			new_tasks.append(task)
	Task.commit()



	from qshot.sql.session import get_engine

	i = 0
	for batch in chunks(entries, 1000):
		i += 1
		print('\nChunk {chunknum}, {start}-{end} of {total} rows'
			  .format(chunknum = i,
					  start = 40 * (i-1),
					  end = 40 * (i-1) + len(batch) - 1,
					  total = len(entries)))
		for basj in batch:
			print('   ' + basj['name'])

		with get_engine().connect() as conn:
			pung = conn.execute(insert(TaskWork), batch)

##	taskworks = TaskWork.query()\
##	                    .join(TaskGroup)\
##	                    .filter(TaskGroup.qshot_type.notin_(['Sequence', 'Asset']))
##	for tw in taskworks:
##		key = (tw.taskgroup_id, tw.project_id, tw.user_id)
##		if key in taskdict:
##			#print(key, tw, taskdict[key])
##			tw.task = taskdict[key]
##			#tw.task.link_type = 'Qore'
##	Task.commit()


if __name__=='__main__':
	users, projects, taskgroups = get_qs_stuff()
	sync3_qore_activities_to_taskworks(users, projects, taskgroups)

	users, projects, taskgroups = get_qs_stuff()
	sync4_create_qore_activity_tasks()