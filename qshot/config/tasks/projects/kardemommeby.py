"""
To modify the statuses for a step, replace STATUS_ASSET[:] or STATUS_SHOT[:]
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


TASK_STATUS  = _(
    design   = STATUS_ASSET[:],
    model    = STATUS_ASSET[:],
    #texture  = STATUS_ASSET[:],
    look     = STATUS_ASSET[:],
    fur      = STATUS_ASSET[:],
    shapes   = STATUS_ASSET[:],
    setdress = STATUS_ASSET[:],
    default  = STATUS_ASSET[:],
    rig      = STATUS_ASSET[:],
    #stbrd_1 = STATUS_ASSET[:],
    #edit_1  = STATUS_ASSET[:],

    #animatic = ['rdy','ip','rej','apr','fin','hld','omt'],
    #editorial= ['audio_error', 'edit_error', 'merge_shots','split_shots', 'rev','apr','rej'],
    previz   = STATUS_SHOT[:],
    #layout   = STATUS_SHOT[:],
    block    = STATUS_SHOT[:],
    anim     = STATUS_SHOT[:],
    #water    = STATUS_SHOT[:],
    cache_anim=STATUS_SHOT[:],
    vfx      = STATUS_SHOT[:],
    light    = STATUS_SHOT[:],
    shadow   = STATUS_SHOT[:],
    render   = STATUS_SHOT[:],
    comp     = STATUS_SHOT[:],
   )

for x in ('tchk','tfix'):
    TASK_STATUS.design.pop(TASK_STATUS.design.index(x))

# Add some custom statuses
statuses = TASK_STATUS
index = statuses['light'].index('view') # index = position in list to insert
#statuses['light'].pop(index)
statuses['light'].insert(index, 'prv_ip')
statuses['light'].insert(index+1, 'prv_fin')

index = statuses['cache_anim'].index('view') # index = position in list to insert
statuses['cache_anim'].insert(index, 'pend')
statuses['cache_anim'].insert(index+1, 'run')

##index = statuses['water'].index('view') # index = position in list to insert
##statuses['water'].insert(index, 'pend')
##statuses['water'].insert(index+1, 'run')

index = statuses['render'].index('view') # index = position in list to insert
statuses['render'].insert(index, 'pend')
statuses['render'].insert(index+1, 'started')
statuses['render'].insert(index+2, 'run')
statuses['render'].insert(-4, 'redo')
statuses['render'].pop(statuses['render'].index('ip'))

statuses['preview'] = statuses['render'][:]
statuses['slap'] = ['wtg',
                    'rdy',
                    'smhld',
                    'pend',
                    'started',
                    'run',
                    'view',
                    'rev',
                    'apr',
                    'rej',
                    'tchk',
                    'tfix',
                    'fin',
                    'omt'
                    ]

#statuses['water'].insert(-3, 'redo')
statuses['comp'].insert(-4, 'redo')

del(statuses)
PIPELINE_STEPS = _(
    steps = _(Asset    = ('design',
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
                          ),
              Shot     = ('editorial',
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
                          #'clothsim',
                          #'hairsim',
                          'vfx',
                          #'prep',
                          #'colkey',
                          'light',
                          'shadow',
                          #'prodlight',
                          #'preview',
                          'render',
                          #'slap',
                         'comp'
                         ),
              Sequence = (#'editorial',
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
                          #'clothsim',
                          #'hairsim',
                          'vfx',
                          #'prep',
                          #'colkey',
                          'light',
                          #'prodlight',
                          #'preview',
                          'render',
                          #'slap',
                         'comp'
                          ),
              ),
    status = _(Task = TASK_STATUS)
    )
PIPELINE_STEPS

if __name__=='__main__':
    print('STATUS_ASSET')
    print(STATUS_ASSET)

    print('\nTASK_STATUS (not including steps with default statuses)')
    for k,v in TASK_STATUS.items():
        print(k.ljust(10), v)

    print('\nPIPELINE_STEPS - shot')
    print(PIPELINE_STEPS['steps']['Shot'])

    print('\nPIPELINE_STEPS - asset')
    print(PIPELINE_STEPS['steps']['Asset'])


