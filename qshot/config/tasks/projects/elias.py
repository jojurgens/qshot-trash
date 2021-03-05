"""
To modify the statuses for a step, replace ELIAS_STATUS_ASSET[:] or ELIAS_STATUS_SHOT[:]
with a custom list of task. Check that it looks okay in Qwshot, then mail the list to Jo

For example
   ELIAS_TASK_STATUS = _(
                         design  = ELIAS_STATUS_ASSET[:],
                         model   = ['wtg','hld','tchk','rej','omt'],
                         texture = ELIAS_STATUS_ASSET[:],
"""
from __future__ import print_function

from qshot.lib.dicts import sdict, odict
_ = sdict
# ------------------------------------------------------------------------------


ELIAS_STATUS_ASSET = ['wtg', # Not Ready
                      'hand',# Handout
                      'rdy', # Ready
                      'ip',  # In Progress
                      'view',# View
                      'rev', # To Approval
                      'apr', # Approved
                      'rej', # Rejected
                      'wish',# WishList
                      'fin', # Final
                      'hld', # Stopped/On Hold
                      'omt'  # Omit
                      ]

ELIAS_STATUS_SHOT = ['wtg', # Not Ready
                     'rdy', # Ready
                     'ip',  # In Progress
                     'view',# View
                     'rev', # To Approval
                     'apr', # Approved
                     'rej', # Rejected
                     'tchk',# TeckCheck
                     'tfix', # TechFix
                     'fin', # Final
                     'hld', # Stopped/On Hold
                     'omt'  # Omit
                     ]


ELIAS_TASK_STATUS = _(
                     design  = ELIAS_STATUS_ASSET[:],
                     model   = ELIAS_STATUS_ASSET[:],
                     texture = ELIAS_STATUS_ASSET[:],
                     look    = ELIAS_STATUS_ASSET[:],
                     fur     = ELIAS_STATUS_ASSET[:],
                     default = ELIAS_STATUS_ASSET[:],
                     rig     = ELIAS_STATUS_ASSET[:],
                     stbrd_1 = ELIAS_STATUS_ASSET[:],
                     edit_1  = ELIAS_STATUS_ASSET[:],

                     animatic = ['rdy','ip','rej','apr','fin','hld','omt'],
                     editorial= ['audio_error', 'edit_error', 'merge_shots','split_shots', 'rev','apr','rej'],
                     layout   = ELIAS_STATUS_SHOT[:],
                     block    = ELIAS_STATUS_SHOT[:],
                     anim     = ELIAS_STATUS_SHOT[:],
                     water    = ELIAS_STATUS_SHOT[:],
                     cache_anim=ELIAS_STATUS_SHOT[:],
                     vfx      = ELIAS_STATUS_SHOT[:],
                     light    = ELIAS_STATUS_SHOT[:],
                     render   = ELIAS_STATUS_SHOT[:],
                     comp     = ELIAS_STATUS_SHOT[:],
                    )

# Add some custom statuses
statuses = ELIAS_TASK_STATUS
index = statuses['light'].index('view') # index = position in list to insert
statuses['light'].pop(index)
statuses['light'].insert(index, 'prv_ip')
statuses['light'].insert(index+1, 'prv_fin')

index = statuses['water'].index('view') # index = position in list to insert
statuses['water'].insert(index, 'prv_ip')
statuses['water'].insert(index+1, 'prv_fin')

# Add wishlist status
statuses['render'].insert(-3, 'wish')
statuses['comp'].insert(-3, 'wish')


index = statuses['cache_anim'].index('view') # index = position in list to insert
statuses['cache_anim'].insert(index, 'pend')
statuses['cache_anim'].insert(index+1, 'run')

index = statuses['water'].index('view') # index = position in list to insert
statuses['water'].insert(index, 'pend')
statuses['water'].insert(index+1, 'run')

index = statuses['render'].index('view') # index = position in list to insert
statuses['render'].insert(index, 'pend')
statuses['render'].insert(index+1, 'started')
statuses['render'].insert(index+2, 'run')
statuses['render'].insert(-4, 'redo')
#statuses['render'].insert(index,   'cloud_pend')
#statuses['render'].insert(index+2, 'cloud_run')
statuses['render'].pop(statuses['render'].index('ip'))

statuses['water'].insert(-3, 'redo')
statuses['comp'].insert(-4, 'redo')

del(statuses)


ELIAS_PIPELINE_STEPS = _(
    steps = _(Asset    = ('design',
                          'model',
                          'texture',
                          'look',
                          'fur',
                          'shapes',
                          'setdress',
                          'rig'),
              Shot     = ('animatic',
                          'editorial',
                          'layout',
                          'block',
                          'anim',
                          'water',
                          'cache_anim',
                          'vfx',
                          'light',
                          'render',
                          'comp'),
              Sequence = ('layout',
                          'block',
                          'anim',
                          'water',
                          'cache_anim',
                          'vfx',
                          'light',
                          'render',
                          'comp'
                          ),
              ),
    status = _(Task = ELIAS_TASK_STATUS)
    )


if __name__=='__main__':
    print('ELIAS_STATUS_ASSET')
    print(ELIAS_STATUS_ASSET)

    print('\nELIAS_TASK_STATUS (not including steps with default statuses)')
    for k,v in ELIAS_TASK_STATUS.items():
        print(k.ljust(10), v)

    print('\nELIAS_PIPELINE_STEPS - shot')
    print(ELIAS_PIPELINE_STEPS['steps']['Shot'])

    print('\nELIAS_PIPELINE_STEPS - asset')
    print(ELIAS_PIPELINE_STEPS['steps']['Asset'])