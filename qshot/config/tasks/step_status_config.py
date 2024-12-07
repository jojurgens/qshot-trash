"""
Defines the central configuration for steps and statuses used in the QShot pipeline.

It aggregates configurations from various project-specific
modules and defines the overall `STEP_STATUS_CONFIG`, which includes
playable steps, GUI names, hidden steps, statuses, and tasks.

- **Purpose:** Central configuration module that defines the steps and statuses for the pipeline. It aggregates configurations from various project-specific modules.
- **Responsibilities:**
  - Defines global `STEP_STATUS_CONFIG`.
  - Specifies playable steps, GUI names, hidden steps, and minimal width steps.
  - Merges project-specific configurations.
  - Provides the `get_step_icon` function to retrieve icons for steps.

- `get_step_icon` is a helper function that returns icons for steps based on the step name.

- `STATUS_CONFIG`:
  List of status definitions with codes, names, and icons.

`STEP_STATUS_CONFIG` is a dict that contains the following
keys:
- `playable_steps`: List of steps that have footage that can be played in RV.
- `playable_steps_2`: Dict of project-specific playable steps.
- `cache_steps`: Dict of cache steps.
- `step_gui_names`: Dict of GUI display names used in asset/shot/seq columns and task filters box.
- `shotlist_steps_hidden`: Dict of shot steps that are hidden in the shotlist.
- `shotlist_steps_minimal_width`: Dict of shot steps that are hidden in the shotlist.
- `taskfilter_steps_hidden`: Dict of task filter steps that are hidden.
- `page`: Dict of page settings.
- `fps`: Dict of FPS settings.
- `status`: Dict of status settings.
- `tasks`: Dict of task settings.

"""

from qshot.lib.dicts import sdict
_ = sdict
from qshot.config.tasks import step_status_config_2017 as conf2017
from qshot.config.tasks.projects import odd as conf_odd
from qshot.config.tasks.projects import knerten4 as conf_k4
from qshot.config.tasks.projects import elias as conf_elias
from qshot.config.tasks.projects import kutoppen as conf_kutoppen
from qshot.config.tasks.projects import sabeltann as conf_sabeltann
from qshot.config.tasks.projects import kardemommeby as conf_kardemommeby
from qshot.config.tasks.projects import heltsuper as conf_heltsuper
from qshot.config.tasks.projects import aukrustdoku as conf_aukrust_doku
from qshot.config.tasks.projects import reven as conf_reven
from qshot.config.tasks.projects import knutsen2 as conf_knutsen2
from qshot.config.tasks.projects import kutoppen2 as conf_kutoppen2
from qshot.config.tasks.projects import kutoppen3 as conf_kutoppen3
from qshot.config.tasks.projects import olsenbanden_2016 as conf_olsen
from qshot.config.tasks.projects import kajsakavat as conf_kajsakavat
from qshot.config.tasks.projects import bukkene as conf_bukkene
from qshot.config.tasks.projects import pusling as conf_pusling
from qshot.config.tasks.projects import spermageddon as conf_spermageddon
from qshot.config.tasks.projects import sabeltann2 as conf_sabeltann2
from qshot.config.tasks.projects import fullgass as conf_fullgass
from qshot.config.tasks.projects import test_project as conf_test_project
from qshot.config.tasks.projects.old_stuff import _STATUS_DEFAULT, CLEAN
from qshot.config.tasks.projects import old_stuff as old_stuff

