from qshot.lib.dicts import sdict, odict
_ = sdict
import qshot.icons2 as _qicons
import qshot._config as config
import qshot.loggers as _loggers
from qshot.configg.step_status_config import CONFIG, CLEAN, VFX, get_step_icon, STATUS_CODES_NAMES


STATUS_WAITING = ['wtg','rdy']
STATUS_WORKING = ['ip', 'anim_ready', 'tchk', 'tfix', 'rev', 'apr', 'rej']
STATUS_FINAL = ['fin','omt']
STATUS_NOT_FINAL = STATUS_WAITING + STATUS_WORKING + ['rev']

class Status(sdict):
	entity_type = 'Status'
	STATUS_IDS = 0
	def __init__(self, code, name='', weight=None, icon=None, steps=None, unique=False):
		_status_icons = _qicons.Shotgun().status

		self.code = code
		self.name = name or code
		self.progress = None
		self._args = locals().copy()

		if code=='wtg':
			self.icon = _qicons.qshot.waiting_to_start
		elif code=='ip':
			self.icon = _qicons.qshot.sg_ip
		elif code=='hld':
			self.icon = _qicons.qshot.stop
		elif code=='tchk':
			self.icon = _qicons.qshot.techCheck
		elif code in ('shoot_done','denoised','resized'):
			self.icon = _qicons.qshot.shoot_done
			self.icon = _qicons.icons.very_happy
			self.icon = _qicons.qshot.sg_task
		#if code=='xsheet':
		#	self.icon = _qicons.filetypes.xml
		elif code=='view':
			self.icon = _qicons.qshot.view
		elif code=='tfix':
			self.icon = _qicons.qshot.techFix
		elif code == 'ign':# ('ign', 'Omit'):
			self.icon = _qicons.shotgun.omt
		elif code == 'urg':# ('ign', 'Omit'):
			self.icon = _qicons.qshot.urgent
		elif code=='vwd':
			self.icon = _qicons.qshot.green_check12
		elif code=='purge':
			self.icon = _qicons.actions.kill
		elif code=='moved':
			self.icon = _qicons.actions.move_files
		elif code=='audio_xsheet_error':
			self.icon = _qicons.qshot.audio_error
		elif code=='audio_error':
			self.icon = _qicons.qshot.audio_skip
		elif code=='audio_fixed':
			self.icon = _qicons.qshot.audio_fx
		elif code=='tv_crowd':
			self.icon = _qicons.qshot.tv_crowd
		elif code=='length_change':
			self.icon = _qicons.qshot.shot_length_change
		elif code=='merge_shots':
			self.icon = _qicons.qshot.shot_merge
		elif code=='split_shots':
			self.icon = _qicons.qshot.shot_split
		elif code=='retime':
			self.icon = _qicons.qshot.shot_retime
		elif code in ('edit_error', 'in_edit'):
			self.icon = _qicons.qshot.edit_error
		elif code=='conform_error':
			self.icon = _qicons.qshot.conform_error
		elif code=='conform_error_fixed':
			self.icon = _qicons.qshot.conform_error_fixed
		elif code in ('cleanup',):
			self.icon = _qicons.qshot.processing
		elif code == 'missing':
			self.icon = _qicons.qshot.movie_missing
		elif code == 'wish':
			self.icon = _qicons.qshot.wish
		elif code == 'new':
			self.icon = _qicons.icons.star
		elif code == 'test':
			self.icon = _qicons.qshot.watermark
		elif code == 'paused':
			self.icon = _qicons.qshot.paused
		elif code == 'unknown':
			self.icon = _qicons.icons.questionmark
		elif code == 'use_cleanup':
			self.icon = _qicons.tasks.cleanup_12
		elif code == 'deflickered':
			self.icon = _qicons.qshot.focus
		elif code == 'autocrop':
			self.icon = _qicons.actions.crop_darkbg
		elif code.lower() == 'design':
			self.icon = _qicons.qshot.design
		elif code.lower() == 'build':
			self.icon = _qicons.actions.hammer_wrench_20x16
		elif code.lower() == 'fix':
			self.icon = _qicons.qshot.stop
		elif code.lower() == 'anim_ready':
			self.icon = _qicons.icons.very_happy
		else:
			self.icon = icon or _status_icons(code)

		if not self.icon:
			self.icon = _qicons.gui.transparent

		self.steps = steps
		self.weight = weight

		if config.NEW_STYLE_STATUSES:
			if not unique:
				self.id = self.__class__.STATUS_IDS
				self.__class__.STATUS_IDS += 1
			else:
				self.id = None
		else:
			self.id = self.__class__.STATUS_IDS
			self.__class__.STATUS_IDS += 1



