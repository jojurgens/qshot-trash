"""
Key Classes:
- `Step`: Represents a single pipeline step with code, name, icon, and weight.
- `Steps3`: Manages a collection of Step instances across different entity types.

Key Functions:
- `get_steps(entity_type, projectname='', playable=False)`: Retrieves steps for a given entity type and project.
- `sort_steps(steps)`: Sorts a list of steps based on their weights.
- `get_steps_all()`: Retrieves all steps across different entity types.
- `get_artists(entity_type, projectname, step=None)`: Retrieves artists assigned to a step.
- `get_task_link_type(task)`: Retrieves the link type of a task.
- `sort_tasks_by_step(entities)`: Sorts tasks based on their steps.
- `_Steps`: Base class for managing steps across different entity types.
- `STEPS3`: Collection of all steps across different entity types.
"""
from qshot.qsix import basestring

__all__ = ['Step', 'Steps3', 'STEPS3',
           'get_artists', 'get_steps', 'get_steps', 'get_steps_all', 'sort_steps',
           'get_step_icon', 'get_task_link_type', 'sort_tasks_by_step']

import time
import qshot
from qshot.lib.dicts import sdict, odict
_ = sdict
import qshot.core._timing as _timing
import qshot.constants as c
from qshot.config.tasks.step_status_config import STEP_STATUS_CONFIG, CLEAN, get_step_icon

class Step(str):
	"""
    Represents a *single* pipeline step in the production process.

    Attributes:
        `code` (str): The unique code for the step (e.g., 'design', 'model').
        `name` (str): The display name of the step.
        `icon` (Icon): The icon associated with the step.
        `weight` (int): The weight used for sorting steps.
        `substep` (bool): Indicates whether this is a substep.
        `parent_step` (str): The parent step code if this is a substep.
        `id` (int): Unique identifier for the step instance.

    Methods:
        `get(key, default)`: Retrieves an attribute value by key.
        `__repr__()`: Returns a string representation of the step.
        `__lt__(other)`: Defines less-than comparison based on weight.
	"""
	entity_type = 'Step'
	STEP_IDS = 0
	def __new__(class_, step):
		if isinstance(step, dict):
			code = step['code']
		else:
			code = step
		return str.__new__(class_, str(step))

	def __init__(self, step):
		if isinstance(step, dict):
			self.code = step['code']
			self.name = step['name']
			self.substep = step.get('substep', False)
			self.parent_step = step.get('parent_step', None)
			if step:
				self.__dict__.update(step)
		else:
			self.code = step
			self.name = step.capitalize()
			self.substep = False
			self.parent_step = None

		if self.substep:
			self.icon =  get_step_icon(self.parent_step)
		else:
			self.icon =  get_step_icon(self.code)

		self.id = self.__class__.STEP_IDS
		self.weight = self.__class__.STEP_IDS
		self.__class__.STEP_IDS += 1

	_memo = object()
	def get(self, key, default=_memo):
		if key in self.__dict__:
			return self.__dict__[key]
		elif default is not self._memo:
			return default

	@property
	def qicon(self):
		from qshot.qt import QtGui
		return QtGui.QIcon(self.icon)

	def __repr__(self):
		return self.code
	__str__ = __repr__

	def __getitem__(self, key):
		if isinstance(key, int):
			return str(self)[key]
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	def __add__(self, other):
		return str.__add__(self.code, other)

	def __radd__(self, other):
		return str.__add__(str(other), self.code)

	def __lt__(self, other):
		"""Steps are weighted from first to last in pipeline. The first step has the lowest weight"""
		return self.weight < other.weight


class _Steps(sdict):
	class NoneStep(object):
		code = None
		icon = None
		name = None
	_none = NoneStep()

	__things = [
	    # Seq/scene/shot
	    'animatic', 'animatic1', 'animatic2', 'animatic3',
	    'setup', 'layout','block','anim','light','render',CLEAN,
	    'vfx', 'fx', 'vfx_3d','vfx_sim','comp',

	    # asset
	    'design', 'sculpt', 'model', 'proxy', 'shapes', 'uv', 'shading', 'texture',
	    'rig', 'skin', 'fur', 'cloth', 'sim', 'setdress',

	    'func_rig','turnaround','maipo/aukrust','action_pose','sendoff',
	    'john_wright','pedri','semafor'
	]

	def __init__(self, steps=None):
		qshot.RAISE_HELL('This so dead')

		steps =  steps or self.__things
		self._step_by_code, self._step_by_name, self._step_by_weight = {}, {}, []

		for i, s in enumerate(steps):
			kwargs = len(s)==3 and s[2] or {}
			s = Step(s)
			self._step_by_code[s.code] = s
			self._step_by_name[s.name] = s

		self.__dict__.update(self._step_by_code)
		self.__dict__.update(self._step_by_name)

	def get(self, key, default=None):
		qshot.RAISE_HELL('This so dead')
		if default is None:
			default = self._none
		return self.__dict__.get(key, default)

	def all(self):
		qshot.RAISE_HELL('This gonna be rfactorz')
		return [v for k,v in self.__dict__.items() if not k.startswith('_')]


