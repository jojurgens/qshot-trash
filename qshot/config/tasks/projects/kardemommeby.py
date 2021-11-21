"""
To modify the _statuses for a step, replace STATUS_ASSET[:] or STATUS_SHOT[:]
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

PIPELINE_STEPS = _(
    steps = _(Asset    = ['design',
                          'model',
                          'scan',
                          'look',
                          'lynx',
                          'cloth',
                          'groom',
                          'shapes',
                          'assfx',
                          'rig',
                          'setdress',
                          ],
              Shot     = ['editorial',
                          'animatic2d',
                          'animatic',
                          'previz',
                          'cache_previz',
                          'shoot',
                          'plate',
                          'prep',
                          'block',
                          'anim',
                          'cache_anim',
                          'assetsim',
                          'vfx',
                          'light',
                          'setext',
                          'shadow',
                          'preview',
                          'render',
                          'slap',
                          'comp'
                         ],
              Sequence = ['animatic',
                          'previz',
                          'cache_previz',
                          'shoot',
                          'plate',
                          'prep',
                          'block',
                          'anim',
                          'cache_anim',
                          'assetsim',
                          'vfx',
                          'light',
                          'setext',
                          'preview',
                          'render',
                          'slap',
                         'comp'
                          ],
              ),
    status = _(Task = _())
    )
_seqsteps = PIPELINE_STEPS.steps.Sequence = PIPELINE_STEPS.steps.Shot[:]
for _st in ('editorial', 'shadow'):
    _seqsteps.pop(_seqsteps.index(_st))


STATUS_ASSET = ['wtg',   # Not Ready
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

STATUS_SHOT = ['wtg', # Not Ready
               'rdy', # Ready
               'urg', # Ready
               'ip',  # In Progress
               'smhld', # Stopped/On Hold
               'view',# View
               'rev', # To Approval
               'apr', # Approved
               'rej', # Rejected
               'tchk',# TeckCheck
               'tfix', # TechFix
               'wish',  # WishList
               'fin', # Final
               'omt'  # Omit
               ]

_statuses = PIPELINE_STEPS.status.Task
for _st in PIPELINE_STEPS.steps.Asset:
    _statuses[_st] = STATUS_ASSET[:]
for _st in PIPELINE_STEPS.steps.Shot + PIPELINE_STEPS.steps.Sequence:
    _statuses[_st] = STATUS_SHOT[:]


# Steps that wil have statuses from Deadline
for _st in ('cache_anim', 'assetsim', 'vfx', 'preview', 'render', 'comp'):
    index = _statuses[_st].index('view') # index = position in list to insert
    _statuses[_st].insert(index, 'pend')
    #_statuses[_st].insert(index+1, 'started')
    _statuses[_st].insert(index+2, 'run')
    _statuses[_st].insert(index+3, 'resubmit')
    #if _st in 'comp'
    #_statuses[_st].pop(_statuses[_st].index('ip'))

if __name__=='__main__':
    print('STATUS_ASSET')
    print(STATUS_ASSET)

    print('\nTASK_STATUS (not including steps with default _statuses)')
    for _k, v in _statuses.items():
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

