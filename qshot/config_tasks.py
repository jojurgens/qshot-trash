from qshot.lib.dicts import sdict, odict
_ = sdict
import qshot.icons as _qicons
import qshot.icons2 as _qicons2
import qshot.config

CLEAN = 'cleanup'
VFX = 'vfx'

STATUS_IDS = 0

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




##class Status2(str):
##	entity_type = 'Status'
##	STATUS_IDS = 0
##
##	def __new__(class_, code, name, weight=None, icon=None, steps=None):
##		return str.__new__(Status2, code)
##
##	def __init__(self, code, name, weight=None, icon=None, steps=None):
##		_status_icons = _qicons.Shotgun().status
##
##		self.code = code
##		self.name = name or code
##		if code=='wtg':
##			self.icon = _qicons2.qshot.waiting_to_start
##		elif code=='ip':
##			self.icon = _qicons2.qshot.sg_ip
##		elif code=='tchk':
##			self.icon = _qicons.qshot.techCheck
##		#if code=='xsheet':
##		#	self.icon = _qicons.filetypes.xml
##		elif code=='view':
##			self.icon = _qicons.qshot.view
##		elif code=='tfix':
##			self.icon = _qicons.qshot.techFix
##		elif code=='ign':
##			self.icon = _qicons.shotgun.omt
##		elif code=='vwd':
##			self.icon = _qicons.qshot.green_check12
##		else:
##			self.icon = icon or _status_icons(code)
##
##		if not self.icon and code not in ('slap',):
##			print 'WARNING: Missing icon for ' + name
##
##		self.steps = steps
##		self.weight = weight
##
##		self.id = self.__class__.STATUS_IDS
##		self.__class__.STATUS_IDS += 1
##
##		str.__new__(Status2, self.code)
##
##	def __repr__(self):
##		return "{'entity_type': '%s', 'code'='%s', 'id': %i}" % (self.entity_type, self.code, self.id)
##
##	@property
##	def ID(self):
##		return {'entity_type': self.entity_type, 'code': self.code, 'id': self.id}

class Statuses(sdict):
	class NoneStatus(object):
		code = None
		icon = None
		name = None
		steps = None
		weight = 666

	_none = NoneStatus()

	_statuses = [
		('wtg',  'Not Ready'),
		('rdy',  'Ready to Start'),
		('dlvr', 'Delivered'),
		('slap', 'Slap', {'steps': ['comp']}),
		('prw',  'Preview'),
		('prw_apr', 'Preview Approved'),
		('ip',   'In Progress'),
		('hld',  'On Hold'),
	    ('view',  'View'),
	    ('rev',  'To Approval'),
		('apr',  'Approved'),
		('rej',  'Rejected'),
		('cmpt', 'Complete'),
		('tchk', 'TechCheck'),
		('tfix', 'TechFix'),
		('cmpt', 'Complete'),
		('fin',  'Final'),
		('omt',  'Omit'),
		('Omit',  'Omit'),
		('ign',  'Ignore'),
		('vwd',  'Viewed')
	]
	# and then add all steps

	projects = {}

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

##	def __getitem__(self, key):
##		print "Statuses KeyError: '%s'" % key
##		return self._none


##STATUSES2 = Statuses(version=2)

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
_status_defaults = ['wtg','rdy','ip','view', 'rev','apr','rej','tchk', 'tfix', 'fin','hld','omt']

# custom solan status (delivered)
_t = _solan_task_statuses_2 = {'clean': _status_defaults[:],
                               'breakdown':  ['rdy','ip','apr','rej','fin','hld','omt']}
_t['clean'].insert(_t['clean'].index('ip'), 'dlvr')


# pelle slap/prw status
_t = _pelle2_task_statuses_2 = {'render': _status_defaults[:],
                                 'comp': _status_defaults[:]}

_t['comp'].insert(_t['comp'].index('ip'), 'slap')
_t['render'].insert(_t['render'].index('ip'), 'prw')
_t['render'].insert(_t['render'].index('ip'), 'prw_apr')

