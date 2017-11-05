import qshot as _qshot

SEPARATE_APP = True
SYNC = 1
SKIP_INACTIVE = True
SKIP_IF_QS_EMPTY = False
SKIP_IF_MS_EMPTY = False

VERBOSITY = 3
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
    ('to_ms',    'Remaining',     'time',      True,     'remaining',    'RemainingWork', 'remain'),
    ('to_ms',    'Bid Days',      'floatstr',  True,     'bid_days',     'Text10',        'bid'   ),
    ('to_ms',    'Days Adjust',   'float',     True,     'days_adjust',  'Number12',      'adj'   ),
    ('to_ms',    'Worked',        'floatstr',  True,     'worked',       'Text11',        'wrkd'  ),
    ('to_ms',    'Status',        'str',       True,     'status',       'Text6',         'stat'  ),
    ('both',     'Priority',      'int',       True,     'priority',     'Priority',      'prio'  ),
    ('both',     'ResourceNames', 'entity',    True,     'usernames',    'ResourceNames', 'usr'   ),
    ('to_ms',    'Qs Task Id',    'int',       False,    'id',           'Text2',         'qsId'  ),
    ('to_ms',    'Qs Task Name',  'str',       False,    'code',         'Text5',         'qsId'  ),
    ('to_ms',    'Step',          'str',       False,    'step',         'Text4',         'code'  ),
    ('to_ms',    'Asset Type',    'str',       False,    'type',         'Text3',         'code'  ),
    ('to_qs',    'UniqueID',      'int',       False,    'int1',         'UniqueID',      'msId'  ),
    ('to_ms',    'Account',       'int',       False,    'account',      'Number4',       'acc'  ),
    ]
    #('to_ms',    'Qs Entity id',  'int',       False,    'entity_id',    'Text1',         'entId' ),

_headers = ('direction','name','datatype', 'enabled', 'qs_key','ms_key','shorttext')
COLUMNS = [dict(zip(_headers, x)) for x in COLUMNS]
for x in COLUMNS:
	x['code'] = x['qs_key']
del(x)


def colname(name, ms_only=True):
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
			return col['qs_key']
	raise MsError("Could not resolve column name: '%s'" % name)