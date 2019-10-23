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


TASK_STATUS  = _()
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
                          'comp'
                          ),
              ),
    status = _(Task = TASK_STATUS)
    )

STATUS_ASSET = ['wtg',   # Not Ready
                #'hand',  # Handout
                'rdy',   # Ready
                'urg',   # Ready
                'ip',    # In Progress
                'wait',  # Wait
                'resum',  # Resume
                'view',  # View
                'rev',   # To Approval
                'apr',   # Approved
                'rej',   # Rejected
                #'tchk',  # TeckCheck
                #'tfix',  # TechFix
                'wish',  # WishList
                'fin',   # Final
                #'hld',  # Stopped
                'omt',   # Omit
                'hld2',  # On Hold
                #'stop',  # Stop
                ]

##STATUS_SHOT = ['wtg', # Not Ready
##               'rdy', # Ready
##               'urg', # Ready
##               'ip',  # In Progress
##               'smhld', # Stopped/On Hold
##               'view',# View
##               'rev', # To Approval
##               'apr', # Approved
##               'rej', # Rejected
##               'redo', # Redo
##               'tchk',# TeckCheck
##               'wish',  # WishList
##               'fin', # Final
##               'omt'  # Omit
##               ]
STATUS_SHOT =  ['wtg',   # Not Ready
                #'hand',  # Handout
                'rdy',   # Ready
                #'urg',   # Ready
                'ip',    # In Progress
                'wait',  # Wait
                'resum',  # Resume
                'view',  # View
                'rev',   # To Approval
                'apr',   # Approved
                'rej',   # Rejected
                #'tchk',  # TeckCheck
                #'tfix',  # TechFix
                'wish',  # WishList
                'fin',   # Final
                #'hld',  # Stopped
                'omt',   # Omit
                'hld2',  # On Hold
                #'stop',  # Stop
                ]

for st in PIPELINE_STEPS.steps.Asset:
    TASK_STATUS[st] = STATUS_ASSET[:]
for st in PIPELINE_STEPS.steps.Shot:
    TASK_STATUS[st] = STATUS_SHOT[:]

##for x in ('tchk','tfix'):
##    TASK_STATUS.design.pop(TASK_STATUS.design.index(x))

# Add some custom statuses
statuses = TASK_STATUS

index = statuses['model'].insert(1, 'hand') # Handout status on Model



index = statuses['render'].index('view') # index = position in list to insert
statuses['render'].insert(index, 'pend')
statuses['render'].insert(index+1, 'started')
statuses['render'].insert(index+2, 'run')

statuses['preview'] = statuses['render'][:]
statuses['comp'] = statuses['render'][:]

del(statuses)



if __name__=='__main__':
    print 'STATUS_ASSET'
    print(STATUS_ASSET)

    print '\nPIPELINE_STEPS - shot'
    print PIPELINE_STEPS['steps']['Shot']

    print '\nPIPELINE_STEPS - asset'
    print PIPELINE_STEPS['steps']['Asset']