##	def __add__(self, other):
##		if isinstance(other, basestring):
##			return self.code + other
##		elif isinstance(other, self.__class__):
##			return self.code + other.code
##		else:
##			raise TypeError("cannot concatenate '%s' and '%s' objects" \
##			                % (self.__class__.__name__, other.__class__.__name__))

	def __str__(self):
		return self.code

	def __repr__(self):
		if config.NEW_STYLE_STATUSES:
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
	class _NoneStatus(object):
		code = None
		icon = None
		name = None
		steps = None
		weight = 666

	_none = _NoneStatus()

	_statuses_ = STATUS_CODES_NAMES
	_projects = {}
	_tasks = []
	_inited = []

	def __init__(self, statuses=None, version=1):

		self._statuses = statuses or self.__class__._statuses_
		self._version = version

	def _init(self):
		statuses = self._statuses
		self._status_by_code, self._status_by_name, self._status_by_weight = {}, {}, []
		for i, s in enumerate(statuses):
			kwargs = len(s)==3 and s[2] or {}
			if self._version==2:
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
		self.__class__._inited = True

	def get_statuses(self, statuses):
		if not self._inited:
			self._init()
		return [getattr(self, st) for st in statuses]

	def get_icons(self, statuses):
		if not self._inited:
			self._init()
		return [getattr(self, st) for st in statuses]

	def get(self, key, default=None):
		if not self._inited:
			self._init()
		if default is None:
			default = self._none
		return self.__dict__.get(key, default)


##class GalleryStatuses(Statuses):
##	_statuses = [
##		('rev',  'To Approval'),
##	    ('view', 'View'),
##	    ('vwd',  'Viewed'),
##		('apr',  'Approved'),
##		('rej',  'Rejected'),
##		('ign',  'Ignore'),
##	]
##	def statuses(self):
##		statuses = []
##		for k in self._statuses:
##			statuses.append(self[k[0]])
##		return statuses

class GalleryStatuses(Statuses):
	_gallery_statuses = ['rev',
	                     'view',
	                     'vwd',
	                     'apr',
	                     'rej',
	                     'ign']
	def statuses(self):
		statuses = []
		for k in self._gallery_statuses:
			statuses.append(STATUSES.get(k))
		return statuses

# ------------------------------------------------------------------------------

class Step(str):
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
		return str.__add__(other, self.code)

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


class Steps3(_Steps):
	def __init__(self, steps=None):
		self['Asset'] = odict()
		self['Shot'] = odict()
		self['Sequence'] = odict()
		self['_all'] = odict()
		#self['Take'] = odict()

		for entity_type in ('Asset', 'Sequence', 'Shot'):#, 'Take'):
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
		if key=='Cut':
			return getattr(self, 'Shot')
		return getattr(self, key)

	def get(self, entity_type, projectcode=None, playable=False, step=''):
		if projectcode == 'projectcode' and entity_type=='Asset':
			return self.get_NEW_steps(entity_type, projectcode, playable)
		if entity_type=='Ticket':
			return []
		if projectcode:
			steps = CONFIG.tasks.get(projectcode, {}).get('steps',{}).get(entity_type)

			if steps is False:
				return []
			if not steps:
				steps = CONFIG.tasks['default'].get('steps', {}).get(entity_type, [])

##			if projectcode == 'hakkebakke' and entity_type=='Asset':
##				return self.get_NEW_steps(entity_type, steps, playable)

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


