"""
fps:
    default:  24
page:
    default:  Shot
playable_steps:  ['animatic', 'animatic1', 'animatic2', 'animatic3', 'layout', 'block', 'anim', 'sim', 'light', 'render', 'cleanup', 'denoise', 'vfx', 'comp', 'shoot', 'clean', 'slap']
playable_steps_2:
    knutsen:  ('layout', 'block', 'anim', 'sim', 'render', 'comp')
status:
    default:
        Asset:  ['design', 'model', 'layout_ready', 'anim_ready', 'render_ready']
        Movie:  ['missing', 'new', 'in_edit', 'omt']
        Take:  ['rdy', 'ip', 'rej', 'apr', 'Shoot Done', 'Denoised', 'omt', 'hld']
        Version:  ['ip', 'rev', 'rej', 'apr', 'fin', 'omt', 'purge', 'purged']
    solan2:
        Shot:  ['Xsheet', 'Editiorial', 'Shooting', 'Shoot Done', 'Conformed', 'Converted', 'Argentina', 'Cleaned', 'Comp', 'fin', 'omt', 'hld']
tasks:
    knutsen:
        status:
            Task:
                anim:  ['wtg', 'rdy', 'ip', 'view', 'rev', 'apr', 'rej', 'tchk', 'tfix', 'fin', 'hld', 'omt']
                comp:  ['wtg', 'rdy', 'ip', 'view', 'rev', 'apr', 'rej', 'tchk', 'tfix', 'fin', 'hld', 'omt']
                default:  ['wtg', 'rdy', 'ip', 'view', 'rev', 'apr', 'rej', 'tchk', 'tfix', 'fin', 'hld', 'omt']
        steps:
            Asset:  ('design', 'model', 'proxy', 'texture', 'shading', 'shapes', 'rig', 'sim', 'setdress')
            Sequence:  ('layout', 'block', 'anim', 'sim', 'focus', 'light', 'render', 'comp')
            Shot:  ('layout', 'block', 'anim', 'sim', 'focus', 'light', 'render', 'vfx', 'comp')
    solan2:
        status:
            Shot:  ['rdy', 'Shooting', 'Shoot Done', 'Converted', 'Argentina', 'Cleaned', 'Comp', 'fin', 'omt', 'hld']
            Task:
                breakdown:  ['rdy', 'ip', 'apr', 'rej', 'fin', 'omt', 'hld']
                comp:  ['wtg', 'rdy', 'ip', 'view', 'rev', 'apr', 'rej', 'tchk', 'tfix', 'fin', 'hld', 'omt']
                convert:  ['urg', 'ip', 'rej', 'fin', 'omt', 'hld']
                default:  ['wtg', 'rdy', 'ip', 'view', 'rev', 'apr', 'rej', 'tchk', 'tfix', 'fin', 'hld', 'omt']
                editorial:  ['audio_error', 'audio_skip', 'audio_fx', 'edit_error', 'conform_error', 'conform_error_fixed', 'retime', 'merge_shots', 'tv_crowd']
                shoot:  ['wtg', 'rdy', 'ip', 'apr', 'fin', 'omt', 'hld']
                xsheet:  ['urg', 'rdy', 'rev', 'rej', 'fin', 'omt', 'hld']
        steps:
            Asset:  ('design', 'func_rig', 'maipo/aukrust', 'turnaround', 'action_pose', 'model', 'block_out', 'sendoff', 'pedri', 'john_wright', 'semafor')
            Sequence:  ('shoot', 'cleanup', 'vfx', 'comp')
            Shot:  ('animatic', 'xsheet', 'shoot', 'editorial', 'denoise', 'cleanup', 'vfx', 'comp')

"""

from qshot.lib.dicts import sdict, odict
_ = sdict
import step_status_config_2017 as conf2017
import projects.odd as conf_odd
import projects.knerten4 as conf_k4
import projects.elias as conf_elias
import projects.kutoppen as conf_kutoppen
import projects.sabeltann as conf_sabeltann
import projects.knutsen2 as conf_knutsen2
import projects.olsenbanden_2016 as conf_olsen
import projects.test_project as conf_test_project

from projects.old_stuff import _STATUS_DEFAULT, CLEAN, VFX
import projects.old_stuff as old_stuff

