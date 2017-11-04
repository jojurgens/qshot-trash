import qshot as _qshot

SEPARATE_APP = True
SEPARATE_MS = False
REALLY_REFACTOR_THIS = False

SKIP_INACTIVE = True
SKIP_IF_QS_EMPTY = False
SKIP_IF_MS_EMPTY = False

VERBOSITY = 1
HISTORY_TAB = True
TASK_TAB = True
SHOW_QUESTIONS = not _qshot.DEV

COLUMNS = [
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
COLUMNS = [dict(zip(_headers, x)) for x in COLUMNS]
for x in COLUMNS:
	x['code'] = x['qs_key']
del(x)