def get_steps3(entity_type, projectname, playable=False):
	if projectname in ('Asset','Sequence','Shot'):
		raise qshot.ArgumentError('entity_type argument goes first')
	steps = STEPS3.get(entity_type, projectname, playable)
	if steps is False:
		return []
	return steps
get_steps = get_steps3
get_steps2 = get_steps3

def get_steps_all():
	return STEPS3._all

def get_artists(entity_type, projectname, step=None):
	return CONFIG.tasks.get(projectname,{}).get('assignees', {}).get(step)



import time
##STATUS_TOTAL_TIME = 0
# todo: gettings task statuses over and over again. Need to chache it
def get_statuses(entity_type, projectname, step='', caller=''):
	if not STATUSES._inited:
		STATUSES._init()

##	global STATUS_TOTAL_TIME
	tm = time.time()
	#print 'get_statuses', caller
	from qshot.sql.model import TABLES
##	if entity_type not in TABLES.keys():
##		raise qshot.ArgumentError('entity_type')

##	if entity_type == 'Shot':
##		#status_list = STATUSES._projects.get(projectname, {}).get('Shot', []) # first see if a specific list of statuses have been defined for entities of given type on given project
##		#if not status_list:
##		status_list = get_cached_statuses('Shot', projectname) # figure out statuses.

	if entity_type=='Task':
		task_statuses = CONFIG.tasks.get(projectname, {}).get('status', {}).get('Task',{})
		codes = task_statuses.get(step)
		if not codes:
			codes = CONFIG.tasks.default.status
		status_list = map_statuslist(codes, step=step)

	elif entity_type=='Version':
		status_list = STATUSES._projects.get(projectname, {}).get('Version', [])
		if not status_list:
			status_list = get_cached_statuses('Version', projectname)
	else:
		status_list = get_cached_statuses(entity_type, projectname)
##		STATUSES._projects.setdefault(projectname, sdict())
##		status_list = STATUSES._projects[projectname].get('Take', [])
##		if not status_list:
##			status_list = CONFIG.status.default.Take
##			status_list = map_statuslist(status_list)
##			for i, st in enumerate(status_list):
##				print i, st, st.code, st.progress
##			STATUSES._projects[projectname]['Take'] = status_list

	# Annoying bug on knutsen/shot status - fix later
	for i, st in enumerate(status_list):
		if st is None:
			status_list.pop(i)

	# do some standard cleanup (hacky)
	if step=='design':
		status_list = [st for st in status_list if st.code not in ['tchk','tfix']]
##	STATUS_TOTAL_TIME += round(time.time()-tm, 3)
##	print 'STATUS_TOTAL_TIME', STATUS_TOTAL_TIME, '%s %s %s - caller: %s' % (entity_type, projectname, step, caller)
	return status_list


def get_cached_statuses(entity_type, projectname):
	# NOTE: Status is onl really used on Task? Should we call it Stage elsewhere? Nah
	if not STATUSES._inited:
		STATUSES._init()
	## first see if a specific list of statuses have been defined for entities of given type on given project
	if not STATUSES._init:
		STATUSES._init()
	cached_statuses = STATUSES.__class__._projects
	status_list = cached_statuses.get(projectname, {}).get(entity_type, [])
	if status_list:
		return status_list
	status_list = CONFIG.status.get(projectname, {}).get(entity_type)
	# was in get_statuses
	#status_list = CONFIG.status.get(projectname, {}).get(entity_type)
	if status_list:
		status_list = status_list[:]
	else: # Just use the default statuses, if any have been defined
		status_list = CONFIG.status.get('default', {}).get(entity_type)
		if not status_list:
			# on most none-task entity types, we use the task steps as statuses
			tm = str(time.time()).split('.')[0]
			ID = 'DEFAULT %s STATUS - %s' % (entity_type, tm)
			status_list = [ID, 'wtg', 'rdy']
			status_list.extend(get_steps3(entity_type, projectname))
			status_list.extend(['fin', 'omt', 'hld'])
	# cast entries to Status, and set weight
	status_list = map_statuslist(status_list, unique=True)
	cached_statuses.setdefault(projectname, sdict())
	cached_statuses[projectname][entity_type] = status_list
	return status_list