CLEAN = 'cleanup'
VFX = 'vfx'
"""
# ------------------------------------------------------------------------------
_STATUS_DEFAULT = ['wtg', 'hand', 'rdy', 'urg', 'ip', 'view', 'rev', 'apr', 'rej',
                   'tchk', 'tfix', 'wish', 'fin', 'smhld', 'hld','omt']

# custom solan status (delivered)
_t = _TASK_STATUS_SOLAN = _(default   = _STATUS_DEFAULT[:],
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
_t['cleanup'].append('smhld')
##_t['comp'].append('smhld')


_TASK_STATUS_KNUTSEN = _(default = _STATUS_DEFAULT[:],
                         anim = _STATUS_DEFAULT[:],
                         comp = _STATUS_DEFAULT[:],
                         offline = ['wtg','rdy','ip','rej','hld','apr','fin'],)
#comp = ['wtg','rdy','ip','view', 'rev','apr','rej',
#       'tchk', 'tfix', 'wish', 'fin','hld','omt'])),

_TASK_STATUS_KNUTSEN.anim.insert(-3, 'wish')
_TASK_STATUS_KNUTSEN.comp.insert(-3, 'wish')
_TASK_STATUS_KNUTSEN.default.insert(-3, 'wish')


_STATUS_DEFAULT_SOLAN3 = ['wtg', 'rdy', 'ip',  'rev', 'rej',
                          'apr', 'fin', 'smhld', 'hld', 'omt']
_t = _TASK_STATUS_SOLAN3 = _(default   = _STATUS_DEFAULT_SOLAN3[:],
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
	_t[step].insert(2, 'urg')
	_t[step].insert(_t[step].index('rev'), 'view')
	_t[step].insert(_t[step].index('fin'), 'wish')


# pelle slap/prw status
_t = _pelle2_task_statuses_2 = {'render': _STATUS_DEFAULT[:],
                                'comp': _STATUS_DEFAULT[:]}

#_t['comp'].insert(_t['comp'].index('ip'), 'slap')
_t['render'].insert(_t['render'].index('ip'), 'prw')
_t['render'].insert(_t['render'].index('ip'), 'prw_apr')
"""