class Steps3(_Steps):
	"""
    Manages a collection of `Step` instances across different entity types.

    Attributes:
        `Asset` (dict): Steps related to assets.
        `Shot` (dict): Steps related to shots.
        `Sequence` (dict): Steps related to sequences.
        `_all` (dict): All steps across entity types.

    Methods:
        `get(entity_type, projectcode=None, playable=False, step='')`:
         Retrieves steps for a given entity type and project.
        `_map_steps(steps, entity_type)`:
        Maps step codes to Step instances.
	"""
	def __init__(self, steps=None):
		self['Asset'] = odict()
		self['Shot'] = odict()
		self['Sequence'] = odict()
		self['Take'] = odict()
		self['Slate'] = odict()
		self['_all'] = odict()
		#self['Take'] = odict()

		for entity_type in ('Asset', 'Sequence', 'Shot', 'Take'):#, 'Take'):
			# Set the sort order on all steps, so that they'll sort chronologically.
			# # this depends on how they're listed in STEP_STATUS_CONFIG.tasks['all']['steps']['Shot'] etc
			# Todo: How to handle project specific steps
			steps = STEP_STATUS_CONFIG.tasks['all']['steps'][entity_type]
			for i, code in enumerate(steps):
				step = Step(code)
				step.used_in = entity_type
				step.weight = i
				self[entity_type][code] = step
				self['_all'][code] = step
			self['_all']['UNKNOWN STEP'] = Step('UNKNOWN STEP')
			self['_all']['UNKNOWN STEP'].weight=0

	def __getitem__(self, key):
		if key in ('', None):
			return None
		if key=='Ticket':
			return []
		if key=='Cut':
			return getattr(self, 'Shot')
		return getattr(self, key)

	def _map_steps(self, steps, entity_type):
		steps_cleaned = []
		for entry in steps:
			if isinstance(entry, dict):
				code = entry['code']
				step_instance = self[entity_type].get(code)
				if step_instance:
					steps_cleaned.append(step_instance)
				else:
					unknown_step = Step(entry)
					steps_cleaned.append(unknown_step)
			else:
				code = entry
				st = self[entity_type].get(code, None)
				if st:
					steps_cleaned.append(st)
				else:
					unknown_step = Step(code)
					steps_cleaned.append(unknown_step)
		return steps_cleaned

	def get(self, entity_type, projectcode=None, playable=False, step=''):
		if projectcode and not isinstance(projectcode, basestring):
			import qshot.api.cache as cache
			projectcode = cache.ProjectCache.get(projectcode).code

		if isinstance(entity_type, bool):
			raise TypeError('entity_type')
		if isinstance(projectcode, bool):
			raise TypeError('projectcode')
		if projectcode == 'projectcode' and entity_type=='Asset':
			return self.get_NEW_steps(entity_type, projectcode, playable)
		if entity_type=='Ticket':
			return []
		if entity_type=='status':
			return [] # breakpoint 2016-05-16

		if entity_type not in ('Shot','Sequence','Asset','Take', 'Shoot Status',
		                       'Cutlist', 'Slate'): # dbconfig
			#qshot.RAISE_HELL('entity type %s does not have pipeline steps' % entity_type)
			return []

		if playable and projectcode=='knerten4' and entity_type=='Shot':
			# refactoring so that we can have playable steps completely separate from pipeline steps
			playable_steps = STEP_STATUS_CONFIG.playable_steps_2[projectcode]
			steps = self._map_steps(playable_steps, entity_type)
			return steps

		if projectcode:
			steps = STEP_STATUS_CONFIG.tasks.get(projectcode, {}).get('steps',{}).get(entity_type)

			if steps is False:
				return []
			if not steps:
				steps = STEP_STATUS_CONFIG.tasks['default'].get('steps', {}).get(entity_type, [])
			steps = self._map_steps(steps, entity_type)

		else: # if not projectcode
			if not entity_type:
				print('ERROR: Steps3 called with entity_type None')
				return []
			steps = list(self[entity_type].values())

		if playable and entity_type=='Shot':
			if projectcode in STEP_STATUS_CONFIG.playable_steps_2:
				return [s for s in steps if s.code in STEP_STATUS_CONFIG.playable_steps_2[projectcode]]
			return [s for s in steps if s.code in STEP_STATUS_CONFIG.playable_steps]

		for st in steps:
			if 'Step' not in str(type(st)):
				raise TypeError('%s (%s) is not Step instance' \
				                % (st, str(type(st)).split("'")[1].split("'")[0]))

		if step:
			steps = [x for x in steps if x.code==step]
			if steps:
				return steps[0]
			else:
				raise KeyError(step)

		return steps

	def get_NEW_steps(self, entity_type, steps, playable):
		qshot.RAISE_HELL('da fuk wat')
		steps_cleaned = []
		for step in steps:
			code = step['code']
			st = self[entity_type].get(code)
			if st:
				steps_cleaned.append(st)
			else:
				unknown_step = Step(code)
				steps_cleaned.append(unknown_step)
		steps = steps_cleaned

		for st in steps:
			if 'Step' not in str(type(st)):
				raise TypeError('%s (%s) is not Step instance' \
				                % (st, str(type(st)).split("'")[1].split("'")[0]))

		return steps


