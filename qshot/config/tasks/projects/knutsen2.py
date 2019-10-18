"""
To modify the statuses for a step, replace STATUS_ASSET[:] or STATUS_SHOT[:]
with a custom list of task. Check that it looks okay in Qwshot, then mail the list to Jo

For example
   TASK_STATUS = _(
                         design  = STATUS_ASSET[:],
                         model   = ['wtg','hld','tchk','rej','omt'],
                         texture = STATUS_ASSET[:],
"""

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
               'redo', # Redo
               'tchk',# TeckCheck
               'tfix', # TechFix
               'wish',  # WishList
               'fin', # Final
               'omt'  # Omit
               ]


TASK_STATUS  = _(
    design   = STATUS_ASSET[:],
    model    = STATUS_ASSET[:],
    look     = STATUS_ASSET[:],
    fur      = STATUS_ASSET[:],
    shapes   = STATUS_ASSET[:],
    setdress = STATUS_ASSET[:],
    default  = STATUS_ASSET[:],
    rig      = STATUS_ASSET[:],
    layout   = STATUS_SHOT[:],
    block    = STATUS_SHOT[:],
    anim     = STATUS_SHOT[:],
    cache_anim=STATUS_SHOT[:],
    vfx      = STATUS_SHOT[:],
    light    = STATUS_SHOT[:],
    render   = STATUS_SHOT[:],
    comp     = STATUS_SHOT[:],
   )

for x in ('tchk','tfix'):
    TASK_STATUS.design.pop(TASK_STATUS.design.index(x))

# Add some custom statuses
statuses = TASK_STATUS
index = statuses['light'].index('view') # index = position in list to insert
statuses['light'].insert(index, 'prv_ip')
statuses['light'].insert(index+1, 'prv_fin')

index = statuses['cache_anim'].index('view') # index = position in list to insert
statuses['cache_anim'].insert(index, 'pend')
statuses['cache_anim'].insert(index+1, 'run')

index = statuses['render'].index('view') # index = position in list to insert
statuses['render'].insert(index, 'pend')
statuses['render'].insert(index+1, 'started')
statuses['render'].insert(index+2, 'run')
statuses['render'].pop(statuses['render'].index('ip'))

statuses['preview'] = statuses['render'][:]
statuses['comp'] = statuses['render'][:]

del(statuses)


PIPELINE_STEPS = _(
    steps = _(Asset    = ('design',
                          #'sculpt',
                          #'mockup',
                          'model',
                          'look',
                          'fur',
                          'shapes',
                          'setdress',
                          'rig',
                          'cloth',
                          'assfx'),
              Shot     = ('editorial',
                          'animatic',
                          'layout',
                          'block',
                          'anim',
                          'cache_anim',
                          'assetsim',
                          #'clothsim',
                          #'hairsim',
                          'vfx',
                          'prep',
                          #'colkey',
                          'light',
                          'prodlight',
                          'preview',
                          'render',
                          #'slap',
                          'comp'),
              Sequence = ('layout',
                          'block',
                          'anim',
                          'cache_anim',
                          'assetsim',
                          #'clothsim',
                          #'hairsim',
                          'vfx',
                          'prep',
                          #'colkey',
                          'light',
                          'prodlight',
                          'preview',
                          'render',
                          #'slap',
                          'comp'),
              ),
    status = _(Task = TASK_STATUS)
    )
PIPELINE_STEPS

if __name__=='__main__':
    print 'STATUS_ASSET'
    print(STATUS_ASSET)

    print '\nTASK_STATUS (not including steps with default statuses)'

    print '\nPIPELINE_STEPS - shot'
    print PIPELINE_STEPS['steps']['Shot']

    print '\nPIPELINE_STEPS - asset'
    print PIPELINE_STEPS['steps']['Asset']