# ------------------------------------------------------------------------------
STEP_STATUS_CONFIG = _(
    # pipeline steps that have footage which can be played in rv
    playable_steps = [
		'animatic', 'animatic1', 'animatic2', 'animatic3', 'animatic2d',
		'layout','block','anim','anim2d','sim','light','render',CLEAN,
		'denoise', 'comp','geotrack','plate','mocap',
		'shoot', 'clean','slap', 'offline', 'color2d', 'anim2d' ,
		'water','cache_anim','assetsim', 'preview', 'previz', 'cache_previz',
		'clothsim', 'fursim', 'hairsim', 'prep', 'prodlight', 'colkey',
		 'crowdsim', 'animcache', 'slaprender', 'cfxsim', 'lightprep', 'fx', 'vfx'
	],

    playable_steps_2 = _( # @049231
        knutsen = ('layout', 'block', 'anim', 'sim',  'render', 'comp'),
        knerten4 = conf_k4.K4_PIPELINE_STEPS.steps.Shot_playable,
        knerten5 = conf_k4.K4_PIPELINE_STEPS.steps.Shot_playable,
    ),
	cache_steps = {
		'default': ['animcache', 'cfxsim', 'slaprender', 'vfx', 'fx'],
	},

	step_gui_names = {
		# gui display names used in asset/shot/seq columns and task filters box
		'cache_anim': 'CacheAnim',
		'animcache':  'Cache',
		'assembly':   'Assmbl',
		'lightprep':  'LPrep',
		'crowdsim':   'Crowd',
		'assetsim':   'AssetSim',
		'cfxsim':     'CfxSim',
		'slaprender': 'Slap',
	},
	shotlist_steps_hidden={
		# shot steps that we'll hide in shotlist
		'default':      (
			'cache_previz', 'resize', 'denoise', 'offline', 'slap', 'xsheet',
			'convert'
		),
		'knutsen':      ('block',),
		'knerten':      ('shoot', 'layout'),
		'kardemommeby': ('animatic', 'cache_previz', 'previz', 'plate'),
		'sabeltann':    ('assetsim', 'vfx', 'clothsim', 'hairsim', 'preview'),
		'spermageddon': ('animatic',),
		'bukkene':      ('animatic',),
		# 'sabeltann2': ('cache_anim', 'animcache', 'slaprender', 'preview'),
	},
	shotlist_steps_minimal_width={
		# shot steps that we'll hide in shotlist
		'default': ('cache_anim', 'animcache', 'slaprender', 'preview'),
	},

	taskfilter_steps_hidden={
		'solan':        ('animatic', 'resize', 'denoise'),
		'sabeltann':    ('animatic', 'editorial'),
		'knerten5':     ('animatic', 'editorial', 'slap'),
		'knerten':      ('animatic', 'shoot', 'layout'),
		'spermageddon': ('animatic',),
		'spermageddon': ('animatic',)
	},

    page = _(
        default = 'Shot',
    ),

    fps = _(
        default = 24
        ),

    # STATUS
    status = _(
         default = _(
             Asset        = ['design', 'model', 'look', 'rig', 'wtg', 'rdy', 'ip', 'omt', 'hld', 'fin'],
             Sequence     = ['wtg', 'rdy', 'ip', 'rev', 'apr', 'wish', 'fin', 'hld', 'paused', 'omt', 'ign'],
             Take         = ['rdy', 'ip', 'rej', 'apr', 'fin', 'omt', 'hld'],
             Slate        = ['new', 'wtg', 'rdy', 'hld', 'ip', 'tfix', 'tchk', 'apr', 'fin', 'omt', 'rej', 'purge'],
             SmLightSetup = ['rdy', 'ip', 'rej', 'apr', 'fin', 'omt', 'hld'],
             Note         = ['unread', 'read', 'ip', 'rev', 'apr', 'apr', 'closed'],
             Version      = ['ip', 'rev', 'rej', 'apr', 'fin', 'omt',
							 'test', 'purge', 'purged', 'moved', 'deleted'],
             Movie        = ['missing', 'new', 'in_edit', 'omt'],
             sm_crop      = ['wtg', 'rdy', 'rej', 'ip', 'use_cleanup', 'deflickered','autocrop', 'omt', 'hld', 'unknown', 'apr', 'fin'],

			 # TaskWork statuses:
			 #     rev - submitted
			 #     chk - review - being checked by linje, so no further changes allowed
			 #     rej - rejected
			 #     apr - approved
			 #     ign - ignore
             TaskWork     = ['none', 'rev', 'chk', 'rej', 'apr', 'ign'],
             Taskwork     = ['none', 'rev', 'chk', 'rej', 'apr', 'ign'], # stupid capitalize bug somewhere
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
            steps = _(
                # Absolutely ALL steps on each entity type
                Asset    = list(conf2017.STEP2017.keys()),

                #Sequence = ('animatic', 'animatic1', 'animatic2', 'animatic3', 'editorial',
                #            'setup', 'solve', 'layout','block','anim','focus',
                #            'light', 'lightprep', 'render',CLEAN,  VFX,'comp'),
                Slate = ('shoot', 'denoise', 'roto', 'cleanup'),
                Shot     = ('editorial',
                            'assembly',
                            'edit',
                            'animatic',
                            'animatic1', 'animatic2', 'animatic3',
                            'setup', 'solve',
                            'previz', 'cache_previz',
                            'breakdown', 'xsheet','shoot', 'denoise',
                            'layout',
                            'block',
                            'bgsketch', 'projection',
                            'anim',
                            'cache_anim', 'animcache', 'water', 'slaprender',
                            'prep', 'prodlight',
                            #'block2d', 'anim2d', 'clean2d', 'color2d', 'bglayout', 'bgcolor',
                            'colkey', 'focus',
                            'cfx', 'sim', 'assetsim', 'cfxsim', 'clothsim', 'hairsim', 'crowdsim',
                            'vfx', 'fx',

                            # light/render/comp
                            'preview', 'light', 'lightprep', 'render', CLEAN, 'slap','comp'
							),

                Cut =      ('shoot', 'anim', 'light','render', CLEAN, 'comp'),
                Take     = ('anim', 'render', CLEAN),
                Element  = ('design', 'production', 'make_nice')
            )
        ),

        # DEFAULT TASKS
        default = _(
            status = _STATUS_DEFAULT,
            steps = _(
                Asset = (
					'design',
					'model',
					'look',
					'cloth',
					'groom',
					'shapes',
					'assfx',
					'rig',
					'setdress',
				),
                Slate    = ('shoot',),# 'denoise', 'roto', 'cleanup', 'prep'),#('setup', 'trackers', 'light', 'shoot', 'denoise', 'roto', 'cleanup', 'prep'),
                Shot     = ('animatic', 'editorial', 'layout', 'block', 'anim', 'cache_anim', 'assetsim', 'fx', 'light', 'render', 'comp'),
                Sequence = ('layout', 'block', 'anim', 'cache_anim', 'assetsim', 'fx', 'light', 'render', 'comp'),
                Cut      = ('shoot', 'anim', 'light', 'render', 'comp', 'offline'),
            )
        ), # end default task steps

        # PROJECT SPECIFIC TASKS
        All = _( # this isnt used, is it?
            steps = _(
                Asset = ('design','model','rig'))
        ),

        solan              = old_stuff.TASKS_SOLAN1,
        solan2             = old_stuff.TASKS_SOLAN2,
        solan3             = old_stuff.TASKS_SOLAN3,
        hakkebakke         = old_stuff.TASKS_HAKKEBAKKE,
        knutsen            = old_stuff.TASKS_KNUTSEN,
        odd                = conf_odd.ODD_PIPELINE_STEPS,
        knerten4           = conf_k4.K4_PIPELINE_STEPS,
        knerten5           = conf_k4.K4_PIPELINE_STEPS,
        elias              = conf_elias.ELIAS_PIPELINE_STEPS,
        kutoppen           = conf_kutoppen.PIPELINE_STEPS,
        sabeltann          = conf_sabeltann.PIPELINE_STEPS,
		kardemommeby       = conf_kardemommeby.PIPELINE_STEPS,
		heltsuper          = conf_heltsuper.PIPELINE_STEPS,
		aukrustdoku        = conf_aukrust_doku.PIPELINE_STEPS,
        reven              = conf_reven.PIPELINE_STEPS,
        knutsen2           = conf_knutsen2.PIPELINE_STEPS,
        kutoppen2          = conf_kutoppen2.PIPELINE_STEPS,
        kutoppen3          = conf_kutoppen3.PIPELINE_STEPS,
        olsenbanden_2016   = conf_olsen.PIPELINE_STEPS,
        olsenbanden_2017   = conf_olsen.PIPELINE_STEPS,
        qshot_test_project = conf_test_project.PIPELINE_STEPS,
        kajsakavat         = conf_kajsakavat.PIPELINE_STEPS,
        pusling            = conf_pusling.PIPELINE_STEPS,
        spermageddon       = conf_spermageddon.PIPELINE_STEPS,
        sabeltann2         = conf_sabeltann2.PIPELINE_STEPS,
        fullgass           = conf_fullgass.PIPELINE_STEPS,
        bukkene            = conf_bukkene.PIPELINE_STEPS,
    ) # end tasks
) ## STEP_STATUS_CONFIG.tasks.sabeltann2.status.Task.editorial

