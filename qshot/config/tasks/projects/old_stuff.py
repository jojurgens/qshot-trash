from qshot.lib.dicts import sdict, odict
_ = sdict

_STATUS_DEFAULT = ['wtg', 'hand', 'rdy', 'urg', 'ip', 'view', 'rev', 'apr', 'rej',
                   'tchk', 'tfix', 'wish', 'fin', 'smhld', 'hld','omt']
CLEAN = 'cleanup'
VFX = 'vfx'
FX = 'fx'
so1 = _TASK_STATUS_SOLAN = _(default   = _STATUS_DEFAULT[:],
                            comp      = _STATUS_DEFAULT[:],
                            cleanup   = _STATUS_DEFAULT[:],
                            xsheet    = ['urg','rdy','ip','rev','rej','fin','omt','hld'],
                            editorial = ['audio_xsheet_error','audio_error',
                                         'edit_error','conform_error',
                                         'retime','length_change',
                                        'merge_shots','split_shots',
                                        'rev','apr','rej'],
                            shoot     = ['wtg','rdy','ip','apr','fin','omt','hld','smhld'],
                            convert   = ['urg','ip','rej','fin','omt','hld'],
                            breakdown = ['rdy','ip','apr','rej','fin','omt','hld'],
                            offline   = ['wtg','rdy','ip','rej','hld','apr','fin'])
so1['cleanup'].append('smhld')
so1['comp'].append('smhld')
_TASK_STATUS_SOLAN.cleanup.insert(-3, 'wish')
_TASK_STATUS_SOLAN.comp.insert(-3, 'wish')

TASKS_SOLAN1 = _(
    steps = _(
        Shot = ('denoise', 'cleanup', 'comp')),
    status = _TASK_STATUS_SOLAN
)

# ------------------------------------------------------------------------------

TASKS_SOLAN2 = _(
    steps = _(
        Sequence = ('shoot', 'cleanup', 'vfx', 'comp'),
        Shot = ('animatic','xsheet', 'shoot', 'editorial', 'denoise',
                'cleanup', 'vfx', 'comp', 'textless'),#,'shoot','convert'),
        Asset = ('design', 'func_rig', 'maipo/aukrust', 'turnaround',
                 'action_pose', 'model', 'block_out', 'sendoff', 'pedri',
                 'john_wright', 'semafor'),
        #Cut = ('shoot', 'anim', 'light', 'render', CLEAN, 'comp', 'offline'),
        ),

    status = _(
        Shot = ['rdy', 'Shooting', 'Shoot Done',
                'Converted', 'Argentina', 'Cleaned', 'Comp',
                'fin', 'omt', 'hld'],
        Task = _TASK_STATUS_SOLAN
    ),
)

# ------------------------------------------------------------------------------

_STATUS_DEFAULT_SOLAN3 = ['wtg', 'rdy', 'ip',  'rev', 'rej',
                          'apr', 'fin', 'smhld', 'hld', 'omt']
so2 = _TASK_STATUS_SOLAN3 = _(default   = _STATUS_DEFAULT_SOLAN3[:],
                             xsheet    = ['urg','rdy','ip','rev','rej','fin','omt','hld'],
                             geotrack  = ['wtg', 'rdy', 'ip',  'rev', 'rej',
                                          'apr', 'wish', 'fin', 'smhld', 'hld', 'omt'],
                             editorial  = ['audio_xsheet_error','audio_error',
                                           'edit_error','conform_error',
                                           'retime','length_change',
                                           'merge_shots','split_shots',
                                           'rev','apr','rej'],
                             shoot     = ['wtg','rdy','ip','fin','omt','smhld','hld'],
                             vfx_3d    = _STATUS_DEFAULT_SOLAN3[:],
                             vfx_sim    = _STATUS_DEFAULT_SOLAN3[:],
                             camshake   = _STATUS_DEFAULT_SOLAN3[:],
                             comp      = _STATUS_DEFAULT_SOLAN3[:],
                             cleanup   = _STATUS_DEFAULT_SOLAN3[:],
                             vfx       = _STATUS_DEFAULT_SOLAN3[:])