del(_t)
# ------------------------------------------------------------------------------

"""
SELECT id, projectname, retired, CODE,step, usernames, STATUS FROM task
WHERE  link_type='Asset'
AND step NOT IN ('design', 'sculpt', 'model', 'proxy', 'shapes', 'uv', 'shading', 'texture',
                 'rig', 'facerig', 'customrig', 'skin', 'hair', 'fur', 'cloth', 'sim', 'setdress', 'assembly')
ORDER BY step, projectname, CODE

KNERTEN: 'animready','animpolish','blockpolish'
"""

CONFIG = _(
    # pipeline steps that have footage which can be played in rv
    playable_steps = ['animatic', 'animatic1', 'animatic2', 'animatic3',
                      'layout','block','anim','sim','light','render',CLEAN, 'fx', VFX,'comp',
                      'shoot', 'conform','convert','clean','slap',],
    playable_steps_2 = _(
        knutsen = ('layout', 'block', 'anim', 'sim',  'render', 'comp')),

    page = _(
        default = 'Shot',
    ),
    fps = _(
        default = 24
        ),
    status = _(
        Take = ['wtg', 'rdy', 'ip', 'rev', 'rej', 'apr',
                'processing', 'converted', 'denoised', 'cleanup',
                'fin', 'omt', 'hld'],
        Asset = ['design', 'model', 'layout_ready', 'anim_ready', 'render_ready']
    ),
    tasks = _(
        all = _(
            status = _status_defaults,
            steps = _(
                Asset    = ('design', 'sculpt', 'model', 'proxy', 'shapes',
                            'rig', 'facerig', 'customrig', 'skin',
                            'uv', 'texture', 'shading',
                            'hair', 'fur', 'cloth', 'sim', 'setdress', 'assembly'),
                Sequence = ('animatic', 'animatic1', 'animatic2', 'animatic3',
                            'setup', 'solve', 'layout','block','anim','light','render',CLEAN, 'fx', VFX,'comp'),
                Shot     = ('animatic', 'animatic1', 'animatic2', 'animatic3',
                            'setup', 'solve', 'layout','block','anim',
                            'breakdown','xsheet','shoot', 'conform','convert',
                            'light','render', 'fx', CLEAN, VFX,'slap','comp'),
                Take     = ('anim', 'render', CLEAN)
            )
        ),
        default = _(
            status = _status_defaults,
            steps = _(
                Asset    = ('design', 'model', 'shading', 'rig'),
                Shot     = ('anim', 'light', 'render', 'comp')
            )
        ),

        All = _(
            steps = _(
                Asset = ('design','model','rig'))
        ),

        solan = _(
            steps = _(
                Shot = ('anim', 'light', CLEAN, 'comp')),
            status = _solan_task_statuses_2
        ),
        solan2 = _(
            steps = _(
                Shot = ('animatic2', 'breakdown', 'xsheet', 'anim', 'light','clean', 'comp'),
                Asset = ('design', 'func_rig', 'maipo/aukrust', 'turnaround',
                         'action_pose', 'model', 'block_out', 'sendoff', 'pedri',
                         'john_wright', 'semafor')
                ),

            status = _(
                Shot = ['Ready', 'Shooting', 'Shoot Done',
                        'Converted', 'Argentina', 'Cleaned', 'Comp',
                        'Omit', 'On Hold', 'Final'],
                Task = _solan_task_statuses_2
            ),
        ),
        aukrust_maaneferd = _(
            steps = _(
                Shot = ('layout','anim', 'fx', 'tech', 'light', 'render', 'comp'),
                Asset = ('design', 'proxy', 'model', 'rig',
                         'texture', 'shading', 'mattepaint')
                ),
            status = _solan_task_statuses_2
        ),
        solan2_animatic2 = _(
            steps = _(Shot = ('anim',)),
            status = _solan_task_statuses_2
        ),
        solan2_animatic3 = _(
            steps = _(Shot = ['anim','breakdown'], Sequence = ['anim']),
            status = _solan_task_statuses_2
        ),
        solan2_animatic = _(
            steps = _(Shot = ('anim',)),
            status = _solan_task_statuses_2
        ),

        hakkebakke_pilot = _(
            steps = _(
                Shot = ('anim','cleanup','comp'))
        ),

        pelle2 = _(
            steps = _(
                Shot = ('anim','light','comp')),
            status = _pelle2_task_statuses_2
        ),

        big_buck_bunny = _(
            steps = _(
                Asset = ('design','model','uv','shading','texture','rig', 'facerig', 'customrig','skin'),
                Shot  = ('setup', 'block','anim','light',VFX,'comp')
            )
        ),

        rulletrappen = _(
            steps = _(Asset = ('design', 'model', 'texture', 'shading', 'shapes', 'rig'),
                      Shot  = ('layout','block','anim','light','render','comp'))),

        knutsen = _(
            steps = _(Asset = ('design', 'model', 'proxy', 'texture', 'shading',
                               'shapes', 'rig', 'sim', 'setdress'),
                      Shot  = ('layout', 'block', 'anim', 'sim', 'light', 'render',
                               'fx', 'vfx', 'comp'),
                      Sequence = ('layout', 'anim', 'light', 'render', 'comp')
                      ),

##            status = _(
##                Shot = ['Not Ready', 'Ready', 'Layout', 'Block', 'Anim',
##                        'Light', 'Render', 'Fx', 'Vfx', 'Comp', 'Omit', 'On Hold',
##                        'Final'],
##                )
            ),
        kongsberg_uae = _(
            steps = _(Asset = ('model', 'proxy', 'texture', 'shading', 'rig'),
                      Shot  = ('layout', 'anim', 'light', 'render', 'vfx', 'comp'))
            ),

        idun_mindre_sukker = _(Asset = ('model', 'shading', 'rig', 'fur'))
    ) # end tasks
)