def get_task_link_type(task):
	"""Stupid helper function. link_type should always be set on tasks (fix in reader)"""
	link_type = task.get('link_type')
	if not link_type:
		if task.get('sequence_id'):
			link_type = 'Sequence'
		elif task.get('asset_id'):
			link_type = 'Asset'
		elif task.get('shot_id'):
			link_type = 'Shot'
	return link_type


def sort_tasks_by_step(entities):
	"""Sorts a list of tasks by the weight of their respective steps.
	*Layout* before *Anim*, *Render* before *Comp*, etc"""

	# type: (list) -> dict
	sortdict = {}
	for i, e in enumerate(entities):
		link_type = get_task_link_type(e)
		step = STEPS3[link_type].get(e['step'])
		if step:
			key = (step.weight, e['id'],step)
		else:
			key = 666, i, 0
		sortdict[key] = e
	return [sortdict[k] for k in sorted(sortdict.keys())]

def sort_steps(steps):
	"""Sort a list of steps by weight"""
	sorted_steps = []
	for st in steps:
		weight = STEPS3._all.get(st).weight
		sorted_steps.append((weight, st))
	sorted_steps.sort()
	return [st[1] for st in sorted_steps]


def get_steps(entity_type, projectname='', playable=False):
	"""
    Retrieves the steps for a given entity type and project.

    Args:
        entity_type (str): The type of entity (e.g., 'Asset', 'Shot').
        projectname (str, optional): The name of the project.
        playable (bool, optional): If True, retrieves only playable steps.

    Returns:
        list: A list of Step instances.
	"""
	if entity_type in (c.DEADLINE_ENTITY_TYPE,
					   c.DEADLINE_PAGETYPE):
		entity_type = 'Shot'
	if entity_type in ('stupid_tasknote_hack', c.QCLOCK_ENTITY_TYPE, 'TaskWork'):
		steps = list(STEPS3._all.values())
	else:
		if projectname in ('Asset','Sequence','Shot'):
			raise qshot.exc.ArgumentError('entity_type argument goes first')
		steps = STEPS3.get(entity_type, projectname, playable=playable)
		if steps is False:
			return []
	return steps

def get_steps_all():
	# type: () -> dict[str, Step]

	# FixMe: Returns dict - get_all_statuses() returns list
	# FixMe: Confusing ordering/weights for steps with same name on different entity types (for example anim on Take and Shot)
	#        https://github.com/qvistenanimation/qshot/issues/88
	return STEPS3._all

def get_artists(entity_type, projectname, step=None):
	return STEP_STATUS_CONFIG.tasks.get(projectname,{}).get('assignees', {}).get(step)

tm = time.time()
STEPS3 = Steps3()
tm = _timing._time_load('  config_tasks.STEPS3', tm)

"""
if __name__=='__main__':
	all_steps = get_steps_all()
	by_weight = by_weight = sorted([st for st in all_steps.values()
	                                if st.used_in=='Shot'], key=lambda st: st.weight)
	print('\n'.join(['{weight:>2} {code}'.format(**st.__dict__) for st in by_weight]))

	steps = get_steps('Shot', '',  '')
	layout = [x for x in steps if x=='layout'][0]
	anim = [x for x in steps if x=='anim'][0]
	comp = [x for x in steps if x=='comp'][0]
	assert sorted([anim, comp, layout]) == [layout, anim, comp]

	hakke_steps  = get_steps('Asset', 'hakkebakke',  '')
	sortsteps = sorted(steps)

	all_steps_4    = get_steps('Shot', '',  '')
	hakke_steps_4  = get_steps('Asset', 'hakkebakke',  '')
	print(hakke_steps_4)
	print('+'+hakke_steps[0])
	print(hakke_steps[0] + '+')
	print('%% %s' % hakke_steps[0])
	print('[] {0}'.format(hakke_steps[0]))
"""
