import qshot
SYNC_COLUMNS = [
    # direction  qshot         ms key         label    shortlabel
    #('both',     'bid_days',   'Number1',      'Bid Days',      'bid'),
    ('both',     'days_adjust','Number2',      'Days Adjust',   'adjust'),

    ('to_ms',    'worked',     'ActualWork',   'Actual Work',   'actual'),
    ('to_ms',    'remaining',  'RemainingWork','Remaining',     'remain'),
    #('to_ms',    'bid_days',   'Work',         'Actual Work',   'actual'),
    ('to_ms',    'bid/adjust',   'Work',        'Work',   'bid'),

    ('to_ms',    'status',     'Text6',        'Status',        'status'),
    ('both',     'priority',   'Priority',     'Priority',      'prio'),
    ('to_ms',    'usernames',  'ResourceNames',  'ResourceNames', 'user'), # qShot Name

    #('to_ms',    'asset_id',   'Text1'), # Asset-ID
    #('to_ms',    'id',         'WBS'),
    #('to_ms',    (link_code)     'Name'),
    #('to_ms',    asset_type     'Type'),
    #('to_ms',    'step',       'Step'),
]
SKIP_EMPTY = True

VERBOSITY = 1
SKIP_INACTIVE = True
SAVEPOINTS = r'S:\pipeline\qscripts\savepoints'
HISTORY_TAB = False
SHOW_QUESTIONS = not qshot.DEV

def cache(func):
	def wrapper(*args, **kw):
		class_functionName = args[0].__class__.__name__ + '.' + func.func_name
		res = func(*args, **kw)
		return res
	return wrapper