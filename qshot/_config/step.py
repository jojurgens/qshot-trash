__all__ = ['Step', 'Steps', 'Steps2', 'Steps3', 'STEPS', 'STEPS2', 'STEPS3',
           'get_artists', 'get_steps', 'get_steps2', 'get_steps3', 'get_steps_all',
           'get_step_icon', 'get_task_link_type', 'sort_tasks_by_step']
import qshot
from qshot.lib.dicts import sdict, odict
_ = sdict
import qshot.icons2 as _qicons
from qshot.configg.step_status_config import CONFIG, CLEAN, VFX, get_step_icon
NEW_STYLE_STATUSES = False

class _StatusClass_tempHACK(sdict):

	def __str__(self):
		return self.code

	def __repr__(self):
		if NEW_STYLE_STATUSES:
			if self.id:
				return "{'entity_type': '%s', 'code'='%s', 'id': %i}" % (self.entity_type, self.code, self.id)
			else:
				return "{'entity_type': '%s', 'code'='%s', 'id': None}" % (self.entity_type, self.code)
		else:
			return "{'entity_type': '%s', 'code'='%s', 'id': %i}" % (self.entity_type, self.code, self.id)

	def __deepcopy__(self, memo):
		#return Status(self.code, self.name, self.weight)
		return {'code': self.code, 'name': self.name,
		        'entity_type': 'Status', 'id': self.id}

	@property
	def ID(self):
		return {'entity_type': self.entity_type, 'code': self.code, 'id': self.id}

class Step(_StatusClass_tempHACK):
	entity_type = 'Step'
	STEP_IDS = 0
	def __init__(self, code):
		self.code = code
		self.name = code.capitalize()
		self.icon =  get_step_icon(code)

		self.id = self.__class__.STEP_IDS
		self.weight = self.__class__.STEP_IDS
		self.__class__.STEP_IDS += 1

	@property
	def qicon(self):
		from qshot.qt import QtGui
		return QtGui.QIcon(self.icon)

class Steps(sdict):
	class NoneStep(object):
		code = None
		icon = None
		name = None
	_none = NoneStep()

	__things = [
	    # Seq/scene/shot
	    'animatic', 'animatic1', 'animatic2', 'animatic3',
	    'setup', 'layout','block','anim','light','render',CLEAN,
	    VFX, 'vfx_3d','vfx_sim','comp',

	    # asset
	    'design', 'sculpt', 'model', 'proxy', 'shapes', 'uv', 'shading', 'texture',
	    'rig', 'skin', 'fur', 'cloth', 'sim', 'setdress',

	    'func_rig','turnaround','maipo/aukrust','action_pose','sendoff',
	    'john_wright','pedri','semafor'
	]

	def __init__(self, steps=None):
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
		if default is None:
			default = self._none
		return self.__dict__.get(key, default)

	def all(self):
		return [v for k,v in self.__dict__.items() if not k.startswith('_')]


class Steps2(Steps):
	__stupidshit__need_to_know_what_entity_step_is_used_on = {
	    'Shot': [
	        'animatic', 'animatic1', 'animatic2', 'animatic3',
	        'setup', 'layout','block','anim','light','render',CLEAN, VFX,'comp'
	    ],
	    'Asset': ['design', 'sculpt', 'model', 'proxy', 'shapes', 'uv', 'shading',
	              'look', 'texture',
	              'rig', 'skin', 'fur', 'cloth', 'sim', 'setdress',
	              'func_rig','turnaround','maipo/aukrust','action_pose','sendoff',
	              'john_wright','pedri','semafor']
	}

	def get(self, entity_type):
		jaddajadda_fix_this = []
		for k in self.__stupidshit__need_to_know_what_entity_step_is_used_on[entity_type]:
			jaddajadda_fix_this.append(self.__dict__[k])
		return jaddajadda_fix_this


class Steps3(Steps):
	def __init__(self, steps=None):
		self['Asset'] = odict()
		self['Shot'] = odict()
		self['Sequence'] = odict()
		self['_all'] = odict()
		#self['Take'] = odict()

		for entity_type in ('Asset', 'Sequence', 'Shot'):
			# Set the sort order on all steps, so that they'll sort chronologically.
			# # this depends on how they're listed in CONFIG.tasks['all']['steps']['Shot'] etc
			# Todo: How to handle project specific steps
			steps = CONFIG.tasks['all']['steps'][entity_type]
			for i, code in enumerate(steps):
				step = Step(code)
				step.used_in = entity_type
				step.weight = i
				self[entity_type][code] = step
				self['_all'][code] = step
		self

	def __getitem__(self, key):
		if key in ('', None):
			return None
		if key=='Ticket':
			return []
		return getattr(self, key)

	def get(self, entity_type, projectcode=-1, playable=False):

		def _map_steps(steps, self, entity_type):
			steps_cleaned = []
			for code in steps:
				st = self[entity_type].get(code)
				if st:
					steps_cleaned.append(st)
				else:
					unknown_step = Step(code)
					steps_cleaned.append(unknown_step)
			return steps_cleaned

		if isinstance(entity_type, bool):
			raise TypeError('entity_type')
		if isinstance(projectcode, bool):
			raise TypeError('projectcode')
		if entity_type=='Ticket':
			return []
		if entity_type=='status':
			return [] # breakpoint 2016-05-16
		if entity_type not in ('Shot','Sequence','Asset','Take', 'Shoot Status'): # dbconfig
			print qshot.ArgumentError('entity type %s does not have pipeline steps' % entity_type)
			return []


		if playable and projectcode=='knerten4' and entity_type=='Shot':
			# refactoring so that we can have playable steps completely separate from pipeline steps
			playable_steps = CONFIG.playable_steps_2[projectcode]
			steps = _map_steps(playable_steps, self, entity_type)
			return steps

		if projectcode:
			steps = CONFIG.tasks.get(projectcode, {}).get('steps',{}).get(entity_type)

			if steps is False:
				return []
			if not steps:
				steps = CONFIG.tasks['default'].get('steps', {}).get(entity_type, [])

			steps = _map_steps(steps, self, entity_type)

		else:
			if not entity_type:
				print 'ERROR: Steps3 called with entity_type None'
				return []
			steps = self[entity_type].values()

		if playable and entity_type=='Shot':
			if projectcode in CONFIG.playable_steps_2:
				return [s for s in steps if s.code in CONFIG.playable_steps_2[projectcode]]
			return [s for s in steps if s.code in CONFIG.playable_steps]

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


def get_steps(entity_type, projectname, playable=False):
	if not entity_type and not projectname:
		return STEPS.all()

	steps = CONFIG.tasks.get(projectname,{}).get('steps', {}).get(entity_type)
	if steps is False:
		return []
	if not steps:
		steps = CONFIG.tasks['default'].get('steps', {}).get(entity_type, [])
	if playable:
		steps = [s for s in steps if s in CONFIG.playable_steps]
	return steps[:]


def get_steps2(entity_type, projectname, playable=False):
	steps = get_steps(entity_type, projectname, playable)
	if steps is False:
		return []
	return [STEPS[st] for st in steps]


def get_steps3(entity_type, projectname, playable=False):
	steps = STEPS3.get(entity_type, projectname, playable=playable)
	if steps is False:
		return []
	return steps

def get_steps_all():
	return STEPS3._all

def get_artists(entity_type, projectname, step=None):
	return CONFIG.tasks.get(projectname,{}).get('assignees', {}).get(step)



STEPS = Steps()
STEPS2 = Steps2()
STEPS3 = Steps3()


