from qshot.lib.dicts import sdict, odict
_ = sdict
# ------------------------------------------------------------------------------


ELIAS_STATUS_DEFAULT = ['wtg', # Not Ready
                        'hand',# Ready
                        'rdy', # Ready
                        'ip',  # In Progress
                        'view',# View
                        'rev', # To Approval
                        'apr', # Approved
                        'rej', # Rejected
                        'wish', # WishList
                        'fin', # Final
                        'hld', # Stopped/On Hold
                        'omt'  # Omit
                        ]

ELIAS_TASK_STATUS = _(# SHOT steps - only overrides; anim light comp etc are same as always
                     # ASSET steps (only overrides)
                     design  = ELIAS_STATUS_DEFAULT[:],
                     model   = ELIAS_STATUS_DEFAULT[:],
                     texture = ELIAS_STATUS_DEFAULT[:],
                     look    = ELIAS_STATUS_DEFAULT[:],
                     fur     = ELIAS_STATUS_DEFAULT[:],
                     default = ELIAS_STATUS_DEFAULT[:],
                     rig     = ELIAS_STATUS_DEFAULT[:],
                     stbrd_1 = ELIAS_STATUS_DEFAULT[:],
                     edit_1  = ELIAS_STATUS_DEFAULT[:],
                    )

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
    print 'ELIAS_STATUS_DEFAULT'
    print(ELIAS_STATUS_DEFAULT)

    print '\nELIAS_TASK_STATUS (not including steps with default statuses)'
    for k,v in ELIAS_TASK_STATUS.items():
        print k.ljust(10), v

    print '\nODD_PIPELINE_STEPS - shot'
    print ODD_PIPELINE_STEPS['steps']['Shot']

    print '\nODD_PIPELINE_STEPS - asset'
    print ODD_PIPELINE_STEPS['steps']['Asset']