for step in ('cleanup', 'geotrack', 'vfx','vfx_3d', 'vfx_sim', 'comp', 'camshake'):
	so2[step].insert(2, 'urg')
	so2[step].insert(so2[step].index('rev'), 'view')
	so2[step].insert(so2[step].index('fin'), 'wish')

TASKS_SOLAN3 = _(
    status = _(
        Task = _TASK_STATUS_SOLAN3
        ),
    steps = _(
        Asset = ('design', ),
        Sequence = ('xsheet', 'shoot', 'cleanup', 'geotrack',
                    'vfx', 'vfx_3d', 'vfx_sim', 'comp'),
        Shot = ('animatic', 'xsheet', 'shoot', 'editorial', 'denoise',
                'cleanup', 'geotrack', 'vfx', 'vfx_3d', 'vfx_sim','camshake',
                'comp', 'textless'),))

# ------------------------------------------------------------------------------

TASKS_HAKKEBAKKE = _(
    steps = _(
        AssetXXX = ({'code': 'design',                'name': 'Design'},
                    {'code': 'design:concept',           'name': 'Design: Concept',                            'prettyname': 'Concept',                      'shortname': 'Concept',           'substep': True, 'parent_step': 'design'},
                 {'code': 'design:side_view',         'name': 'Design: Side View',                          'prettyname': 'Side View',                    'shortname': 'Side',         'substep': True, 'parent_step': 'design'},
                 {'code': 'design:front_view',        'name': 'Design: Front View',                         'prettyname': 'Front View',                   'shortname': 'Front',        'substep': True, 'parent_step': 'design'},
                 {'code': 'design:rough_head)mech',   'name': 'Design: Rough Head Mech Drawing',            'prettyname': 'Rough Head\nMech Drawing',     'shortname': 'Rgh Head',        'substep': True, 'parent_step': 'design'},

                 {'code': 'sculpt',                   'name': 'Sculpt'},
                 {'code': 'sculpt:1st_volume',        'name': 'Sculpt: 1st volume sculpt',                  'prettyname': '1st Volume\nSculpt',           'shortname': '1 VolSclp',      'substep': True, 'parent_step': 'sculpt'},
                 {'code': 'sculpt:turn_paint_vol',    'name': 'Sculpt: Turnarond paintover Volume',         'prettyname': 'Turn/paintover\nvolume',       'shortname': 'Turn Vol', 'substep': True, 'parent_step': 'sculpt'},
                 {'code': 'sculpt:2nd_volume',        'name': 'Sculpt: 2nd Volume Sculpt',                  'prettyname': '2nd volume\nsculpt',           'shortname': '2 Vol Sculpt',      'substep': True, 'parent_step': 'sculpt'},
                 {'code': 'sculpt:turn_paint_fur',    'name': 'Sculpt: Turnaround paintover fur and teeth', 'prettyname': 'Turn/paintover\nfur & teeth',  'shortname': 'Fur Teeth',         'substep': True, 'parent_step': 'sculpt'},

                 {'code': 'puppet',                   'name': 'Puppet'},
                 {'code': 'puppet:mould',             'name': 'Puppet: Moulding, Casting',                  'prettyname': 'Moulding\nCasting',             'shortname': 'Mould',            'substep': True, 'parent_step': 'puppet'},
                 {'code': 'puppet:costume_design',    'name': 'Puppet: Costume proposition',                'prettyname': 'Costume\nproposition',          'shortname': 'Costume',          'substep': True, 'parent_step': 'puppet'},
                 {'code': 'puppet:armature_design',   'name': 'Puppet: Armature Design',                    'prettyname': 'Armature\nDesign',              'shortname': 'Armature',         'substep': True, 'parent_step': 'puppet'},
                 {'code': 'puppet:color_design_headd','name': 'Puppet: Color reference for head and hands', 'prettyname': 'Color reference\nhead & hands', 'shortname': 'Color head',       'substep': True, 'parent_step': 'puppet'},
                 {'code': 'puppet:paint_head_hand',   'name': 'Puppet: Paint head and hands',               'prettyname': 'Paint\nhead & hands',           'shortname': 'Paint head',       'substep': True, 'parent_step': 'puppet'},
                 ),
        Sequence = ('animatic', 'shoot', 'cleanup', 'vfx', 'comp'),
        Shot     = ('animatic', 'xsheet', 'shoot', 'editorial', 'denoise', 'cleanup', 'vfx', 'comp', 'textless'),
        Asset    = ('design', 'qvisten_build', 'pedri_build'),
        Cut      = ('shoot', CLEAN, 'comp', 'offline'),
        ),

    status = _(
        Shot = ['rdy', 'Shooting', 'Shoot Done',
                'Converted', 'Argentina', 'Cleaned', 'Comp',
                'fin', 'omt', 'hld'],
        Task = _TASK_STATUS_SOLAN
        ),
    )

