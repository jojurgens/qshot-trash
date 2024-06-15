"""
To modify the _TASK_STATUS for a step, replace STATUS_ASSET[:] or STATUS_SHOT[:]
with a custom list of task. Check that it looks okay in Qwshot, then mail the list to Jo

For example
   TASK_STATUS = _(
        design  = STATUS_ASSET[:],
        model   = ['wtg','hld','tchk','rej','omt'],
        texture = STATUS_ASSET[:],
"""
from __future__ import print_function
from qshot.lib.dicts import sdict
_ = sdict

# ------------------------------------------------------------------------------

PIPELINE_STEPS = sdict(
    steps = sdict(
        Asset = [
            'design',
            'model',
            'crowd',
            'look',
            'cloth',
            'groom',
            'shapes',
            'assfx',
            'rig',
            'setdress',
        ],
        Shot = [
            'editorial',
            'animatic',
            'layout',
            'block',
            'anim',
            'animcache',
            'assembly',
            'cfxsim',
            'crowdsim',
            'slaprender',
            'vfx',
            'lightprep',
            'light',
            'preview',
            'render',
            'comp',
        ]
    ),
    status = sdict(Task = sdict()),
)
# Sequence uses the same steps as Shot
_seqsteps = PIPELINE_STEPS.steps.Sequence = PIPELINE_STEPS.steps.Shot[:]

# --------------------------------------------------------------------------------------
# STATUSES

if False:
    # See this list for all avalaibale statuses:
    from ..step_status_config import STATUS_CONFIG # type: ignore

# see
STATUS_ASSET = [
    'wtg',   # Not Ready
    'hand',  # Handout
    'rdy',   # Ready
    'urg',   # Ready
    'ip',    # In Progress
    'smhld', # On Hold
    'view',  # View
    'rev',   # To Approval
    'apr',   # Approved
    'rej',   # Rejected
    'tchk',  # TeckCheck
    'tfix',  # TechFix
    'wish',  # WishList
    'fin',   # Final
    #'hld',  # Stopped
    'omt'    # Omit
]

STATUS_SHOT = [
    'wtg',   # Not Ready
    'rdy',   # Ready
    'urg',   # Urgent
    'ip',    # In Progress
    'smhld', # Stopped/On Hold
    'view',  # View
    'rev',   # To Approval
    'apr',   # Approved
    'rej',   # Rejected
    'tchk',  # TeckCheck
    'tfix',  # TechFix
    'wish',  # WishList
    'fin',   # Final
    'omt'    # Omit
]

_TASK_STATUS = PIPELINE_STEPS.status.Task

# Assign the default statuses to all steps
for _st in PIPELINE_STEPS.steps.Asset:
    _TASK_STATUS[_st] = STATUS_ASSET[:]

for _st in PIPELINE_STEPS.steps.Shot:
    if _st != 'editorial':
        _TASK_STATUS[_st] = STATUS_SHOT[:]

# Custom steps for editorial
_TASK_STATUS.editorial = [
    'wtg',   # Not Ready
    'rdy',   # Ready
    'urg',   # Urgent
    'ip',    # In Progress
    'smhld', # On Hold

    'audio_error',
    'edit_error',
    'conform_error',
    'merge_shots',
    'split_shots',
    'length_change',
    'missing',
    'new',
    'test',
    'anim_ready',
    'unknown',

    'tchk',  # TeckCheck
    'tfix',  # TechFix
    'wish',  # WishList
    'fin',   # Final
    'omt'    # Omit

]

# Steps that wil have Deadline statuses
for _st in ('cache_anim', 'animcache', 'slaprender', 'assetsim', 'vfx', 'render', 'preview', 'comp'):
    if _st in _TASK_STATUS:
        index = _TASK_STATUS[_st].index('view') # index = position in list to insert
        _TASK_STATUS[_st].insert(index, 'pend')
        _TASK_STATUS[_st].insert(index+2, 'run')
        _TASK_STATUS[_st].insert(index+3, 'resubmit')

if __name__=='__main__':
    print('STATUS_ASSET')
    print(STATUS_ASSET)

    print('\nTASK_STATUS (not including steps with default _TASK_STATUS)')
    for _k, v in _TASK_STATUS.items():
        print(_k.ljust(10), v)

    print('\nPIPELINE_STEPS - shot')
    print(PIPELINE_STEPS['steps']['Shot'])

    print('\nPIPELINE_STEPS - asset')
    print(PIPELINE_STEPS['steps']['Asset'])

    PIPELINE_STEPS.status = {'Task': PIPELINE_STEPS.status.Task.__dict__}
    PIPELINE_STEPS.steps =  {k:v for k, v in PIPELINE_STEPS.steps.items()}
    PIPELINE_STEPS =  {k:v for k, v in PIPELINE_STEPS.items()}
    import pprint
    pprint.pprint(PIPELINE_STEPS)

