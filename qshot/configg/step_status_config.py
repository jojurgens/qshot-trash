from qshot.lib.dicts import sdict, odict
_ = sdict

CLEAN = 'cleanup'
VFX = 'vfx'

# ------------------------------------------------------------------------------
_status_defaults = ['wtg','rdy','ip','view', 'rev','apr','rej','tchk', 'tfix', 'fin','hld','omt']

# custom solan status (delivered)
_t = _solan_task_statuses_2 = {'clean': _status_defaults[:],
                               'breakdown':  ['SOLAN XSHEET STATUS', 'rdy','ip','apr','rej','fin','hld','omt']}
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

    # STATUS
    status = _(
         default = _(
             Take = ['DEFAULT TAKE STATUS',
                     'rdy', 'ip', 'rev', 'rej', 'apr',
                     'processing', 'converted', 'denoised', 'cleanup',
                     'fin', 'omt', 'hld'],
             Version = ['ip', 'rev', 'rej', 'apr', 'fin', 'Purge', 'Purged'],
             Asset = ['design', 'model', 'layout_ready', 'anim_ready', 'render_ready']
        ),
        solan2 = _(
            Shot = ['SOLAN SHOT STATUS',
                    'Xsheet', 'Shooting', 'Shoot Done', 'Conformed',
                    'Converted', 'Argentina', 'Cleaned', 'Comp',
                    'fin', 'omt', 'hld']
        )
    ),

    # TASKS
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
        # DEFAULT TASKS
        default = _(
            status = _status_defaults,
            steps = _(
                Asset    = ('design', 'model', 'shading', 'rig'),
                Shot     = ('anim', 'light', 'render', 'comp')
            )
        ),

        # PROJECT SPECIFIC TASKS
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
                Shot = ['SOLAN SHOT STATUS',
                        'rdy', 'Shooting', 'Shoot Done',
                        'Converted', 'Argentina', 'Cleaned', 'Comp',
                        'fin', 'omt', 'hld'],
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
                      )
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

#-------------------------------------------------------------------------------

STATUS_CODES_NAMES = [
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

#-------------------------------------------------------------------------------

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