# ------------------------------------------------------------------------------
STEP_STATUS_CONFIG = _(
    # pipeline steps that have footage which can be played in rv
    playable_steps = ['animatic', 'animatic1', 'animatic2', 'animatic3',
                      'layout','block','anim','sim','light','render',CLEAN,
                      'denoise', VFX,'comp','geotrack','plate','mocap',
                      'shoot', 'clean','slap', 'offline', 'color2d',
                      'water','cache_anim','assetsim', 'preview',
                      'clothsim', 'hairsim', 'prep', 'prodlight', 'colkey'],

    playable_steps_2 = _( # @049231
        knutsen = ('layout', 'block', 'anim', 'sim',  'render', 'comp'),
        knerten4 = conf_k4.K4_PIPELINE_STEPS.steps.Shot_playable,
        knerten5 = conf_k4.K4_PIPELINE_STEPS.steps.Shot_playable,
    ),
    page = _(
        default = 'Shot',
    ),

    fps = _(
        default = 24
        ),

    # STATUS
    status = _(
         default = _(
             Take = ['rdy', 'ip', 'rej', 'apr',
                     'Shoot Done', 'Denoised',  'omt', 'hld'],
             Note = ['unread', 'read', 'ip', 'rev', 'apr', 'apr', 'closed'],
             Version = ['ip', 'rev', 'rej', 'apr', 'fin', 'omt',
                        'test', 'purge', 'purged', 'moved'],
             Asset = ['design', 'model', 'look', 'rig', 'wtg', 'rdy', 'ip', 'omt', 'hld','fin'],
             Movie = ['missing', 'new', 'in_edit', 'omt'],
             Sequence = ['wtg', 'rdy', 'ip', 'rev', 'apr', 'wish', 'fin', 'hld', 'paused', 'omt', 'ign'],
             sm_crop = ['wtg', 'rdy', 'rej', 'ip', 'use_cleanup', 'deflickered','autocrop', 'omt', 'hld', 'unknown', 'apr', 'fin']
        ),
        solan2 = _(
            Shot = ['Xsheet', 'Editiorial', 'Shooting', 'Shoot Done', 'Conformed',
                    'Converted', 'Argentina', 'Cleaned', 'Comp',
                    'fin', 'omt', 'hld']
        ),
        hakkebakke = _(
            Asset = ['Design', 'Build', 'Fix', 'Final'],)
    ),

    # TASKS
    tasks = _(
        all = _(
            status = _STATUS_DEFAULT,
            # The following is used to set the weight on each step, so that
            # they're sorted chronologically:
            steps = _( # fixme 2.7.2 - assfx mockup
                Asset    = conf2017.STEP2017.keys(),

                Sequence = ('animatic', 'animatic1', 'animatic2', 'animatic3', 'editorial',
                            'setup', 'solve', 'layout','block','anim','focus',
                            'light','render',CLEAN,  VFX,'comp'),
                Shot     = ('editorial',
                            'edit',
                            'animatic',
                            'animatic1', 'animatic2', 'animatic3',
                            'setup',
                            'solve',
                            'layout',
                            'block',
                            'bgsketch',
                            'projection',
                            'anim',
                            'anim', 'cache_anim', 'water',
                            'stbrd_1','edit_1', 'vfx', 'prep', 'prodlight',
                            'block2d', 'anim2d', 'clean2d', 'color2d', 'bglayout', 'bgcolor',
                            'colkey', 'focus', 'sim', 'assetsim', 'clothsim', 'hairsim',
                            # sm specific
                            'breakdown','xsheet','shoot', 'denoise',
                            # light/render/comp
                            'preview', 'light','render', CLEAN, VFX, 'slap','comp'),

                Cut =      ('shoot', 'anim', 'light','render', CLEAN, 'comp'),
                Take     = ('anim', 'render', CLEAN)
            )
        ),
        # DEFAULT TASKS
        default = _(
            status = _STATUS_DEFAULT,
            steps = _(
                Asset    = ('design', 'model', 'look', 'shapes', 'rig'),
                Shot     = ('animatic', 'editorial', 'layout', 'block', 'anim', 'cache_anim', 'light', 'render', 'comp'),
                Sequence = ('animatic', 'editorial', 'layout', 'block', 'anim', 'cache_anim', 'light', 'render', 'comp'),
                Cut      = ('shoot', 'anim', 'light', 'render', 'comp', 'offline'),
            )
        ),

        # PROJECT SPECIFIC TASKS
        All = _( # this isnt used, is it?
            steps = _(
                Asset = ('design','model','rig'))
        ),
        pode = _(
            steps = _(
                Asset = ('model','rig'))
        ),

        solan  = old_stuff.TASKS_SOLAN1,
        solan2 = old_stuff.TASKS_SOLAN2,
        solan3 = old_stuff.TASKS_SOLAN3,
        hakkebakke = old_stuff.TASKS_HAKKEBAKKE,
        knutsen = old_stuff.TASKS_KNUTSEN,
        odd       = conf_odd.ODD_PIPELINE_STEPS,
        knerten4  = conf_k4.K4_PIPELINE_STEPS,
        knerten5  = conf_k4.K4_PIPELINE_STEPS,
        elias     = conf_elias.ELIAS_PIPELINE_STEPS,
        kutoppen  = conf_kutoppen.PIPELINE_STEPS,
        sabeltann = conf_sabeltann.PIPELINE_STEPS,
        knutsen2  = conf_knutsen2.PIPELINE_STEPS,
        olsenbanden_2016 = conf_olsen.PIPELINE_STEPS,
        olsenbanden_2017 = conf_olsen.PIPELINE_STEPS,
        x = """
        solan = _(
            steps = _(
                Shot = ('denoise', 'cleanup', 'comp')),
            status = _TASK_STATUS_SOLAN
        ),

        solan2 = _(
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
        ),

        solan3 = _(
            status = _(
                Task = _TASK_STATUS_SOLAN3
                ),
            steps = _(
                Asset = ('design', ),
                Sequence = ('xsheet', 'shoot', 'cleanup', 'geotrack',
                            'vfx', 'vfx_3d', 'vfx_sim', 'comp'),
                Shot = ('animatic', 'xsheet', 'shoot', 'editorial', 'denoise',
                        'cleanup', 'geotrack', 'vfx', 'vfx_3d', 'vfx_sim','camshake',
                        'comp', 'textless'),)),


        hakkebakke = _(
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
                Task = old_stuff._TASK_STATUS_SOLAN
            ),
        ),
        knutsen = _(
            steps = _(Asset = ('design', 'model', 'proxy', 'texture', 'shading',
                               'rig', 'sim', 'setdress'),
                      Shot  = ('layout', 'block', 'anim', 'sim', 'focus', 'light',
                               'render', 'vfx', 'comp', 'offline'),
                      Sequence = ('layout', 'block', 'anim', 'sim', 'focus', 'light',
                                  'render', 'comp')
                      ),
            status = _(Task = _TASK_STATUS_KNUTSEN)
            ),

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
            status = old_stuff._TASK_STATUS_SOLAN
        ),

        solan2_animatic2 = _(
            steps = _(Shot = ('anim',)),
            status = _TASK_STATUS_SOLAN
        ),

        solan2_animatic3 = _(
            steps = _(Shot = ['anim','breakdown'], Sequence = ['anim']),
            status = _TASK_STATUS_SOLAN
        ),

        solan2_animatic35 = _(
            steps = _(Shot = ('shoot',)),
            status = old_stuff._TASK_STATUS_SOLAN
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
    """
    ) # end tasks
)

