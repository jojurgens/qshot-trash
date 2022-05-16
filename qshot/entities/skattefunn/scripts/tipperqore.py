# coding: utf-8
import sys
import csv
from datetime import datetime
import qshot

"""
SELECT  empl.shortname    AS `EMPL.name`,
       hr.project_name   AS `HRS.project_name`,
       hr.project_name   AS `HRS.project_name`,
       ac.Name           AS `ACT.name`,
       hr.activity_name  AS `HRS.activity_name`,
       ac.label          AS `ACT.label`,
       hr.activity_label AS `HRS.activity_label`,
       ac.number         AS `ACT.number`,
       ac.category_label AS `ACT.category_label`,
       ac.qs_entity_type AS `ACT.qs_entity_type`,
       ac.qs_asset_type  AS `ACT.qs_asset_type`,
       ac.qs_step        AS `ACT.qs_step`,
       empl.shortname    AS `EMPL.name`
FROM `qa_hours` AS hr
    LEFT JOIN `qa_employees_safe` AS empl ON  empl.id = hr.sheet_employee_id
    LEFT JOIN `qa_activities`     AS ac   ON  ac.id = hr.sheet_activity_id
WHERE hr.activity_label != hr.activity_name
 """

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

def get_tt_py3():
	csv.register_dialect('i_hate_this_shit', delimiter=';', quotechar='"')
	import json

	with open(HERE+'/tt2021.csv','r') as f:
		reader = csv.reader(f, dialect='i_hate_this_shit')
		raw_rows = [row for row in reader]
		headers = [x.lower() for x in raw_rows[0]]
		rows = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]

	with open('%s/%s.json' % (HERE, FILENAME), 'w') as f:
		import json
		json.dump(rows, f)

def get_qs_stuff():
	from qshot.api import execute_query
	users = execute_query('SELECT * FROM User')
	projects = execute_query('SELECT * FROM Project WHERE fm IS NOT NULL')
	return users, projects


def get_tt(qs_users, qs_projects):
	users = {usr['employee_id']: usr for usr in qs_users}
	projectnames = {x['name'].lower(): x for x in qs_projects}

	import json
	with open('%s/%s.json' % (HERE, FILENAME), 'r') as f:
		rows = json.load(f)

	print('Read %i tt rows' % len(rows))

	# Some further massaging of Tripletex data...
	for i, row in enumerate(rows):
		row['ORIGINAL'] = row.copy()
		dateobj = datetime.strptime(row['dato'], '%Y-%m-%d')
		row.update({
			'LINE':  i+1,
			'DATE':  dateobj.date(),
			'YEAR':  dateobj.year,
			'MONTH': dateobj.month,
			'DAY':   dateobj.day,
			'KEY':   'tt-%i' % (i+1),
			'HOURS': float(row['timer'].replace(',', '.')),
		})
		row['code'] = (u'{DATE} - {prosjektnavn} - '
					   u'{ansatt} - {aktivitet navn}'
					   .format(user = row['ansatt'].split(' ')[0], **row))
		row['key'] = 't-%i' % row['LINE']

		project = projectnames.get(row['prosjektnavn'].lower())
		if project:
			row['project_id'] = project['id']
			row['prosjektnavn'] = project['name']

		if row['ansattnummer']:
			usr = users.get(int(row['ansattnummer']))
			if usr:
				row['username'] = usr['shortname']
				row['user_id'] = usr['id']
				row['user_fm'] = usr['fm']
			else:
				usr
	return rows