# ------------------------------------------------------------------------------

_TASK_STATUS_KNUTSEN = _(default = _STATUS_DEFAULT[:],
                         anim = _STATUS_DEFAULT[:],
                         comp = _STATUS_DEFAULT[:],
                         offline = ['wtg','rdy','ip','rej','hld','apr','fin'],)
#comp = ['wtg','rdy','ip','view', 'rev','apr','rej',
#       'tchk', 'tfix', 'wish', 'fin','hld','omt'])),

_TASK_STATUS_KNUTSEN.anim.insert(-3, 'wish')
_TASK_STATUS_KNUTSEN.comp.insert(-3, 'wish')
_TASK_STATUS_KNUTSEN.default.insert(-3, 'wish')

TASKS_KNUTSEN = _(
    steps = _(Asset = ('design', 'model', 'proxy', 'texture', 'shading',
                       'rig', 'sim', 'setdress'),
              Shot  = ('layout', 'block', 'anim', 'sim', 'focus', 'light',
                       'render', 'vfx', 'comp', 'offline'),
              Sequence = ('layout', 'block', 'anim', 'sim', 'focus', 'light',
                          'render', 'comp')
              ),
    status = _(Task = _TASK_STATUS_KNUTSEN)
    )

# ==============================================================================
_pelle2_task_statuses_2 = {'render': _STATUS_DEFAULT[:],
                           'comp': _STATUS_DEFAULT[:]}

#_t['comp'].insert(_t['comp'].index('ip'), 'slap')
_pelle2_task_statuses_2['render'].insert(_pelle2_task_statuses_2['render'].index('ip'), 'prw')
_pelle2_task_statuses_2['render'].insert(_pelle2_task_statuses_2['render'].index('ip'), 'prw_apr')

MORE_OLD_PROJECTS = _(
    stratos_melky = _(
            steps = _(
                Asset = ('model', 'texture', 'shading', 'rig'),
                Shot = ('anim', 'light', 'comp')),
            status = _TASK_STATUS_KNUTSEN
            ),

    amnesty_international = _(
            steps = _(Asset = ('design', 'model', 'proxy', 'texture', 'shading',
                               'shapes', 'rig', 'sim', 'setdress'),
                      Shot  = ('plate', 'anim', 'render', 'vfx', 'comp'),
                      Sequence = ('layout', 'block', 'anim', 'sim', 'focus', 'light', 'render', 'comp')
                      ),
            status = _(Task = _TASK_STATUS_KNUTSEN)
            ),

    aukrust_maaneferd = _(
            steps = _(
                Shot = ('layout','anim', 'vfx', 'tech', 'light', 'render', 'comp'),
                Asset = ('design', 'proxy', 'model', 'rig',
                         'texture', 'shading', 'mattepaint')
                ),
            status = _TASK_STATUS_SOLAN
            ),

##        solan2_animatic2 = _(
##            steps = _(Shot = ('anim',)),
##            status = _TASK_STATUS_SOLAN
##        ),
##
##        solan2_animatic3 = _(
##            steps = _(Shot = ['anim','breakdown'], Sequence = ['anim']),
##            status = _TASK_STATUS_SOLAN
##        ),

    solan2_animatic35 = _(
            steps = _(Shot = ('shoot',)),
            status = _TASK_STATUS_SOLAN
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

    kongsberg_uae = _(
            steps = _(Asset = ('model', 'proxy', 'texture', 'shading', 'rig'),
                      Shot  = ('block', 'anim', 'light', 'render', 'vfx', 'comp'))
            ),

    idun_mindre_sukker = _(Asset = ('model', 'shading', 'rig', 'fur'))
)