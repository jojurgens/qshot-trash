import qshot as _qshot
SYNC_COLUMNS = [
    # direction  qshot            ms key            label             shortlabel
    ('to_ms',    'days_adjust',  'Number2',         'Days Adjust',    'adjust'),
    ('to_ms',    'id',           'Text2',           'Task ID',        'task_id'),

    ('to_ms',    'worked',       'ActualWork',      'Actual Work',    'actual'),
    ('to_ms',    'remaining',    'RemainingWork',   'Remaining',      'remain'),
    #('to_ms',    'bid_days',    'Work',            'Actual Work',    'actual'),
    ('to_ms',    'bid/adjust',   'Work',            'Work',           'bid'),
    ('to_ms',    'bid_days',     'Text10',          'Bid Days',       'bid'),
    ('to_ms',    'days_adjust',  'Number12',        'Days Adjust',    'adjust'),
    ('to_ms',    'worked',       'Text11',          'Days Worked',    'worked'),

    ('to_ms',    'status',       'Text6',           'Status',         'status'),
    ('both',     'priority',     'Priority',        'Priority',       'prio'),
    ('both',     'usernames',    'ResourceNames',   'ResourceNames',  'user'), # QShot Name

    #('to_ms',    'asset_id',   'Text1'), # Asset-ID
    #('to_ms',    'id',         'WBS'),
    #('to_ms',    (link_code)     'Name'),
    #('to_ms',    asset_type     'Type'),
    #('to_ms',    'step',       'Step'),
]
COLUMN_MAPPING = {
    'step':      'Text4',
    'entity_id': 'Text1',
    'qs_task_id':   'Text2',
    'qs_task_code':   'Text5'
}

SYNC_COLUMNS2 = [
    # direction  name             datatype     enabled   qs key          ms key           shortlabel
    ('to_ms',    'Remaining',     'time',      True,     'remaining',    'RemainingWork', 'remain'),
    ('to_ms',    'Bid Days',      'floatstr',  True,     'bid_days',     'Text10',        'bid'   ),
    ('to_ms',    'Days Adjust',   'float',     True,     'days_adjust',  'Number12',      'adj'   ),
    ('to_ms',    'Worked',        'floatstr',  True,     'worked',       'Text11',        'wrkd'  ),
    ('to_ms',    'Status',        'str',       True,     'status',       'Text6',         'stat'  ),
    ('both',     'Priority',      'int',       True,     'priority',     'Priority',      'prio'  ),
    ('both',     'ResourceNames', 'entity',    True,     'usernames',    'ResourceNames', 'usr'   ),
    ('to_ms',    'Qs Task Id',    'int',       False,    'int1',         'Text2',         'qsId'  ),
    ('to_ms',    'Qs Task Name',  'str',       False,    'code',         'Text2',         'qsId'  ),
    #('to_ms',    'Qs Entity id',  'int',       False,    'entity_id',    'Text1',         'entId' ),
    ('to_ms',    'Step',          'str',       False,    'step',         'Text5',         'code'  ),
    ('to_qs',    'UniqueID',      'int',       False,    'id',           'UniqueID',      'msId'  ),
    ]
_headers = ('direction','name','datatype', 'enabled', 'qs_key','ms_key','shorttext')
SYNC_COLUMNS2 = [dict(zip(_headers, x)) for x in SYNC_COLUMNS2]
for x in SYNC_COLUMNS2:
	x['code'] = x['qs_key']
del(x)

##import random as _random
##NAME = [
##    ["Georg's Syncomatic",   _qshot.ROOT_PACKAGE+'/splashscreens/georg/georg_syncomatic.jpg'],
##    ["GeorgSync",            _qshot.ROOT_PACKAGE+'/splashscreens/georg/georgsync.jpg'],
##    ["Georg's Happy Helper", _qshot.ROOT_PACKAGE+'/splashscreens/georg/georgs_happy_helper.jpg'],
##    ["Georg's Scientific Management System", _qshot.ROOT_PACKAGE+'/splashscreens/georg/georg_scientific.jpg'],
##    ["Georgs Magiske Medisin", _qshot.ROOT_PACKAGE+'/splashscreens/georg/georgs_magiske_medisin.jpg'],
##][_random.randint(0,4)]
NAME = ["Georg's Happy Helper", _qshot.ROOT_PACKAGE+'/splashscreens/georg/georgs_happy_helper.jpg']
def map_column_names(direction, columns):
	ms_to_qs = dict((x[1],x[3]) for x in SYNC_COLUMNS)
	qs_to_ms = dict((x[2],x[1]) for x in SYNC_COLUMNS) # hmmm, column names or display names?

	if direction in ('sync_to_project', 'to_ms'):
		return [ms_to_qs.get(x, x) for x in columns]
	elif direction in ('sync_to_qshot', 'to_qs'):
		return [qs_to_ms.get(x, x) for x in columns]
	else:
		raise _qshot.ArgumentError("Unknown sync direction: '%s'" % direction)


SEPARATE_APP = True
SEPARATE_MS = False

SKIP_INACTIVE = True
SKIP_IF_QS_EMPTY = False
SKIP_IF_MS_EMPTY = False

VERBOSITY = 1
SAVEPOINTS = r'S:\pipeline\qscripts\savepoints'
HISTORY_TAB = True
TASK_TAB = True
SHOW_QUESTIONS = not _qshot.DEV

import os as _os
_splashscreen = _os.path.dirname(__file__) + '/resources/splashscreen.jpg'

### Path(Path(__file__).parent, 'piss.pcl').write(changes, pickle=True)
##def cache(func):
##	def wrapper(*args, **kw):
##		if USE_CACHE:
##			from _qshot import Path
##			class_functionName = args[0].__class__.__name__ + '-' + func.func_name
##			cache = Path(Path(__file__).parent, 'ms_project_cache/%s.pcl')
##			if cache.exists():
##				data = cache.read(pickle=True)
##				return data
##		# Either execute the function because caching is off, or becase no cache exists yet
##		res = func(*args, **kw)
##		if USE_CACHE:
##			cache.write(res, pickle=True)
##		return res
##	return wrapper
##
##def _save_cache(name, data):
##	from _qshot import Path
##	cache = Path(Path(__file__).parent, 'ms_project_cache/%s.pcl' % name)
##	cache.write(data, pickle=True)
##	reread = cache.read(pickle=True)
##	return cache
##
##def _read_cache(name):
##	from _qshot import Path
##	cache = Path(Path(__file__).parent, 'ms_project_cache/%s.pcl' % name)
##	if cache.exists():
##		data = cache.read(pickle=True)
##		return data
##	return False