STEP_STATUS_CONFIG.tasks.update(old_stuff.MORE_OLD_PROJECTS)
STEP_STATUS_CONFIG.tasks.all.steps.Sequence = STEP_STATUS_CONFIG.tasks.all.steps.Shot

NO_TASKS = ['assetlib','assetlib_demo', 'knutsen_animatic', 'mayarigs',
            'solan2_animatic2', 'solan2_animatic3', 'solan2_animatic4',
            'qvisten_assets', 'qvisten_characters', 'momme']
for prj in NO_TASKS:
	STEP_STATUS_CONFIG['tasks'][prj] = {'steps': {'Asset': False, 'Shot': False, 'Sequence': False,}}
del(prj, _STATUS_DEFAULT)

#-------------------------------------------------------------------------------


STATUS_CONFIG = [
    ['wtg',        'Not Ready',           'qicons.qshot.waiting_to_start'],
    ['hand',       'Handout',             'qicons.qshot.handout'],
    ['rdy',        'Ready',               'qicons.shotgun.rdy'],
    ['dlvr',       'Delivered',           'qicons.shotgun.dlvr'],
    ['slap',       'Slap',                {'icon': 'qicons.qshot.handout',  'steps': ['comp']}],
    ['prw',        'Preview',             'qicons.shotgun.prw'],
    ['prw_apr',    'Preview Approved',     'qicons.shotgun.prw_apr'],
    ['urg',        'Urgent',              'qicons.qshot.urgent'],
    ['ip',         'In Progress',         'qicons.qshot.sg_ip_yellow'],
    ['wait',       'Wait',                'qicons.shotgun.hld'],
    ['rsum',       'Resume',              'qicons.qshot.resume'],
    ['prv_ip',     'Preview in Progress', 'qicons.shotgun.prw'],
    ['prv_fin',    'Preview Done',        'qicons.shotgun.prw_apr'],
    ['pend',       'Pending',             'qicons.apps.qube_grey'],
    ['cloud_pend', 'Cloud Pending',       'qicons.qshot.cloud_pend'],
    ['cloud_run',  'Cloud Running',       'qicons.qshot.cloud_run'],
    ['started',    'Started',             'qicons.apps.qube_green_dot'],
    ['run',        'Running',             'qicons.apps.qube'],
    ['view',       'View',                'qicons.qshot.tv'],
    ['rev',        'To Approval',         'qicons.shotgun.rev'],
    ['apr',        'Approved',            'qicons.shotgun.apr'],
    ['rej',        'Rejected',            'qicons.shotgun.rej'],
    ['cmpt',       'Complete',            'qicons.shotgun.cmpt'],
    ['tchk',       'TechCheck',           'qicons.qshot.techCheck'],
    ['tchk',       'TechCheck',           'qicons.qshot.techCheck'],
    ['tfix',       'TechFix',             'qicons.qshot.techFix'],
    ['wish',       'Wishlist',            'qicons.qshot.wish'],
    ['fin',        'Final',               'qicons.shotgun.fin'],
    ['omt',        'Omit',                'qicons.shotgun.omt'],
    ['Omit',       'Omit',                'qicons.shotgun.omt'], # error, just not risking anything
    ['ign',        'Ignore',              'qicons.shotgun.omt'],

    ['hld',        'On Hold',             'qicons.qshot.paused'], # hld & smhld are the same!
    ['hld2',       'On Hold',             'qicons.qshot.paused'], # hld & smhld are the same!
    ['paused',     'On Hold',             'qicons.qshot.paused'], # hld & smhld are the same!
    ['smhld',      'On Hold',             'qicons.shotgun.hld'], # hld & smhld are the same!

    ['stop',       'Stopped',             'qicons.qshot.stop'],

    ['vwd',        'Viewed',              'qicons.qshot.green_check12'],
    ['shoot_done', 'Shoot Done',          'qicons.qshot.sg_task'],
    ['resized',    'Resized',             'qicons.qshot.sg_task'],
    ['denoised',   'Denoised',            'qicons.qshot.sg_task'],

    ['stbrd_1',        'Stboard 1', ''],
    ['edit_1',         'Edit 1'   , ''],
    ['audio_xsheet_error','Audio/Xsheet Error',    'qicons.qshot.audio_error'],
    ['audio_error',    'Playback Audio Error',     'qicons.qshot.audio_skip'],
    ['audio_fixed',    'Audio Fixed',              'qicons.qshot.audio_fx'],
    ['audio_correct',  'Audio Correct', ''],
    ['edit_error',     'Edit Error',               'qicons.qshot.edit_error'],
    ['conform_error',  'Conform Error',            'qicons.qshot.conform_error'],
    ['conform_error_fixed','Conform Error Fixed',  'qicons.qshot.conform_error_fixed'],
    ['merge_shots',    'Merge Shots',              'qicons.qshot.shot_merge'],
    ['split_shots',    'Split Shots',              'qicons.qshot.shot_split'],
    ['retime',         'Retime',                   'qicons.qshot.shot_retime'],
    ['length_change',  'Length Changed',           'qicons.qshot.shot_length_change'],
    ['tv_crowd',       'Tv/Crowd',                 ''], # qicons.qshot.tv_crowd

    ['missing',       'Missing',         ''], #'qicons.qshot.movie_missing'],
    ['new',           'New',             'qicons.icons.star'],
    ['in_edit',       'In Edit',         'qicons.qshot.edit_error'],

	['test',          'Test',            'qicons.qshot.watermark'],
	['unknown',       'Unknown',         'qicons.icons.questionmark'],
	['use_cleanup',   'Use Cleanup',     'qicons.tasks.cleanup_12'],
	['deflickered',   'Deflickered',     'qicons.qshot.focus'],
	['autocrop',      'AutoCrop',        'qicons.actions.crop_darkbg'],
	['purge',         'Purge',           'qicons.actions.kill'],
	['deleted',       'Deleted',         'qicons.actions.trash'],
	['purged',        'Purged',          'qicons.actions.kill'],
	['moved',         'Moved',           'qicons.actions.move_files'],
	['redo',          'Redo',            'qicons.actions.redo_red'],
	['resubmit',      'Resubmit',        'qicons.actions.redo_red'],
	['anim_ready',    'Anim Ready',      'qicons.icons.very_happy'],

    ['unread',        'Unread',          'qicons.icons.star'], # note
    ['read',          'Read',            'qicons.gui.checkbox_12_grey'], # note
    ['closed',        'Closed',          'qicons.actions.lock'], # note

	# TaskWork
    ['check',       'Check',             'qicons.qshot.techCheck'],
    ['fix',         'Fix',               'qicons.qshot.techFix'],
    ['move',        'Move',              'qicons.shotgun.dlvr'],

	# taskworks
	['chk', 'Review', 'qicons.qshot.green_check12']

]



