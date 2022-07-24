from __future__ import print_function
import qshot.api as api
import qshot.programs.msproject as msproject
from config import ms_colname

# Stupid me gave Georg som random numbers for statuses - should add this to
# status config. Also will need to add internal Qvisten account number
STEPS = {
    'design':   {'account': 211310, 'weight': 1000},
    'model':    {'account': 434272, 'weight': 1030},
    'texture':  {'account': 434273, 'weight': 1050},
    'look':     {'account': 434273, 'weight': 1070},
    'fur':      {'account': 434265, 'weight': 1090},
    'shapes':   {'account': 434265, 'weight': 1120},
    'rig':      {'account': 434274, 'weight': 1140},
    'setdress': {'account': 434265, 'weight': 1170}}


def create_task(task, entity=None, active_project=None):
	t = task
	if not entity:
		entity = t.entity
	#entity = t['asset']
	#usr = t.users
	#usernames = []
	#for usr in t._users:
	#	usernames.append(usr.ms_project_name or '<%s>' % usr.shortname)
	#usernames = ';'.join(usernames)

	args = {
	    ms_colname('Name'):         entity.code,
        ms_colname('step'):        _step_name(t.step),
        ms_colname('entity_code'): entity.code,
        ms_colname('entity_id'):   entity.id,
        ms_colname('account'):     _step_number(t.step, 'account'),
        ms_colname('priority'):    t.priority,
        ms_colname('status'):      t.status,
        ms_colname('bid_days'):    t.bid_days,
        ms_colname('days_adjust'): t.days_adjust,
        ms_colname('worked'):      t.worked,
    }
	if entity.entity_type=='Asset':
		args[ms_colname('type')] = entity.type
	else:
		x = 'shot count, blarghh'

	for k, v in args.items():
		if v in (None, ''):
			args.pop(k)

	mstask = msproject.add(active_project=active_project, **args)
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
	appl, active_project = msproject.connect()

##	tasks = api._fnd('Task', [['code','startswith', ['klara','mosk']],
##	                          ['projectname', 'is', 'kutoppen']])
	tasks = api._fnd('Task', [['link_type','is', 'Asset'],
	                          ['projectname', 'is', 'kutoppen']])
	assets = tasks.fetch('Asset')

	ms_tasks = {}
	for i, t in enumerate(tasks):
		print('Create task %i of %i: %s' % (i+1, len(tasks), t.code))
		mstask = create_task(t, t.asset, active_project)
		ms_tasks.setdefault(t.asset.code, {})
		ms_tasks[t.asset.code][t.step] = mstask

	for assname, tasks in ms_tasks.items():
		_set_predecessor(tasks, 'model', 'design')
		_set_predecessor(tasks, 'look', 'model')
		_set_predecessor(tasks, 'shapes', 'model')
		_set_predecessor(tasks, 'rig', 'model')