def get_qore(qs_users, qs_projects, cached=False):
	users = {x['fm']: x for x in qs_users}
	projects = {x['fm']: x for x in qs_projects}

	from qshot import Path
	cachefile = Path(HERE+'/qore.pickle')
	if cached:
		if not cachefile.exists():
			cached = False
		else:
			return cachefile.read(pickle=True)
	else:
		# Fetch Qore data and normalize so that we get one day per entry,
		# instead of Sam and Aanerud's retarded schema
		if qshot.__version__.startswith('3.6'):
			import qshot.apps.fmsync.filemaker as fm
		else:
			import qshot.apps.qclock_old.qore_readers as fm

		hours = fm.normalize_hours(qshot_activities=True)
		hrs = []
		for row in hours:
			if row['hours'] and row['date'].year == 2021:
				row['ORIGINAL'] = row.copy()

				row['code'] = (u'{date} - {fm_project_name} - '
							   u'{fm_username} - {fm_activity_label}'
							   .format(**row))

				if row['fm_employee_id']:
					usr = users.get(int(row['fm_employee_id']))
					if usr:
						row['fm_username'] = usr['shortname']
						row['user_id'] = usr['id']
						if row['fm_employee_id'] != usr['fm']:
							row
						row['user_fm'] = usr['fm']
					#else:
					#	row['fm_username'] = row['fm_username']

				if row['fm_project_id']:
					prj = projects.get(int(row['fm_project_id']))
					if prj:
						#print(row['fm_project_name'], prj['name'])
						row['fm_project_name'] = prj['name']
						row['project_id']  = prj['id']
						#row['project_fm']  = prj['fm']
				row['key'] = 'q-%i/%i' % (row['fm'], row['day'])
				hrs.append(row)

		cachefile.write(hrs, pickle=True)
		return hrs

def merge_hours(tipper, gore):
	map_tt = []
	map_qq = []
	for entry in tipper:
		row = {}
		for qq, tt, qs in MAPPING:
			if tt and qs:
				#print(tt, qs)
				row[qs] = entry.get(tt)
		map_tt.append(row)

	for entry in gore:
		row = {}
		for qq, tt, qs in MAPPING:
			if qq and qs:
				#print(qq, qs)
				row[qs] = entry.get(qq)
		map_qq.append(row)
	merged = map_tt + map_qq
	for row in merged:
		row['ac_number'] = row['ac_number'] or None
	return merged

def insert(data):
	import qshot.sql.events
	qshot.sql.events.NO_EVENTS2 = True
	from qshot.sql.model import Skattefunn
	for i, row in enumerate(data):
		record = Skattefunn(**row)
		record.add_to_session()
		if i % 2000:
			print('Commit %i of %i' % (i+1, len(data)))
			record.commit()
	record.commit()


if __name__=='__main__':
	if sys.version_info.major==3:
		get_tt_py3()
	else:
		users, projects = get_qs_stuff()
		tipper = get_tt(users, projects)
		gore = get_qore(users, projects)
		hours = merge_hours(tipper, gore)
		insert(hours)
	print('Done')

"""
SELECT COUNT(id), ac_label FROM Skattefunn WHERE retired=0 GROUP BY ac_label

UPDATE Skattefunn SET ignore=1 WHERE ac_label LIKE 'SEQ:%' OR ac_label LIKE 'CHAR:%' OR ac_label LIKE 'SET:%' OR ac_label LIKE 'PROP:%'
UPDATE Skattefunn SET ignore=1 WHERE ac_label IN ('PRODUSENT', 'PROSJEKTLEDER/LINE PRODUCER', 'REGISSØR', 'PRE-PROD: DESIGN')
UPDATE Skattefunn SET ignore=1 WHERE ac_label IN ('ANIMATION SUPERVISOR', 'MØTER - DAILIES/WEEKLIES', 'PRE-PROD: STORYBOARD/ANIMATIC', 'Personalmøte',
    'PRE-PROD: PRODUKSJONSLEDER', 'PRE-PROD: PRODUSKJONSDESIGNER', 'PRE-PROD: PROSJEKTLEDER/LINE PRODUCER', 'UTVIKLING: DESIGN', 'PRODUKSJONSLEDER',
'Service (med kommentar)', 'MANUSKRIPT', 'PRE-PROD: ANIMASJONREGI', 'Design')

SELECT SUM(hours) FROM Skattefunn WHERE ac_label LIKE '%pipeline%'

"""