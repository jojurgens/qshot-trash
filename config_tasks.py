from qshot.lib.dicts import sdict
_ = sdict
import qshot.qt.icons as _qicons
_status_icons = _qicons.Shotgun().status

CLEAN = 'cleanup'
VFX = 'vfx'

STATUS_IDS = 0

class Status(sdict):
	entity_type = 'Status'
	STATUS_IDS = 0
	def __init__(self, code, name, weight=None, icon=None, steps=None):
		self.code = code
		self.name = name
		self.icon = icon or _status_icons(code)
		self.steps = steps
		self.weight = weight

		self.id = self.__class__.STATUS_IDS
		self.__class__.STATUS_IDS += 1

	def __repr__(self):
		return "{'entity_type': '%s', 'code'='%s', 'id': %i}" % (self.entity_type, self.code, self.id)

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

	_statuses = [
		('wtg',  'Waiting to Start'),
		('rdy',  'Ready to Start'),
		('dlvr', 'Delivered'),
		('slap', 'Slap', {'steps': ['comp']}),
		('prw',  'Preview'),
		('prw_apr', 'Preview Approved'),
		('ip',   'In Progress'),
		('rev',  'To Approval'),
		('apr',  'Approved'),
		('rej',  'Rejected'),
		('cmpt', 'Complete'),
		('fin',  'Final'),
		('finfin','Really Final'),
		('hld',  'On Hold'),
		('omt',  'Omit')
	]


	def __init__(self, statuses=None):
		statuses =  statuses or self._statuses
		self._status_by_code, self._status_by_name, self._status_by_weight = {}, {}, []
		for i, s in enumerate(statuses):
			kwargs = len(s)==3 and s[2] or {}
			s = Status(code=s[0], name=s[1], weight=i+1, **kwargs)
			self._status_by_code[s.code] = s
			self._status_by_name[s.name] = s
			self._status_by_weight.append(s)

		self.__dict__.update(self._status_by_code)
		self.__dict__.update(self._status_by_name)

	def get_statuses(self, statuses):
		return [getattr(self, st) for st in statuses]

	def get(self, key, default=None):
		if default is None:
			default = self._none
		return self.__dict__.get(key, default)


STATUSES = Statuses()

# ------------------------------------------------------------------------------
_status_defaults = ['wtg','rdy','ip','rev','apr','rej','cmpt','fin','hld','omt']

# custom solan status (delivered)
_t = _solan_task_statuses_2 = {'clean': _status_defaults[:]}
_t['clean'].insert(_t['clean'].index('ip'), 'dlvr')


# pelle slap/prw status
_t = _pelle2_task_statuses_2 = {'render': _status_defaults[:],
                                 'comp': _status_defaults[:]}

_t['comp'].insert(_t['comp'].index('ip'), 'slap')
_t['render'].insert(_t['render'].index('ip'), 'prw')
_t['render'].insert(_t['render'].index('ip'), 'prw_apr')

del(_t)
# ------------------------------------------------------------------------------


CONFIG = _(
    # pipeline steps that have footage which can be played in rv
    playable_steps = ['animatic', 'animatic1', 'animatic2', 'animatic3',
                      'layout','block','anim','light','render',CLEAN, VFX,'comp'],
    page = _(
        default = 'Shot',
    ),
    fps = _(
        default = 24
        ),
    tasks = _(
        default = _(
            status = _status_defaults,
            steps = _(
                Asset    = ('design', 'model', 'shading', 'rig'),
                Sequence = ('anim', 'light','comp'),
                Shot     = ('anim', 'light', VFX, 'comp')
            )
        ),
        solan = _(
            steps = _(
                Shot = ('anim', CLEAN, 'comp')),
            status = _solan_task_statuses_2
        ),

        pelle2 = _(
            steps = _(
                Shot = ('anim','light','comp')),
            status = _pelle2_task_statuses_2
        ),

        rulletrappen = _(
            steps = _(Shot = ('layout','block','anim','light','comp'))),

        knutsen = _(
            steps = _(Asset = ('design', 'model', 'shading', 'shapes', 'rig',
                               'skin', 'fur', 'cloth'),
                      Shot  = ('layout', 'block', 'anim', 'light', 'render',
                               'vfx', 'comp')
                      ))
    ) # end tasks
)

del(_solan_task_statuses_2, _pelle2_task_statuses_2, _status_defaults)


# ------------------------------------------------------------------------------

def get_step_icon(step): # decrepate this
	import qshot.qt.icons as qicons
	icons = {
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
	    'shading':  qicons.qshot.shading,
	    'shapes':   qicons.qshot.shapes,
	    'rig':      qicons.qshot.rig,
	    'skin':     qicons.qshot.skin,
	    'fur':      qicons.qshot.fur,
	    'cloth':    qicons.qshot.cloth,
	}
	return icons.get(step, qicons.shotgun.Task)


class Step(Status):
	entity_type = 'Step'
	STEP_IDS = 0
	def __init__(self, code):
		self.code = code
		self.name = code.capitalize()
		self.icon =  get_step_icon(code)

		self.id = self.__class__.STEP_IDS
		self.__class__.STEP_IDS += 1


class Steps(sdict):
	class NoneStep(object):
		code = None
		icon = None
		name = None
	_none = NoneStep()

	__things = [
	    # Seq/scene/shot
	    'animatic', 'animatic1', 'animatic2', 'animatic3',
	    'layout','block','anim','light','render',CLEAN, VFX,'comp',

	    # asset
	    'design', 'model', 'shapes', 'uv', 'shading', 'texture',
	    'rig', 'skin', 'fur', 'cloth']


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


STEPS = Steps()


def get_steps(entity_type, projectname, playable=False):
	if not entity_type and not projectname:
		return STEPS.all()

	steps = CONFIG.tasks.get(projectname,{}).get('steps', {}).get(entity_type)
	if not steps:
		steps = CONFIG.tasks['default'].get('steps', {}).get(entity_type, [])
	if playable:
		steps = [s for s in steps if s in CONFIG.playable_steps]
	return steps

def get_steps2(entity_type, projectname, playable=False):
	steps = get_steps(entity_type, projectname, playable)
	return [STEPS[st] for st in steps]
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







def get_artists(entity_type, projectname, step):
	return CONFIG.tasks.get(projectname,{}).get('assignees', {}).get(step)

def get_statuses(entity_type, projectname, step):
	if projectname not in ('pelle2','solan'):
		codes = CONFIG.tasks.default.status
		return STATUSES.get_statuses(codes)

	status = CONFIG.tasks.get(projectname, {}).get('status', {})
	codes = status.get(step)
	if codes:
		return STATUSES.get_statuses(codes)

	# nothing found; return default
	default = CONFIG.tasks.default.status
	return STATUSES.get_statuses(default)

if __name__=='__main__':
	all_statuses  = get_statuses('', '',  '')
	all_steps  = get_steps('', '',  '')
	solan_clean  = get_statuses('Shot', 'solan',  CLEAN)
	solan_comp   = get_statuses('Shot', 'solan',  'comp')
	pelle_anim   = get_statuses('Shot', 'pelle2', 'anim')
	pelle_render = get_statuses('Shot', 'pelle2', 'render')
	pelle_comp   = get_statuses('Shot', 'pelle2', 'comp')

	bbb_comp = get_statuses('Shot', 'bigbuckbunny', 'design')
	bbb_comp = get_statuses('Shot', 'bigbuckbunny', 'comp')
	1


