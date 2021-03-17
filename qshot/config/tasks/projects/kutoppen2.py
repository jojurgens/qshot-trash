"""
To modify the TASK_STATUS for a step, replace STATUS_ASSET[:] or STATUS_SHOT[:]
with a custom list of task. Check that it looks okay in Qwshot, then mail the list to Jo

For example
   TASK_STATUS = _(
                         design  = STATUS_ASSET[:],
                         model   = ['wtg','hld','tchk','rej','omt'],
                         texture = STATUS_ASSET[:],
"""
from __future__ import print_function

from qshot.lib.dicts import sdict, odict
_ = sdict
# ------------------------------------------------------------------------------


PIPELINE_STEPS = _(
    steps = _(Asset    = ('design',
                          'model',
                          'look',
                          'groom',
                          'shapes',
                          'setdress',
                          'rig',
                          'drape',
                          'assfx'),
              Shot     = ('editorial',
                          'animatic',
                          'layout',
                          'block',
                          'anim',
                          'cache_anim',
                          'assetsim',
                          'vfx',
                          'prep',
                          'light',
                          'prodlight',
                          'preview',
                          'render',
                          'comp'),
              Sequence = ('layout',
                          'block',
                          'anim',
                          'cache_anim',
                          'assetsim',
                          'vfx',
                          'prep',
                          'light',
                          'prodlight',
                          'preview',
                          'render',
                          'comp'),
              ),
    status = _(Task = odict())
    )


STATUS_ASSET = ['wtg',   # Not Ready
                #'hand',  # Handout
                'rdy',   # Ready
                #'urg',   # Ready
                'ip',    # In Progress
                'wait',  # Wait
                'rsum',  # Resume
                'view',  # View
                'rev',   # To Approval
                'apr',   # Approved
                'rej',   # Rejected
                'tchk',  # TeckCheck
                #'tfix',  # TechFix
                'wish',  # WishList
                'fin',   # Final
                #'hld',  # Stopped
                'omt',   # Omit
                'hld',   # Stopped
                #'stop',  # Stop
                ]
STATUS_SHOT =  ['wtg',   # Not Ready
                #'hand',  # Handout
                'rdy',   # Ready
                #'urg',   # Ready
                'ip',    # In Progress
                'wait',  # Wait
                'rsum',  # Resume
                'view',  # View
                'rev',   # To Approval
                'apr',   # Approved
                'rej',   # Rejected
                #'tchk',  # TeckCheck
                #'tfix',  # TechFix
                'wish',  # WishList
                'fin',   # Final
                'omt',   # Omit
                'hld',  # On Hold
                #'stop',  # Stop
                ]

TASK_STATUS = PIPELINE_STEPS.status.Task
for st in PIPELINE_STEPS.steps.Asset:
    TASK_STATUS[st] = STATUS_ASSET[:]
for st in PIPELINE_STEPS.steps.Shot:
    TASK_STATUS[st] = STATUS_SHOT[:]

##for x in ('tchk','tfix'):
##    TASK_STATUS.design.pop(TASK_STATUS.design._index(x))

### Add some custom TASK_STATUS
##TASK_STATUS = TASK_STATUS

TASK_STATUS['model'].insert(1, 'hand') # Handout status on Model

_index = TASK_STATUS['render'].index('view') # _index = position in list to insert
TASK_STATUS['render'].insert(_index, 'pend')
TASK_STATUS['render'].insert(_index+1, 'started')
TASK_STATUS['render'].insert(_index+2, 'run')

TASK_STATUS['preview'] = TASK_STATUS['render'][:]
TASK_STATUS['comp'] = TASK_STATUS['render'][:]

del _index



if __name__=='__main__':
    print('Default Asset statuses:')
    print(STATUS_ASSET)

    print('Default Shot statuses:')
    print(STATUS_SHOT)

    print('\nPIPELINE_STEPS - shot')
    print(PIPELINE_STEPS['steps']['Shot'])

    print('\nPIPELINE_STEPS - asset')
    print(PIPELINE_STEPS['steps']['Asset'])

    print('All statuses:')
    for k, v in TASK_STATUS.items():
        print('{:<10} {}'.format(k, v))



