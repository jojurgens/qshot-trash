import qshot as _qshot
### Which order to sync magic columns. This uses the Ms column names
##MAGIC_SYNC = [
##    'ResourceNames',
##    'Duration',
##    'Remaining',
##    'ResourceNames'
##]

# Qshot/MsProject column names and sync direction
COLUMNS = [
    # direction  name             datatype     enabled   qs key          ms key           shortlabel
    ('to_ms',    'Duration',      'time',      True,     'remaining',    'Duration',      'dur',    {'magic': True}),
    ('to_ms',    'Days Remaining','floatstr',  True,     'remaining',    'Text13',        'drm2',   {'gui': False}),
    ('to_ms',    'Remaining',     'time',      True,     'remaining',    'RemainingWork', 'drm',    {'magic': True}),
    ('to_ms',    'Bid Days',      'floatstr',  True,     'bid_days',     'Text10',        'bid',    {}),
    ('to_ms',    'Days Adjust',   'float',     True,     'days_adjust',  'Number12',      'adj',    {}),
    ('to_ms',    'Worked',        'floatstr',  True,     'worked',       'Text11',        'wrkd',   {}),
    ('to_ms',    'Status',        'str',       True,     'status',       'Text6',         'stat',   {}),
    ('both',     'Priority',      'int',       True,     'priority',     'Priority',      'prio',   {}),
    ('both',     'ResourceNames', 'entity',    True,     'usernames',    'ResourceNames', 'usr',    {'magic': True}),
    ##('to_qs',    'UniqueID',      'int',       False,    'int1',         'UniqueID',      'unqId',  {}),

    # Not syncable columns; should be set when creating MsTask or fixed manually
    # these entries are only needed for column maping when creating new MsTasks
    ('none',   'Name',          'str',       False,    'entity_code',  'Name',            'nam',    {'gui': False}),
    ('none',   'Asset/Shot ID', 'int',       False,    'entity_id',    'Text1',          'entId',  {'gui': False}),
    ('none',   'Qs Task Id',    'int',       False,    'id',           'Text2',          'qsId',   {'gui': False}),
    ('none',   'Qs Task Name',  'str',       False,    'code',         'Text5',          'code',   {'gui': False}),
    ('none',   'Step',          'str',       False,    'step',         'Text4',          'stp',    {'gui': False}),
    ('none',   'Asset Type',    'str',       False,    'type',         'Text3',          'typ',    {'gui': False}),
    ('none',   'Account',       'int',       False,    'account',      'Number4',        'acc',    {'gui': False}),
]
	#('to_ms',    'Qs Entity id',  'int',       False,    'entity_id',    'Text1',         'entId' ),

_headers = ('direction','name','datatype', 'enabled', 'qs_key', 'ms_key', 'shorttext', 'config')
COLUMNS = [dict(zip(_headers, x)) for x in COLUMNS]
MAGIC_COLUMNS = ['ResourceNames', 'Duration', 'RemainingWork', 'ResourceNames'] # deprecate
for x in COLUMNS:
	x['code'] = x['qs_key']
del(x)


# Various internal settings
SEPARATE_APP = True
SKIP_INACTIVE = True
SKIP_IF_QS_EMPTY = False
SKIP_IF_MS_EMPTY = False
SET_USERNAME = False

DEBUG = _qshot.USERNAME=='jo'
SHOW_QUESTIONS = _qshot.USERNAME!='jo'
VERBOSITY = 2
HISTORY_TAB = True
TASK_TAB = True

class MsError(Exception):
	pass

class _ResolveError:
	res_display_ms = '<ResolveError>'
	res_display_qs = '<ResolveError>'

RESOLVE_ERROR = _ResolveError()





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