def map_statuslist(status_list, step='', unique=False):
	if not STATUSES._inited:
		STATUSES._init()
	for i, st in enumerate(status_list):
		if isinstance(st, str) and st in STATUSES and unique:
			#if unique: # copy existing status to make new unique one
			status_list[i] = Status(code = st,
		                            name = STATUSES[st].name,
		                            weight = i,
		                            icon = STATUSES[st].icon,
		                            unique = True)
		elif isinstance(st, str) and st in STATUSES:
			#else: # reuse existing status
			status_list[i] = STATUSES[st]
		elif isinstance(st, str): # create new status, only name was given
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
	if step.lower()=='editorial':
		# dunno, something haspppens with audio task steps. them not have fin hld etc
		for i, st in enumerate(status_list):
			status_list[i].progress = 0
	else:
		for i, st in enumerate(status_list[:-2]):
			progress = (((i - 0) * new_range) / old_range) + 0
			progresses.append(progress * -1)
		#progresses.reverse()
		for i, pr in enumerate(progresses):
			status_list[i].progress = pr

	return status_list


import qshot.configg.colors.dark as _scheme
status_colors = _scheme.look['colors']['task_status']

def get_status_color(status, projectname=''):
	c = status_colors
	show_apr_as_fin = projectname != 'solan2'

	if status in ('hld','paused'):
		return (c['ip'],c['hld'])[c['show_separate_ip_hld']]
	elif status in ('wish','fin'):
		return c['fin']
	elif status == ('apr'):
		color = (c['ip'], c['fin'])[show_apr_as_fin]
		return color
	elif status in STATUS_WAITING or status=='omt':
		return 180,180,180
	elif status in STATUS_WORKING:
		return c['ip']
	else:
		return _scheme.look['colors']['text']

STATUSES =  GALLERY_STATUSES =  STEPS = STEPS3 = None
tm = time.time()
STATUSES = Statuses()
tm = _loggers._time_load('  config_tasks.STATUSES', tm)
GALLERY_STATUSES = GalleryStatuses()
tm = _loggers._time_load('  config_tasks.GALLERY_STATUSES', tm)
STEPS3 = Steps3()
tm = _loggers._time_load('  config_tasks.STEPS3', tm)




def get_status_name_icon_weight(status, imgsrc=False):
	statusobj = STATUSES.get(status)
	if isinstance(statusobj, Statuses._NoneStatus):
		return status.capitalize(), '', 666

	status_icon = statusobj.icon.url if imgsrc else statusobj.icon
	if status_icon and imgsrc:
		status_icon = '<img src="%s">' % status_icon

	return statusobj.name, status_icon, statusobj.weight

if __name__=='__main__':

	sta = get_statuses('Task','odd','projection')
	steps = get_steps3('Shot', '',  '')
	layout = [x for x in steps if x=='layout'][0]
	anim = [x for x in steps if x=='anim'][0]
	comp = [x for x in steps if x=='comp'][0]
	assert sorted([anim, comp, layout]) == [layout, anim, comp]

	#all_statuses  = get_statuses('', '',  '')
	#all_steps  = get_steps('', '',  '')
	hakke_steps  = get_steps3('Asset', 'hakkebakke',  '')
	sortsteps = sorted(steps)

	all_steps_4    = get_steps3('S', '',  '')
	hakke_steps_4  = get_steps3('Asset', 'hakkebakke',  '')
	print hakke_steps_4
	print '+'+hakke_steps[0]
	print hakke_steps[0] + '+'
	print '%% %s' % hakke_steps[0]
	print '[] {0}'.format(hakke_steps[0])
	task_statuses_knutsen  = get_statuses('Task', 'knutsen')
	task_statuses_knutsen_rf  = get_statuses('Task', 'knutsen_REFACTOR')
	task_statuses_knutsen_rf_comp  = get_statuses('Task', 'knutsen_REFACTOR', 'comp')
	task_statuses_solan    = get_statuses('Task', 'solan2')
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