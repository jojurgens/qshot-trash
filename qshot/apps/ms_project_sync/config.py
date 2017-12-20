import qshot as _qshot

SEPARATE_APP = True
SYNC = 3
SKIP_INACTIVE = True
SKIP_IF_QS_EMPTY = False
SKIP_IF_MS_EMPTY = False

VERBOSITY = 2
HISTORY_TAB = True
TASK_TAB = True
SHOW_QUESTIONS = not _qshot.DEV

class MsError(Exception):
	pass

class _ResolveError:
	res_display_ms = '<ResolveError>'
	res_display_qs = '<ResolveError>'

RESOLVE_ERROR = _ResolveError()

COLUMNS = [
    # direction  name             datatype     enabled   qs key          ms key           shortlabel
    #('to_ms',    'Remaining',     'time',      True,     'remaining',    'RemainingWork', 'remain'),
    ('to_ms',    'Bid Days',      'floatstr',  True,     'bid_days',     'Text10',        'bid'   ),
    ('to_ms',    'Days Adjust',   'float',     True,     'days_adjust',  'Number12',      'adj'   ),
    ('to_ms',    'Worked',        'floatstr',  True,     'worked',       'Text11',        'wrkd'  ),
    ('to_ms',    'Status',        'str',       True,     'status',       'Text6',         'stat'  ),
    ('both',     'Priority',      'int',       True,     'priority',     'Priority',      'prio'  ),
    ('both',     'ResourceNames', 'entity',    True,     'usernames',    'ResourceNames', 'usr'   ),
    ('to_qs',    'UniqueID',      'int',       False,    'int1',         'UniqueID',      'msId'  ),

    # Not syncable columns; should be set when creating MsTask or fixed manually
    # these entries are only needed for column maping when creating new MsTasks
    ('to_ms',   'Name',          'str',       False,    'entity_code',  'Name',     ''),
    ('none',    'Asset/Shot ID', 'int',       False,    'entity_id',    'Text1',    ''),
    ('none',    'Qs Task Id',    'int',       False,    'id',           'Text2',    ''),
    ('none',    'Qs Task Name',  'str',       False,    'code',         'Text5',    ''),
    ('none',    'Step',          'str',       False,    'step',         'Text4',    ''),
    ('none',    'Asset Type',    'str',       False,    'type',         'Text3',    ''),
    ('none',    'Account',       'int',       False,    'account',      'Number4',  ''),
]
	#('to_ms',    'Qs Entity id',  'int',       False,    'entity_id',    'Text1',         'entId' ),

_headers = ('direction','name','datatype', 'enabled', 'qs_key','ms_key','shorttext')
COLUMNS = [dict(zip(_headers, x)) for x in COLUMNS]
for x in COLUMNS:
	x['code'] = x['qs_key']
del(x)


def ms_colname(name, ms_only=False, qs_only=False):
	# todo: Support lowercase?
	for col in COLUMNS:
		if name == col['name']:
			return col['ms_key']
	if ms_only:
		raise MsError("Could not resolve column name: '%s'" % name)
	for col in COLUMNS:
		if name == col['ms_key']:
			return col['ms_key']
	for col in COLUMNS:
		if name == col['qs_key']:
			return col['ms_key']
	raise MsError("Could not resolve column name: '%s'" % name)