STEP_STATUS_CONFIG.tasks.update(old_stuff.MORE_OLD_PROJECTS)
STEP_STATUS_CONFIG.tasks.qshot_test_project = _(Task=STEP_STATUS_CONFIG.tasks.all)

NO_TASKS = ['assetlib','assetlib_demo', 'knutsen_animatic', 'mayarigs',
            'solan2_animatic2', 'solan2_animatic3', 'solan2_animatic4',
            'qvisten_assets','qvisten_characters']
for prj in NO_TASKS:
	STEP_STATUS_CONFIG['tasks'][prj] = {'steps': {'Asset': False, 'Shot': False}}
del(prj, _STATUS_DEFAULT)

#-------------------------------------------------------------------------------

STATUS_CODES_NAMES = [
    ('wtg',  'Not Ready'),
    ('hand',  'Handout'),
    ('rdy',  'Ready'),
    ('dlvr', 'Delivered'),
    ('slap', 'Slap', {'steps': ['comp']}),
    ('prw',  'Preview'),
    ('prw_apr', 'Preview Approved'),
    ('ip',   'In Progress'),
    ('hld',  'Stopped'),
    ('smhld',  'On Hold'),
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
    ('Omit',  'Omit'), # error, just not risking anything
    ('ign',  'Ignore'),
    ('vwd',  'Viewed'),
    ('urg',  'Urgent'),
    ('shoot_done', 'Shoot Done'),
    ('resized', 'Resized'),
    ('stbrd_1', 'Stboard 1'),
    ('edit_1', 'Edit 1'),
    ('denoised', 'Denoised'),
    ('prv_ip', 'Preview in Progress'),
    ('prv_fin', 'Preview Done'),
    ('pend', 'Pending'),
    ('cloud_pend', 'Cloud Pending'),
    ('cloud_run', 'Cloud Running'),
    ('started', 'Started'),
    ('run', 'Running'),

    ('audio_xsheet_error','Audio/Xsheet Error'),
    ('audio_error','Playback Audio Error'),
    ('audio_fixed','Audio Fixed'),
    ('audio_correct','Audio Correct'),

    ('edit_error','Edit Error'),
    ('conform_error','Conform Error'),
    ('conform_error_fixed','Conform Error Fixed'),
    ('merge_shots', 'Merge Shots'),
    ('split_shots', 'Split Shots'),
    ('retime','Retime'),
    ('length_change','Length Changed'),
    ('tv_crowd','Tv/Crowd'),
    ('missing','Missing'),
    ('new','New'),
    ('in_edit','In Edit'),
    ('wish','Wishlist'),
    ('paused','Paused'),

	('test','Test'),
	('unknown','Unknown'),
	('use_cleanup','Use Cleanup'),
	('deflickered','Deflickered'),
	('autocrop','AutoCrop'),
	('purge','Purge'),
	('purged','Purged'),
	('moved','Moved'),
	('redo','Redo'),
	('anim_ready','Anim Ready'),

    ('unread', 'Unread'),
    ('read', 'Read'),
    ('closed', 'Closed'),
]
#23796 OMT OMIT
#-------------------------------------------------------------------------------

"""
Note: Step/status icons are kind of a mess: there are far too many ways to get them
 - step_status_config.get_step_icon() lists ALL step types and returns qshot.Icon instances
 - info.task_rows() generates qrc resources on the fly
 - icons.getStatusIcon() returns urls for existing qrc icons
"""

