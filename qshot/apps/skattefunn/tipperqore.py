##ENCODING = 'cp1252'

import sys
import sys
##reload(sys)
##sys.setdefaultencoding('UTF8')

import csv
from datetime import datetime
##from qshot import Path

"""
CHANGE THE FOLLOWING IF TRIPLETEX CSV FORMAT CHANGES, AND HOPE FOR THE BEST
(this tells Python how to interpret the csv text)
Please read https://docs.python.org/2/library/csv.html#csv-fmt-params
"""
csv.register_dialect('i_hate_this_shit', delimiter=';', quotechar='"')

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

HERE = r'C:/qvisten_pipeline/QSHOT_DEPLOY-DEV/qshot-master/qshot/apps/_skattefunn'

##def get_tt_py3():
##	import json
##	with open(HERE+"/tt2020.json", 'r') as f:
##		data = json.load(f)
##
##	with open(HERE+"/tt2020.csv",'r') as f:
##		reader = csv.reader(f, dialect='i_hate_this_shit')
##		raw_rows = [row for row in reader]
##		headers = [x.lower() for x in raw_rows[0]]
##		rows = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]
##
##	#import pickle
##	with open(HERE+"/tt2020.json", 'w') as f:
##		import json
##		json.dump(rows, f)
##
##	filename = HERE+"/tt2020.csv"
##	csv.reader(f, dialect='i_hate_this_shit')
##
##	lines = []
##	import codecs
##	with codecs.open(filename, "r", encoding="cp1252") as f:
##		for line in f.readlines():
##			lines.append(unicode(line))#.encode("utf-8"))

def get_tt():
	import json
	with open(HERE+"/tt2020.json", 'r') as f:
		rows = json.load(f)

	print('Read %i tt rows' % len(rows))

	# Some further massaging of Tripletex data...
	for i, row in enumerate(rows):
		dateobj = datetime.strptime(row['dato'], '%Y-%m-%d')
		row.update({
			'LINE':  i+1,
			'DATE':  dateobj.date(),
			'YEAR':  dateobj.year,
			'MONTH': dateobj.month,
			'DAY':   dateobj.day,
			'KEY':   'tt-%i' % (i+1),
			'HOURS': float(row['timer'].replace(',', '.'))
		})
	return rows

def get_qore(cached=False):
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
		import qshot.apps.fmsync.filemaker as fm
		hours = fm.normalize_hours(qshot_activities=True)
		hrs = [hr for hr in hours if hr['hours'] and hr['date'].year == 2021]
		cachefile.write(hrs, pickle=True)

		for x in hrs:
			if 'pipeline' in x['fm_activity_label'].lower():
				print('{fm_activity_label} -  {fm_category_label}'.format(**x))


		return hrs


MAPPING = [
	# qore                 # triptex            # qshot
	['code'                , ''                 , 'code'       ],
	['comment'             , 'kommentar'        , 'comment'    ],
	['date'                , 'DATE'             , 'date'       ],
	['day'                 , 'DAY'              , 'day'        ],
	['entity_type'         , ''                 , ''           ],
	['fm'                  , ''                 , 'fm'         ],
	[''                    , 'LINE'             , 'tt'         ],
	['fm_activity_ended'   , ''                 , ''           ],
	['fm_activity_number'  , 'aktivitet nummer' , 'ac_number'  ],
	['fm_activity_label'   , 'aktivitet navn'   , 'ac_label'   ],
	['fm_category_label'   , ''                 , ''           ],
	['fm_employee_id'      , ''                 , ''           ],
	['fm_project_id'       , ''                 , ''           ],
	['fm_project_name'     , 'prosjektnavn'     , 'projectname'],
	['fm_username'         , 'ansatt'           , 'username'   ],
	['hours'               , 'HOURS'            , 'hours'      ],
	['key'                 , ''                 , 'key'        ],
	['month'               , 'MONTH'            , 'month'      ],
	['status'              , ''                 , ''           ],
	['user_id'             , ''                 , ''           ],
	['year'                , 'YEAR'             , 'year'       ],
]

def merge_hours(tipper, gore):
	map_tt = []
	map_qq = []
	for entry in tipper:
		row = {}
		for qq, tt, qs in MAPPING:
			if tt and qs:
				row[qs] = entry[tt]
		map_tt.append(row)

	for entry in gore:
		row = {}
		for qq, tt, qs in MAPPING:
			if qq and qs:
				row[qs] = entry[qq]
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
		if i % 199:
			print(i)
			record.commit()
	record.commit()


if __name__=='__main__':
	tipper = get_tt()
	gore = get_qore()
	hours = merge_hours(tipper, [])

	insert(hours)

"""
SELECT COUNT(id), ac_label FROM Skattefunn WHERE retired=0 GROUP BY ac_label

UPDATE Skattefunn SET retired=1 WHERE ac_label LIKE 'SEQ:%' OR ac_label LIKE 'CHAR:%' OR ac_label LIKE 'SET:%' OR ac_label LIKE 'PROP:%'
UPDATE Skattefunn SET retired=1 WHERE ac_label IN ('PRODUSENT', 'PROSJEKTLEDER/LINE PRODUCER', 'REGISSØR', 'PRE-PROD: DESIGN')
UPDATE Skattefunn SET retired=1 WHERE ac_label IN ('ANIMATION SUPERVISOR', 'MØTER - DAILIES/WEEKLIES', 'PRE-PROD: STORYBOARD/ANIMATIC', 'Personalmøte',
    'PRE-PROD: PRODUKSJONSLEDER', 'PRE-PROD: PRODUSKJONSDESIGNER', 'PRE-PROD: PROSJEKTLEDER/LINE PRODUCER', 'UTVIKLING: DESIGN', 'PRODUKSJONSLEDER',
'Service (med kommentar)', 'MANUSKRIPT', 'PRE-PROD: ANIMASJONREGI', 'Design')

SELECT SUM(hours) FROM Skattefunn WHERE ac_label LIKE '%pipeline%'

"""