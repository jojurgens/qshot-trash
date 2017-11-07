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