NO_TASKS = ['assetlib','assetlib_demo', 'knutsen_animatic', 'solan2_animatic']
for prj in NO_TASKS:
	CONFIG.tasks[prj] = {'steps': {'Asset': False, 'Shot': False}}
del(NO_TASKS, prj, _solan_task_statuses_2, _pelle2_task_statuses_2, _status_defaults)


# ------------------------------------------------------------------------------

def get_step_icon(step): # decrepate this
	import qshot.icons as qicons
	icons = {
	    'animatic': qicons.qshot.cut,
	    'animatic1': qicons.qshot.cut,
	    'animatic2': qicons.qshot.cut,
	    'animatic3': qicons.qshot.cut,

	    'layout': qicons.tasks.layout_12,
	    'block':  qicons.tasks.block_12,
	    'anim':   qicons.tasks.anim_12,
	    'light':  qicons.tasks.light_12,
	    'render': qicons.tasks.render_12,
	    'fx':     qicons.tasks.fx_12,
	    'vfx':    qicons.tasks.fx_12,
	    'comp':   qicons.tasks.comp_12,
	    'cleanup':qicons.tasks.cleanup_12,
	    'clean':  qicons.tasks.cleanup_12,

	    # asset
	    'design':   qicons.qshot.design,
	    'model':    qicons.qshot.model,
	    'sculpt':   qicons.qshot.sculpt,
	    'proxy':    qicons.qshot.proxy,
	    'texture':  qicons.qshot.texture,
	    'shading':  qicons.qshot.shading,
	    'shapes':   qicons.qshot.shapes,
	    'rig':      qicons.qshot.rig,
	    #'rig_custom':qicons.qshot.rig,
	    'skin':     qicons.qshot.skin,
	    'fur':      qicons.qshot.fur,
	    'sim':      qicons.qshot.fur,
	    'cloth':    qicons.qshot.cloth,

	    # solan2
	    'func_rig':      qicons.qshot.rig,
	    'turnaround':    qicons.qshot.Rotate270AntiClockwise3Green,
	    'maipo/aukrust': qicons.shotgun.rev,
	    'action_pose':   qicons.qshot.action_pose,
	    'sendoff':       qicons.qshot.sendoff,
	    'john_wright':   qicons.qshot.john_wright,
	    'pedri':         qicons.qshot.pedri,
	    'semafor':       qicons.qshot.semafor,
	    'breakdown':       qicons.qshot.breakdown,

	}
	if not step:
		return icons
	return icons.get(step, qicons.shotgun.Task)


