import qshot.api as api
import msproject
from config import colname

STEPS = {
    'design':   {'account': 211310, 'weight': 1000},
    'model':    {'account': 434272, 'weight': 1030},
    'texture':  {'account': 434273, 'weight': 1050},
    'look':     {'account': 434273, 'weight': 1070},
    'fur':      {'account': 434265, 'weight': 1090},
    'shapes':   {'account': 434265, 'weight': 1120},
    'rig':      {'account': 434274, 'weight': 1140},
    'setdress': {'account': 434265, 'weight': 1170}}

def create_task(qstask):
	ass = t.asset
	usr = t.users
	usernames = []
	for usr in t._users:
		usernames.append(usr.ms_project_name or '<%s>' % usr.shortname)
	usernames = ';'.join(usernames)

	args = {
        'name':              ass.code,
        colname('Step'):     _step_name(t.step),
        colname('Account'):  _step_number(t.step, 'account'),
        'Priority':          '',
        'ResourceNames':     usernames,
        colname('Status'):   t.status,
        colname('Bid Days'): t.bid_days,
        colname('Worked'):   t.worked,
        colname('Asset Type'):   ass.type,
        #colname('Days Adjust'):   t.days_adjust,
    }
	mstask = msproject.add(**args)
	return mstask


def _step_name(step):
	return '%s %s' % (_step_number(step, 'weight'), step.capitalize())

def _set_predecessor(tasks, current_task, predecessor):
	if current_task in tasks and predecessor in tasks:
		tasks[current_task].Predecessors = tasks[predecessor].WBS

def _step_number(step, what):
	#  todo: dbconfig/Step entity type
	"""
	1000 design 211310
	1090 fur 434265
	1120 shapes 434265
	1170 setdress 434265
	1030 model 434272
	1050 texture 434273
	1070 look 434273
	1140 rig 434274
	"""
	return STEPS[step.lower()][what]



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
    ('none',    'Asset/Shot ID', 'int',       False,    'entity_id',    'Text1',         'qsEntId'  ),
    ('none',    'Qs Task Id',    'int',       False,    'id',           'Text2',         'qsTskId'  ),
    ('none',    'Qs Task Name',  'str',       False,    'code',         'Text5',         'qsName'  ),
    ('none',    'Step',          'str',       False,    'step',         'Text4',         'qsStep'  ),
    ('none',    'Asset Type',    'str',       False,    'type',         'Text3',         'asdaas'  ),
    ('none',    'Account',       'int',       False,    'account',      'Number4',       'acc'  ),
]
	#('to_ms',    'Qs Entity id',  'int',       False,    'entity_id',    'Text1',         'entId' ),

_headers = ('direction','name','datatype', 'enabled', 'qs_key','ms_key','shorttext')
COLUMNS = [dict(zip(_headers, x)) for x in COLUMNS]
for x in COLUMNS:
	x['code'] = x['qs_key']
del(x)

MAP = dict((x['qs_key'], x) for x in COLUMNS)

##def create(task, entity, active=True):
##	ARGS = {
##	    'Name':           entity['code'],
##	    MAP['id']:        task['id'],
##	    MAP['entity_id']: entity['id'],
##
##	_msproject.add(name = entity['code'],
##
##	                    )
##if __name__=='__main__':
##	create(task = {'code': 'droodel_model',
##	               'step': 'model',
##	               'bid_days': 1,
##	               'days_adjust': 1,
##	               'worked': 1,
##	               'status': 'ip',
##	               'id': 123},
##	       entity = {'code': 'droodel',
##	                 'id': 456},
##	    )
##

if __name__=='__main__':
	tasks = api.find('Task', [['code','startswith', ['klara','mosk']],
	                          ['projectname', 'is', 'kutoppen']])
	assets = tasks.fetch_assets()
	raw_input('sldkl')
	ms_tasks = {}
	for t in tasks:
		mstask = create_task(t)
		ms_tasks.setdefault(t.asset.code, {})
		ms_tasks[t.asset.code][t.step] = mstask

	for assname, tasks in ms_tasks.items():
		_set_predecessor(tasks, 'model', 'design')
		_set_predecessor(tasks, 'look', 'model')
		_set_predecessor(tasks, 'shapes', 'model')
		_set_predecessor(tasks, 'rig', 'model')