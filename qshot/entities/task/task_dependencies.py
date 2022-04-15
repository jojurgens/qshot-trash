from __future__ import print_function
from qshot import odict

"""
parent -> children

Chars (8 steps)
design -> model
model -> cloth, fur, look, shapes
cloth -> fx
shapes -> rig

Set (7 steps)
design -> model
model -> cloth, setdress, look, fx
cloth -> rig

Prop (7 steps)
design -> model
model -> cloth, fur, look, rig
cloth-> fx

Vehicles (7 steps)
design -> model
model -> cloth, setdress, look, rig
cloth -> fx
"""

STEPS = odict()
STEPS['design'] = {'code': 'design', 'parent': None}
STEPS['model']  = {'code': 'model',  'parent': 'design'}

STEPS['cloth']  = {'code': 'cloth',  'parent': 'model'}
STEPS['fur']    = {'code': 'fur',    'parent': 'model'}
STEPS['look']   = {'code': 'look',   'parent': 'model'}
STEPS['texture']= {'code': 'texture','parent': 'model'}
STEPS['shapes'] = {'code': 'shapes', 'parent': 'model'}
STEPS['setdress'] = {'code': 'shapes', 'parent': 'model'}

STEPS['fx']  = {'code': 'fx',  'parent': 'cloth'}
STEPS['rig'] = {'code': 'rig', 'parent': 'shapes'}
STEPS['default'] = STEPS['model']

# -----------------------------------------------------------------------------

def parent_task(all_tasks, this_task):
	# Find all tasks assigned to same entity as this_task
	all_tasks = [t for t in all_tasks if t['entity']==this_task['entity']]

	# Get the step config for this_task
	this_step = STEPS[this_task['step']]

	# this_task's parent step
	##if this_step['parent']:
	parent_tasks = [t for t in all_tasks if t['step'] == this_step['parent']]
	if not parent_tasks:
		return None

	parent = parent_tasks[0]
	if parent['status']=='omt':
		return parent_task(all_tasks, parent)
	return parent



if __name__=='__main__':
	TASKS = {
		# 1. Some char, has shapes and cloth
		'bobby_design': {'entity': 'bobby', 'step': 'design', 'status': 'wtg'},
		'bobby_model' : {'entity': 'bobby', 'step': 'model',  'status': 'wtg'},
		'bobby_cloth' : {'entity': 'bobby', 'step': 'cloth',  'status': 'wtg'},
		'bobby_fx'    : {'entity': 'bobby', 'step': 'fx',     'status': 'wtg'},
		'bobby_shapes': {'entity': 'bobby', 'step': 'shapes', 'status': 'wtg'},
		'bobby_rig'   : {'entity': 'bobby', 'step': 'rig',    'status': 'wtg'},

		# 2. Some prop, with no cloth and shapes
		'thing_design': {'entity': 'thing', 'step': 'design', 'status': 'wtg'},
		'thing_model' : {'entity': 'thing', 'step': 'model',  'status': 'wtg'},
		'thing_cloth' : {'entity': 'thing', 'step': 'cloth',  'status': 'omt'},
		'thing_fx'    : {'entity': 'thing', 'step': 'fx',     'status': 'wtg'},
		'thing_shapes': {'entity': 'thing', 'step': 'shapes', 'status': 'omt'},
		'thing_rig'   : {'entity': 'thing', 'step': 'rig',    'status': 'wtg'},
	}

	tasklist = list(TASKS.values())
	assert parent_task(tasklist, TASKS['bobby_model'])  == TASKS['bobby_design']
	assert parent_task(tasklist, TASKS['bobby_cloth'])  == TASKS['bobby_model']
	assert parent_task(tasklist, TASKS['bobby_fx'])     == TASKS['bobby_cloth']
	assert parent_task(tasklist, TASKS['bobby_shapes']) == TASKS['bobby_model']
	assert parent_task(tasklist, TASKS['bobby_rig'])    == TASKS['bobby_shapes']

	assert parent_task(tasklist, TASKS['thing_model'])  == TASKS['thing_design']
	assert parent_task(tasklist, TASKS['thing_fx'])     == TASKS['thing_model']
	assert parent_task(tasklist, TASKS['thing_shapes']) == TASKS['thing_model']
	assert parent_task(tasklist, TASKS['thing_rig'])    == TASKS['thing_model']

	print('All tests passed')