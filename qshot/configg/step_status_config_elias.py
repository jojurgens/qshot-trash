from qshot.lib.dicts import sdict, odict
_ = sdict
# ------------------------------------------------------------------------------


ELIAS_STATUS_DEFAULT = ['wtg', # Not Ready
                        'rdy', # Ready
                        'ip',  # In Progress
                        'view',# View
                        'rev', # To Approval
                        'apr', # Approved
                        'rej', # Rejected
                        'fin', # Final
                        'hld', # Stopped/On Hold
                        'omt'  # Omit
                        ]

ELIAS_TASK_STATUS = _(# SHOT steps - only overrides; anim light comp etc are same as always
                     # ASSET steps (only overrides)
                     design     = ELIAS_STATUS_DEFAULT[:],
                     paint      = ELIAS_STATUS_DEFAULT[:]
                    )

ELIAS_PIPELINE_STEPS = _(
    steps = _(Asset    = ('design',
                          'model',
                          'paint',
                          'texture',
                          'look',
                          'fur',
                          'shapes',
                          'rig'),
              Shot     = ('stbrd_1',
                          'edit_1'),
              Sequence = ('stbrd_a1',
                          'edit_a1'),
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