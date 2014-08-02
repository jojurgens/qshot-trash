from qshot.lib.dicts import sdict, odict
_ = sdict
import qshot.icons as _qicons
import qshot.icons2 as _qicons2
import qshot.config
from qshot.configg.step_status_config import CONFIG, CLEAN, VFX, get_step_icon, STATUS_CODES_NAMES



class Status(sdict):
	entity_type = 'Status'
	STATUS_IDS = 0
	def __init__(self, code, name='', weight=None, icon=None, steps=None, unique=False):
		import qshot.icons as _qicons
		import qshot.icons2 as _qicons2
		_status_icons = _qicons.Shotgun().status

		self.code = code
		self.name = name or code
		self.progress = None
		self._args = locals().copy()

		if code=='wtg':
			self.icon = _qicons2.qshot.waiting_to_start
		elif code=='ip':
			self.icon = _qicons2.qshot.sg_ip
		elif code=='tchk':
			self.icon = _qicons.qshot.techCheck
		#if code=='xsheet':
		#	self.icon = _qicons.filetypes.xml
		elif code=='view':
			self.icon = _qicons.qshot.view
		elif code=='tfix':
			self.icon = _qicons.qshot.techFix
		elif code == 'ign':# ('ign', 'Omit'):
			self.icon = _qicons.shotgun.omt
##		elif code == 'Final':
##			self.icon = _qicons.shotgun.fin
##		elif code == 'On Hold':
##			self.icon = _qicons.shotgun.hld
		elif code=='vwd':
			self.icon = _qicons.qshot.green_check12
		elif code=='purge':
			self.icon = _qicons2.actions.kill
		elif code in ('processing', 'converted', 'denoised', 'cleanup'):
			self.icon = _qicons2.qshot.processing
		else:
			self.icon = icon or _status_icons(code)

		if not self.icon:
			self.icon = _qicons2.gui.transparent

		self.steps = steps
		self.weight = weight

		if qshot.config.NEW_STYLE_STATUSES:
			if not unique:
				self.id = self.__class__.STATUS_IDS
				self.__class__.STATUS_IDS += 1
			else:
				self.id = None
		else:
			self.id = self.__class__.STATUS_IDS
			self.__class__.STATUS_IDS += 1

	def __repr__(self):
		if qshot.config.NEW_STYLE_STATUSES:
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



class Statuses(sdict):
	class NoneStatus(object):
		code = None
		icon = None
		name = None
		steps = None
		weight = 666

	_none = NoneStatus()

	_statuses = STATUS_CODES_NAMES
	_projects = {}
	_tasks = []

	def __init__(self, statuses=None, version=1):
		statuses =  statuses or self._statuses
		self._status_by_code, self._status_by_name, self._status_by_weight = {}, {}, []
		for i, s in enumerate(statuses):
			kwargs = len(s)==3 and s[2] or {}
			if version==2:
				s = Status2(code=s[0], name=s[1], weight=i+1, **kwargs)
			else:
				s = Status(code=s[0], name=s[1], weight=i+1, **kwargs)
			self._status_by_code[s.code] = s
			self._status_by_name[s.name] = s
			self._status_by_weight.append(s)

		self._icons = dict((st.code, st.icon) \
		                    for st in self._status_by_code.values())
		# add all step icons
		self._icons.update(get_step_icon(None))

		self.__dict__.update(self._status_by_code)
		self.__dict__.update(self._status_by_name)

	def get_statuses(self, statuses):
		return [getattr(self, st) for st in statuses]

	def get_icons(self, statuses):
		return [getattr(self, st) for st in statuses]

	def get(self, key, default=None):
		if default is None:
			default = self._none
		return self.__dict__.get(key, default)


class GalleryStatuses(Statuses):
	_statuses = [
		('rev',  'To Approval'),
	    ('view', 'View'),
	    ('vwd',  'Viewed'),
		('apr',  'Approved'),
		('rej',  'Rejected'),
		('ign',  'Ignore'),
	]
	def statuses(self):
		statuses = []
		for k in self._statuses:
			statuses.append(self[k[0]])
		return statuses

# ------------------------------------------------------------------------------