"""
Note: Step/status icons are kind of a mess: there are far too many ways to get them
 - step_status_config.get_step_icon() lists ALL step types and returns qshot.Icon instances
 - info.task_rows() generates qrc resources on the fly
 - icons.getStatusIcon() returns urls for existing qrc icons
"""

def get_step_icon(step):
	"""There is a similarly named function in qshot.icons.getStepIcon()"""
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
	    'anim2d': qicons2.qshot.design,
	    'prep':   qicons2.qshot.techCheck,

	    'lightprep':  qicons2.tasks.light_12,
	    'light':      qicons2.tasks.light_12,
	    'prodlight':  qicons2.tasks.light_12,

	    'slaprender': qicons2.tasks.render_12, #qtawesome.icon('ei.asl'), #qicons2.qshot.slap, hmmm...
	    'render':     qicons2.tasks.render_12,
	    'preview':    qicons2.tasks.render_12,
	    'assfx':      qicons2.tasks.fx_12,

	    'assetsim': qicons2.tasks.fx_12,
	    'cfxsim': qicons2.tasks.fx_12,
	    'vfx':    qicons2.tasks.fx_12,
	    'fx':     qicons2.tasks.fx_12,
	    'slap':   qicons2.qshot.slap,
	    'comp':   qicons2.tasks.comp_12,
	    'cleanup':qicons2.tasks.cleanup_12,
	    'clean':  qicons2.tasks.cleanup_12,
	    'water':  qicons2.qshot.water,
	    'cache_anim': qicons2.filetypes.document_12,
	    'animcache':  qicons2.filetypes.document_12,

	    'cache_previz': qicons2.filetypes.document_12,
	    'hairsim': qicons2.qshot.fur,
	    'clothsim':qicons2.qshot.cloth,
	    'colkey':  qicons2.qshot.texture,
	    'crowd':   qicons2.qshot.action_pose,
	    'crowdsim':qicons2.qshot.action_pose,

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
	    'fursim':   qicons2.qshot.fur,
	    'groom':    qicons2.qshot.fur,
	    'sim':      qicons2.qshot.fur,
	    'focus':    qicons2.qshot.focus,
	    'cloth':    qicons2.qshot.cloth,
	    'drape':    qicons2.qshot.cloth,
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
	    'geotrack':      qicons2.qshot.model,
	    'ftp':           qicons2.shotgun.dlvr,
		'assembly':      qicons2.actions.jigsaw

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
			print(data)
		else:
			for k, v in data.items():
				print("\n%s%s: " % (tabs,k))
				print_config(v, level+1)
	print_config(STEP_STATUS_CONFIG)