##	    ('design', 'func_rig', 'maipo/aukrust', 'turnaround',
##	     'action_pose', 'model', 'block_out', 'john_wright')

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

		if not all([isinstance(x, Step) for x in steps]):
			raise TypeError('Step')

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

if qshot.config.NEW_STYLE_STATUSES:
	def get_statuses(entity_type, projectname, step=''):
		if not entity_type:
			raise ValueError('entity_type')

		if entity_type == 'Task' and projectname not in ('pelle2','solan','solan2'):
			codes = CONFIG.tasks.default.status
			status_list = STATUSES.get_statuses(codes)

		elif entity_type == 'Shot':
			status_list = STATUSES.projects.get(projectname, {}).get('Shot', [])
			if not status_list:
				status_list = get_shot_statuses(projectname)

		elif entity_type=='Task':
			codes = status_list.get(step)
			if codes:
				status_list = STATUSES.get_statuses(codes)
			else:
				# nothing found; return default
				default = CONFIG.tasks.default.status
				status_list = STATUSES.get_statuses(default)

		else:
			STATUSES.projects.setdefault(projectname, sdict())
			status_list = STATUSES.projects[projectname].get('Take', [])
			if not status_list:
				status_list = CONFIG.status.Take
				status_list = make_statuslist(status_list)
				for st in status_list:
					print st, st.code, st.weight, st.progress
				STATUSES.projects[projectname]['Take'] = status_list
			staticmethod
			#status_list = map(Status, CONFIG.status.Take)

		# Annoying bug on knutsen/shot status - fix later
		for i, st in enumerate(status_list):
			if st is None:
				status_list.pop(i)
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


	def get_shot_statuses(projectname):
		status_list = ['wtg', 'rdy']
		status_list.extend(get_steps3('Shot', projectname))
		status_list.extend(['fin', 'omt', 'hld'])
		for i, st in enumerate(status_list):
			if isinstance(st, str):
				status_list[i] = Status(code=st,
			                           name=STATUSES[st].name,
			                           weight=i,
			                           icon=STATUSES[st].icon,
			                           unique=True)
			else:
				status_list[i] = Status(code=st.code,
			                           name=st.name,
			                           weight=i,
			                           icon=st.icon,
			                           unique=True)

		old_range = (0 - len(status_list)+1)
		new_range = (100 - 0)

		progresses = []
		for st in status_list[:-2]:
			progress = (((st.weight - 0) * new_range) / old_range) + 0
			#print st.weight, progress*-1
			#st.progress = progress * -1
			progresses.append(progress * -1)
		progresses.reverse()
		for i, pr in enumerate(progresses):
			status_list[i].progress = pr

		STATUSES.__class__.projects[projectname] = _(Shot = status_list)
		return status_list


	__shot_status_hackshit_FUCK_HOW_UGLY()

	def make_statuslist(status_list):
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
		#-----------------------------------------------------------------------
		old_range = (0 - len(status_list)+3)
		new_range = (100 - 0)

		progresses = []
		for st in status_list[:-2]:
			progress = (((st.weight - 0) * new_range) / old_range) + 0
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

	take_statuses = get_statuses('Take', 'solan2')
	take_statuses2 = get_statuses('Take', 'solan2')
	for i, st in enumerate(take_statuses):
		assert st is take_statuses2[i]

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