class Step(Status):
	entity_type = 'Step'
	STEP_IDS = 0
	def __init__(self, code):
		self.code = code
		self.name = code.capitalize()
		#' '.join(
		#    map(str.capitalize, code.replace('_',' ').split(' ')))
		self.icon =  get_step_icon(code)

		self.id = self.__class__.STEP_IDS
		self.weight = self.__class__.STEP_IDS
		self.__class__.STEP_IDS += 1

	@property
	def qicon(self):
		from qshot.qt import QtGui
		return QtGui.QIcon(self.icon) # todo: cache this

#	def __repr__(self):
#		return self.code


##	def __cmp__(self, other):
##		#if self.__class__ is other.__class__:
##		return self.weight < other.weight

class Steps(sdict):
	class NoneStep(object):
		code = None
		icon = None
		name = None
	_none = NoneStep()

	__things = [
	    # Seq/scene/shot
	    'animatic', 'animatic1', 'animatic2', 'animatic3',
	    'setup', 'layout','block','anim','light','render',CLEAN, VFX,'comp',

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
	    'Asset': ['design', 'sculpt', 'model', 'proxy', 'shapes', 'uv', 'shading', 'texture',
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
##	_steps_by_entity_type = {
##	    'Shot': [
##
##	    ],
##	    'Asset': ['design', 'sculpt', 'model', 'proxy', 'shapes', 'uv', 'shading', 'texture',
##	              'rig', 'skin', 'fur', 'cloth', 'sim', 'setdress']
##	}
	def __init__(self, steps=None):
		self['Asset'] = odict()
		self['Shot'] = odict()
		self['Sequence'] = odict()
		self['Take'] = odict()

		for entity_type in ('Asset', 'Sequence', 'Shot', 'Take'):
			for i, code in enumerate(CONFIG.tasks['all']['steps'][entity_type]):
				step = Step(code)
				step.used_in = entity_type
				step.weight = i
				self[entity_type][code] = step
		self

	def __getitem__(self, key):
		if key in ('', None):
			return None
		if key=='Ticket':
			return []
		return getattr(self, key)

	def get(self, entity_type, projectcode=-1, playable=False):
		if entity_type=='Ticket':
			return []
		if projectcode:
			steps = CONFIG.tasks.get(projectcode, {}).get('steps',{}).get(entity_type)

			if steps is False:
				return []
			if not steps:
				steps = CONFIG.tasks['default'].get('steps', {}).get(entity_type, [])

			steps_cleaned = []
			for code in steps:
				st = self[entity_type].get(code)
				if st:
					steps_cleaned.append(st)
				else:
					unknown_step = Step(code)
					steps_cleaned.append(unknown_step)
			steps = steps_cleaned

		else:
			if not entity_type:
				print 'ERROR: Steps3 called with entity_type None'
				return []
			steps = self[entity_type].values()

		if playable:
			if projectcode in CONFIG.playable_steps_2:
				return [s for s in steps if s.code in CONFIG.playable_steps_2[projectcode]]
			return [s for s in steps if s.code in CONFIG.playable_steps]

		#if not all([isinstance(x, Step) for x in steps]):
		for st in steps:
			if 'Step' not in str(type(st)):
				raise TypeError('%s (%s) is not Step instance' \
				                % (st, str(type(st)).split("'")[1].split("'")[0]))
##			if not isinstance(st, Step):
##				raise TypeError('%s (%s) is not Step instance' \
##				                % (st, str(type(st)).split("'")[1].split("'")[0]))

		return steps


def sort_tasks_by_step(entities):
	sortdict = {}
	for i, e in enumerate(entities):
		step = STEPS3[e['link_type']].get(e['step'])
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
	steps = STEPS3.get(entity_type, projectname, playable)
	if steps is False:
		return []
	return steps
##	steps = CONFIG.tasks.get(projectname,{}).get('steps', {}).get(entity_type)
##	if not steps:
##		steps = CONFIG.tasks['default'].get('steps', {})
##		if entity_type:
##			steps = steps.get(entity_type, [])
##		else:
##			all_steps = [x for x in steps.values()]
##			for k
##	if playable:
##		steps = [s for s in steps if s in CONFIG.playable_steps]
##	return steps


##def get_steps2(entity_type, projectname, playable=False):
##	steps = CONFIG.tasks.get(projectname,{}).get('steps', {}).get(entity_type)
##	if not steps:
##		steps = CONFIG.tasks['default'].get('steps', {})
##		if entity_type:
##			steps = steps.get(entity_type, [])
##		else:
##			all_steps = [x for x in steps.values()]
##			for k
##	if playable:
##		steps = [s for s in steps if s in CONFIG.playable_steps]
##	return steps

def get_artists(entity_type, projectname, step=None):
	return CONFIG.tasks.get(projectname,{}).get('assignees', {}).get(step)

# todo: gettings task statuses over and over again. Need to chache it
if qshot.config.NEW_STYLE_STATUSES:
	def get_statuses(entity_type, projectname, step=''):
		if not entity_type:
			raise ValueError('entity_type')

		if entity_type == 'Shot':
			status_list = STATUSES._projects.get(projectname, {}).get('Shot', [])
			if not status_list:
				status_list = get_shot_statuses2('Shot', projectname)

		elif entity_type=='Task':
			if projectname not in ('pelle2','solan','solan2'):
				codes = CONFIG.tasks.default.status
				status_list = map_statuslist(codes)
##			else:
##				codes = STATUSES.get(step)
##				if codes:
##					status_list = STATUSES.get_statuses(codes)
##				else:
##					# nothing found; return default
##					default = CONFIG.tasks.default.status
##					status_list = STATUSES.get_statuses(default)
			if step:
				status = CONFIG.tasks.get(projectname, {}).get('status', {})
				codes = status.get(step)
				if not codes:
					codes = CONFIG.tasks.default.status
				status_list = map_statuslist(codes)
##				else:
##					# nothing found; use default
##					codes = CONFIG.tasks.default.status
##					status_list = STATUSES.get_statuses(codes)

		elif entity_type=='Version':
			status_list = STATUSES._projects.get(projectname, {}).get('Version', [])
			if not status_list:
				status_list = get_shot_statuses2('Version', projectname)

		else:
			STATUSES._projects.setdefault(projectname, sdict())
			status_list = STATUSES._projects[projectname].get('Take', [])
			if not status_list:
				status_list = CONFIG.status.default.Take
				status_list = map_statuslist(status_list)
				for i, st in enumerate(status_list):
					print i, st, st.code, st.progress
				STATUSES._projects[projectname]['Take'] = status_list
			staticmethod
			#status_list = map(Status, CONFIG.status.Take)

		# Annoying bug on knutsen/shot status - fix later
		for i, st in enumerate(status_list):
			if st is None:
				status_list.pop(i)

		# do some standard cleanup
		if step=='design':
			status_list = [st for st in status_list if st.code not in ['tchk','tfix']]
		return status_list
####		else:
####			if all([isinstance(st, basestring) for st in status_list]):
####				status_list = map(Status, status_list)
##		return status_list
else:
	def get_statuses(entity_type, projectname, step=''):
		if projectname not in ('pelle2','solan','solan2'):
			codes = CONFIG.tasks.default.status
			return STATUSES.get_statuses(codes)

		if step:
			status = CONFIG.tasks.get(projectname, {}).get('status', {})
			codes = status.get(step)
			if codes:
				return STATUSES.get_statuses(codes)

		# nothing found; return default
		default = CONFIG.tasks.default.status
		return STATUSES.get_statuses(default)


STATUSES = Statuses()
GALLERY_STATUSES = GalleryStatuses()
STEPS = Steps()
STEPS2 = Steps2()
STEPS3 = Steps3()

if qshot.config.NEW_STYLE_STATUSES:
	"""
	# SHOT STATUS HACK
	def __shot_status_hackshit_FUCK_HOW_UGLY():
##		k_statuses = ['wtg', 'rdy']
##		k_statuses.extend(get_steps3('Shot', 'knutsen'))
##		k_statuses.extend(['omt', 'hld', 'fin'])
##		for i, st in enumerate(k_statuses):
##			if isinstance(st, str):
##				k_statuses[i] = Status(code=st,
##				                       name=STATUSES[st].name,
##				                       weight=i,
##				                       icon=STATUSES[st].icon,
##				                       unique=True)
##			else:
##				k_statuses[i] = Status(code=st.code,
##					                   name=st.name,
##					                   weight=i,
##					                   icon=st.icon,
##					                   unique=True)
		k_statuses = get_shot_statuses('knutsen')
		# ----------------------------------------------------------------------
		s_statuses = ['Xsheet', 'Shooting', 'Shoot Done', 'Conformed',
			          'Converted', 'Argentina', 'Cleaned', 'Comp',
			          STATUSES['fin'], STATUSES['omt'], STATUSES['hld']]

		for i, st in enumerate(s_statuses):
			if isinstance(st, Status):
				s_statuses[i] = Status(code = st.code,
					                   name = st.name,
					                   weight = i,
					                   icon = st.icon,
					                   unique = True)
			elif isinstance(st, str):
				s_statuses[i] = Status(code=st,
					                   name=st.capitalize(),
					                   weight=i,
					                   unique=True)
		#-----------------------------------------------------------------------
		old_range = (0 - len(s_statuses)+1)
		new_range = (100 - 0)

		progresses = []
		for st in s_statuses[:-2]:
			progress = (((st.weight - 0) * new_range) / old_range) + 0
			#print st.weight, progress*-1
			#st.progress = progress * -1
			progresses.append(progress * -1)
		progresses.reverse()
		for i, pr in enumerate(progresses):
			s_statuses[i].progress = pr
		#-----------------------------------------------------------------------

		STATUSES.__class__.projects = _(
			   knutsen = _(Shot = k_statuses),
			   solan2 = _(Shot = s_statuses)
			)
	"""

##	def get_shot_statuses(projectname):
##		status_list = CONFIG.status.get(projectname, {}).get('Shot')
##		if status_list:
##			status_list = status_list[:]
##		else:
##			status_list = ['DEFAULT SHOT STATUS', 'wtg', 'rdy']
##			status_list.extend(get_steps3('Shot', projectname))
##			status_list.extend(['fin', 'omt', 'hld'])
##
##		for i, st in enumerate(status_list):
##			if isinstance(st, str):
##				if st in STATUSES:
##					status_list[i] = Status(code=st,
##						                    name=STATUSES[st].name,
##						                    weight=i,
##						                    icon=STATUSES[st].icon,
##						                    unique=True)
##				else:
##					status_list[i] = Status(code=st.lower().replace(' ','_'),
##						                    name=st,
##						                    weight=i,
##						                    icon=None,
##						                    unique=True)
##			else:
##				status_list[i] = Status(code=st.code,
##			                           name=st.name,
##			                           weight=i,
##			                           icon=st.icon,
##			                           unique=True)
##
##		old_range = (0 - len(status_list)+1)
##		new_range = (100 - 0)
##
##		progresses = []
##		for st in status_list[:-2]:
##			progress = (((st.weight - 0) * new_range) / old_range) + 0
##			#print st.weight, progress*-1
##			#st.progress = progress * -1
##			progresses.append(progress * -1)
##		progresses.reverse()
##		for i, pr in enumerate(progresses):
##			status_list[i].progress = pr
##
##		STATUSES.__class__.projects[projectname] = _(Shot = status_list)
##		return status_list

	def get_shot_statuses2(entity_type, projectname):
		status_list = CONFIG.status.get(projectname, {}).get(entity_type)
		if status_list:
			status_list = status_list[:]
		else:
			status_list = CONFIG.status.get('default', {}).get(entity_type)
			if not status_list:
				status_list = ['DEFAULT %s STATUS'%entity_type, 'wtg', 'rdy']
				status_list.extend(get_steps3('Shot', projectname))
				status_list.extend(['fin', 'omt', 'hld'])
		status_list = map_statuslist(status_list, unique=True)

##		for i, st in enumerate(status_list):
##			if isinstance(st, str):
##				if st in STATUSES:
##					status_list[i] = Status(code=st,
##						                    name=STATUSES[st].name,
##						                    weight=i,
##						                    icon=STATUSES[st].icon,
##						                    unique=True)
##				else:
##					status_list[i] = Status(code=st.lower().replace(' ','_'),
##						                    name=st,
##						                    weight=i,
##						                    icon=None,
##						                    unique=True)
##			else:
##				status_list[i] = Status(code=st.code,
##			                           name=st.name,
##			                           weight=i,
##			                           icon=st.icon,
##			                           unique=True)
##
##		old_range = (0 - len(status_list)+1)
##		new_range = (100 - 0)
##
##		progresses = []
##		for st in status_list[:-2]:
##			progress = (((st.weight - 0) * new_range) / old_range) + 0
##			#print st.weight, progress*-1
##			#st.progress = progress * -1
##			progresses.append(progress * -1)
##		progresses.reverse()
##		for i, pr in enumerate(progresses):
##			status_list[i].progress = pr

		STATUSES.__class__._projects[projectname] = _(entity_type = status_list)
		return status_list


	#__shot_status_hackshit_FUCK_HOW_UGLY()

	def map_statuslist(status_list, unique=False):
		"""
		for i, st in enumerate(status_list):
			if isinstance(st, basestring) and st in STATUSES:
				st = STATUSES[st]
			if isinstance(st, Status):
				status_list[i] = Status(code = st.code,
					                   name = st.name,
					                   weight = i,
					                   icon = st.icon,
					                   unique = True)
			elif isinstance(st, str):
				status_list[i] = Status(code=st,
					                   name=st.capitalize(),
					                   weight=i,
					                   unique=True)
		"""
		for i, st in enumerate(status_list):
			if isinstance(st, str) and st in STATUSES and unique:
				#if unique: # cvopy ecisting status to make new unique one
				status_list[i] = Status(code = st,
			                            name = STATUSES[st].name,
			                            weight = i,
			                            icon = STATUSES[st].icon,
			                            unique = True)
			elif isinstance(st, str) and st in STATUSES:
				#else: # reuse existing status
				status_list[i] = STATUSES[st]
			elif isinstance(st, str): # craete new status, only name was given
					status_list[i]  =  Status(code = st.lower().replace(' ','_'),
					                          name = st,
					                          weight = i,
					                          icon = None,
					                          unique = True)
			elif (isinstance(st, Status) and unique)\
			     or isinstance(st, Step):
				status_list[i]  =  Status(code = st.code,
				                          name = st.name,
				                          weight = i,
				                          icon = st.icon,
				                          unique = True)
			elif isinstance(st, Status):
				pass

		#-----------------------------------------------------------------------
		old_range = (0 - len(status_list)+3)
		new_range = (100 - 0)

		progresses = []
		for i, st in enumerate(status_list[:-2]):
			progress = (((i - 0) * new_range) / old_range) + 0
			#print st.weight, progress*-1
			#st.progress = progress * -1
			progresses.append(progress * -1)
		#progresses.reverse()
		for i, pr in enumerate(progresses):
			status_list[i].progress = pr

		return status_list

##		old_min = 0
##		old_max = len(status_list)
##		new_min = 0
##		new_max = 100
##
##		for st in status_list:
##			new_value = ( (st.weight - old_min) / (old_max - old_min) ) * (new_max - new_min) + new_min
##
##
if __name__=='__main__':
	#all_statuses  = get_statuses('', '',  '')
	all_steps  = get_steps('', '',  '')

	take_statuses_solan    = get_statuses('Take', 'solan2')
	shot_statuses_solan    = get_statuses('Shot', 'solan2')
	version_statuses_solan = get_statuses('Version', 'solan2')

	shot_statuses_knut    = get_statuses('Shot', 'knutsen')
	version_statuses_knut = get_statuses('Version', 'knutsen')


	task_statuses = get_statuses('Task', 'knutsen')


	print 'solan take:\n\t',    '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in take_statuses_solan])
	print 'solan shot:\n\t',    '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in shot_statuses_solan])
	print 'solan version:\n\t', '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in version_statuses_solan])

	print 'knuts shot:\n\t',    '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in shot_statuses_knut])
	print 'knuts version:\n\t', '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in version_statuses_knut])

	print 'tasks:        \n\t', '\n\t'.join(['%s-%s' % (st.progress, st.code) for st in task_statuses])

	# assert all are same instances
	for i, st in enumerate(get_statuses('Take', 'solan2')):
		assert st is take_statuses_solan[i]

##	solan_clean  = get_statuses('Shot', 'solan',  CLEAN)
##	solan_comp   = get_statuses('Shot', 'solan',  'comp')
##	pelle_anim   = get_statuses('Shot', 'pelle2', 'anim')
##	pelle_render = get_statuses('Shot', 'pelle2', 'render')
##	pelle_comp   = get_statuses('Shot', 'pelle2', 'comp')
##	bbb_comp = get_statuses('Task', 'knutsen', 'comp')
##
##
##	knutsen_tasks = get_statuses('Task', 'knutsen')
##	knutsen_shots = get_statuses('Shot', 'knutsen')
##	solan_shots   = get_statuses('Shot', 'solan2')
##	1


