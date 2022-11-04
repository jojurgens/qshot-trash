import qshot as _qshot
### Which order to sync magic columns. This uses the Ms column names
##MAGIC_SYNC = [
##    'ResourceNames',
##    'Duration',
##    'Remaining',
##    'ResourceNames'
##]

class _Constants:
	DURATION       = 'Duration'
	REMAINING_WORK = 'RemainingWork'
	RESOURCE_NAMES = 'ResourceNames'
CONSTANTS = _Constants()

# Qshot/MsProject column names and sync direction
COLUMNS = [
    # direction  name               datatype     enabled   qs key          ms key             shortlabel
    ('to_ms',    'Duration',        'time',      True,     'remaining',    'Duration',        'dur',    {'magic': True}),
    ('to_ms',    'Remaining',       'time',      True,     'remaining',    'RemainingWork',   'drm',    {'magic': True}),
    ('both',     'ResourceNames',   'entity',    True,     'usernames',    'ResourceNames',   'usr',    {'magic': True}),
    ('none',     'Priority',        'int',       False,     'priority',     'Priority',        'prio',   {}),

    ('to_ms',    'Days Remaining',   'floatstr',  True,     'remaining',    'Number13',        'drm2',   {'gui': False}),
    ('to_ms',    'qs Bid Days',      'floatstr',  True,     'bid_days',     'Number10',        'bid',    {}),
    ('to_ms',    'qs Days Adjust',   'float',     True,     'days_adjust',  'Number11',        'adj',    {}),
    ('to_ms',    'qs Days Worked',   'floatstr',  True,     'worked',       'Number12',        'wrkd',   {}),
    ('to_ms',    'qs Days Remaining','floatstr',  True,     'remaining',    'Number13',        'rmn',   {}),
    ('to_ms',    'qs Status',         'str',      True,     'status',       'Text5',           'stat',   {}),
    ##('to_qs',    'UniqueID',       'int',       False,    'int1',         'UniqueID',        'unqId',  {}),

    # Not syncable columns; should  be set when creating MsTask or fixed manually
    # these entries are only needed  for column maping when creating new MsTasks
    ('none',   'Name',              'str',       False,    'code',         'Name',            'nam',    {'gui': False}),
    ('none',   'qs Entity id',      'int',       False,    'entity_id',    'Number1',         'entId',  {'gui': False}),
    ('none',   'qs Task id',        'int',       False,    'id',           'Number2',         'qsId',   {'gui': False}),
    ('none',   'qs Ent Type',       'str',       False,    'type',         'Text1',           'typ',    {'gui': False}),
    ('none',   'qs Name',           'str',       False,    'entity',       'Text2',           'code',   {'gui': False}),
    ('none',   'qs Step',           'str',       False,    'step',         'Text3',           'stp',    {'gui': False}),
    ('none',   'qs Asset Type',     'str',       False,    'type',         'Text4',           'typ',    {'gui': False}),
    ('none',   'Account',           'int',       False,    'account',      'Number4',         'acc',    {'gui': False}),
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
SKIP_INACTIVE = False
SKIP_IF_QS_EMPTY = False
SKIP_IF_MS_EMPTY = False
SET_USERNAME = False

DEBUG = _qshot.USERNAME=='jo'
SHOW_QUESTIONS = _qshot.USERNAME!='jo'
VERBOSITY = 2
HISTORY_TAB = True
TASK_TAB = True

# sync.py settings
SYNC_DURATION = True
RESET_DURATION = True
SET_RESOURCENAMES_TWICE = True
IGNORE_NEGATIVE_REMAINING = True
HOURS_PER_DAY = 7.5 # dbconfig
ROUND_DIGITS = 2
DOT = ','
APP_PREFS = False # filthy test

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