def get_step_icon(step):
	"""This will be deprecated. There is a similarly named function in qshot.icons.getStepIcon()"""
	import qshot.icons2 as qicons2
	icons = {
	    'xsheet':   qicons2.qshot.xsheet,

	    'shoot':    qicons2.film.camera_negative,

	    'convert':  qicons2.qshot.processing,
	    'resize':   qicons2.qshot.processing,
	    'denoise':  qicons2.qshot.processing,

	    'layout': qicons2.tasks.layout_12,
	    'block':  qicons2.tasks.block_12,
	    'anim':   qicons2.tasks.anim_12,
	    'prep':   qicons2.qshot.techCheck,
	    'light':  qicons2.tasks.light_12,
	    'prodlight': qicons2.tasks.light_12,
	    'render': qicons2.tasks.render_12,
	    'preview':qicons2.tasks.render_12,
	    'assfx':  qicons2.tasks.fx_12,
	    'assetsim': qicons2.tasks.fx_12,
	    'vfx':    qicons2.tasks.fx_12,
	    'slap':   qicons2.qshot.slap_grey,
	    'comp':   qicons2.tasks.comp_12,
	    'cleanup':qicons2.tasks.cleanup_12,
	    'clean':  qicons2.tasks.cleanup_12,
	    'water':  qicons2.qshot.water,
	    'cache_anim': qicons2.filetypes.document_12,
	    'hairsim': qicons2.qshot.fur,
	    'clothsim':qicons2.qshot.cloth,
	    'colkey':  qicons2.qshot.texture,


	    # asset
	    'design':   qicons2.qshot.design,
	    'model':    qicons2.qshot.model,
	    'sculpt':   qicons2.qshot.sculpt,
	    'mockup':   qicons2.qshot.sculpt,
	    'proxy':    qicons2.qshot.proxy,
	    'mockup':   qicons2.qshot.proxy,
	    'texture':  qicons2.qshot.texture,
	    'shading':  qicons2.qshot.shading,
	    'look':     qicons2.qshot.shading,
	    'shapes':   qicons2.qshot.shapes,
	    'rig':      qicons2.qshot.rig,
	    #'rig_custom':qicons2.qshot.rig,
	    'skin':     qicons2.qshot.skin,
	    'fur':      qicons2.qshot.fur,
	    'sim':      qicons2.qshot.fur,
	    'focus':    qicons2.qshot.focus,
	    'cloth':    qicons2.qshot.cloth,
	    'setdress': qicons2.shotgun.Home,

	    # solan2
	    'func_rig':      qicons2.qshot.rig,
	    'turnaround':    qicons2.qshot.Rotate270AntiClockwise3Green,
	    'maipo/aukrust': qicons2.shotgun.rev,
	    'action_pose':   qicons2.qshot.action_pose,
	    'puppet':        qicons2.qshot.action_pose,
	    'sendoff':       qicons2.qshot.sendoff,
	    'john_wright':   qicons2.qshot.john_wright,
	    'pedri':         qicons2.qshot.pedri,
	    'semafor':       qicons2.qshot.semafor,
	    'breakdown':     qicons2.qshot.breakdown,

	    'pedri_build':   qicons2.qshot.pedri,
	    'qvisten_build': qicons2.qvisten.qvisten_white,

	    'stbrd_1':       qicons2.qshot.storyboard,
	    'stbrd_2':       qicons2.qshot.storyboard,
	    'stbrd_3':       qicons2.qshot.storyboard,
	    'stbrd_3':       qicons2.qshot.storyboard,
	    'vfx_3d':        qicons2.shotgun.Asset,
	    'vfx_sim':       qicons2.tasks.fx_12,
	    'geotrack':      qicons2.qshot.model

	}
	for x in ('block2d','anim2d','clean2d','color2d'):
		icons[x] = qicons2.qshot.design
	for x in ('bglayout','bgsketch','bgcolor'):
		icons[x] = qicons2.qshot.texture
	for x in ('animatic','animatic1','animatic2','animatic3',
	          'editorial','edit','offline','edit_1','edit_2','edit_3'):
		icons[x] = qicons2.qshot.cut

	if not step:
		return icons
	return icons.get(step, qicons2.shotgun.Task)


if __name__=='__main__':
	def print_config(data, level=0):
		tabs = '    ' * level
		if not data:
			return
		if not isinstance(data, (dict, sdict)):
			print data,
		else:
			for k, v in data.items():
				print "\n%s%s: " % (tabs,k),
				print_config(v, level+1)
	print_config(STEP_STATUS_CONFIG)
