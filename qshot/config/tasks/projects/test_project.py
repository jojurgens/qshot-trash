from qshot.lib.dicts import sdict, odict
_ = sdict
# ------------------------------------------------------------------------------


STATUS_DEFAULT = ['wtg', # Not Ready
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

TASK_STATUS = _(# SHOT steps - only overrides; anim light comp etc are same as always
                     # ASSET steps (only overrides)
                     design  = STATUS_DEFAULT[:],
                     model   = STATUS_DEFAULT[:],
                     piss    = STATUS_DEFAULT[:],
                     texture = STATUS_DEFAULT[:],
                     look    = STATUS_DEFAULT[:],
                     fur     = STATUS_DEFAULT[:],
                     default = STATUS_DEFAULT[:],
                     rig     = STATUS_DEFAULT[:],
                     stbrd_1 = STATUS_DEFAULT[:],
                     edit_1  = STATUS_DEFAULT[:],
                    )

PIPELINE_STEPS = _(
    steps = _(Asset    = ('design',
                          'model',
                          'piss',
                          'texture',
                          'look',
                          'fur',
                          'shapes',
                          'setdress',
                          'rig'),
              Shot     = ('animatic',
                          'layout',
                          'block',
                          'anim',
                          'water',
                          'vfx',
                          'light',
                          'render',
                          'comp'),
              Sequence = ('layout',
                          'block',
                          'anim',
                          'water',
                          'vfx',
                          'light',
                          'render',
                          'comp'
                          ),
              ),
    status = _(Task = TASK_STATUS)
    )


if __name__=='__main__':
    print 'STATUS_DEFAULT'
    print(STATUS_DEFAULT)

    print '\nTASK_STATUS (not including steps with default statuses)'
    for k,v in TASK_STATUS.items():
        print k.ljust(10), v

    print '\nODD_PIPELINE_STEPS - shot'
    print ODD_PIPELINE_STEPS['steps']['Shot']

    print '\nODD_PIPELINE_STEPS - asset'
    print ODD_PIPELINE_STEPS['steps']['Asset']