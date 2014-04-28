from qshot.lib.dicts import sdict
_ = sdict
import qshot.qt.icons as _qicons
_status_icons = _qicons.Shotgun().status

CLEAN = 'clean'
VFX = 'fx'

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
		self.__class__.STATUS_IDS = self.STATUS_IDS+1

	def __repr__(self):
		return "{'entity_type': '%s', 'code'='%s', 'id': %i}" % (self.entity_type, self.code, self.id)

	@property
	def ID(self):
		return {'entity_type': self.entity_type, 'code': self.code, 'id': self.id}



class NoneStatus(object):
	code = None
	icon = None
	name = None
	steps = None
	weight = 666


class Statuses(sdict):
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
    page = _(
        default = 'Shot',
    ),
    fps = _(
        default = 24
        ),
    tasks = _(
        default = _(
            status = _status_defaults
        ),
        solan = _(
            steps = _(
                Shot = ('layout','block','anim','light', CLEAN, VFX, 'comp')),

            status = _solan_task_statuses_2,

            assignees = _(
                # SOLAN TASK ASSIGNEES
                clean  =['Maldito Chroma'],
                fx     = ['Martin Skarbo',
                          'Markus Bruland',
                          'Morten Overlie',
                          'Raymond Kreppene',
                          'Frode Mohrsen'],
                comp   = ['Even Holte',
                          'Heidi Dahle',
                          'Steven Elvesaeter',
                          'Johan Leuf',
                          'Daan Spruijt',
                          'Fredrik Fottland']
            )
        ),

        pelle2 = _(
            steps = _(
                Shot = ('layout','block','anim','light','vfx','render','comp')),

            status = _pelle2_task_statuses_2,

            assignees = _(
                # PELLE TASK ASSIGNEES
                layout = ['Dani Sappa', 'Hilde Digernes', 'Will Asshurt', 'Yaprak Moreli', 'Morten Overlie'],
                block  = ['Dani Sappa', 'Hilde Digernes', 'Will Asshurt', 'Yaprak Moreli', 'Morten Overlie'],
                anim   = ['Dani Sappa', 'Hilde Digernes', 'Will Asshurt', 'Yaprak Moreli', 'Morten Overlie'],
                vfx    = ['Daan Spruijt', 'Martin Skarbo', 'Markus Bruland'],
                light  = ['Raymond Kreppene', 'Frode Mohrsen', 'Thomas Smestad','Rune Spaans','Fredrik Fottland'],
                render = [],
                comp  = ['Andreas Berg',
                         'Are Austnes',
                         'Daan Spruijt',
                         'Even Holte',
                         'Heidi Dahle',
                         'Mehmet Ozdemir',
                         'Knut Svanes',
                         'Steven Elvesaeter',
                         'Raymond Kreppene',
                         'Rune Spaans',
                         'Thomas Smestad',
                         'Fredrik Fotland']


            )
        )
    )
)

del(_solan_task_statuses_2, _pelle2_task_statuses_2, _status_defaults)


# ------------------------------------------------------------------------------

def get_steps(entity_type, projectname):
	steps = CONFIG.tasks.get(projectname,{}).get('steps', {}).get(entity_type)
	if steps:
		return steps

def get_step_icon(step):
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
	    'clean':  qicons.tasks.cleanup_12
	}
	return icons[step]

def get_artists(entity_type, projectname, step):
	return CONFIG.tasks.get(projectname,{}).get('assignees', {}).get(step)

def get_statuses(entity_type, projectname, step):
	if projectname not in ('pelle2','solan'):
		return CONFIG.tasks.default.status

	status = CONFIG.tasks.get(projectname, {}).get('status', {})
	codes = status.get(step)
	if codes:
		return STATUSES.get_statuses(codes)

	# nothing found; return default
	default = CONFIG.tasks.default.status
	return STATUSES.get_statuses(default)

if __name__=='__main__':
	solan_clean = get_statuses('Shot', 'solan',  CLEAN)
	solan_comp = get_statuses('Shot',  'solan',  'comp')
	pelle_anim = get_statuses('Shot',  'pelle2', 'anim')
	pelle_render = get_statuses('Shot','pelle2', 'render')
	pelle_comp = get_statuses('Shot',  'pelle2', 'comp')

	bbb_comp = get_statuses('Shot',  'bigbuckbunny', 'comp')
	1


