from step_status_config_sabeltann import *
_ = sdict
PIPELINE_STEPS = _(
    steps = _(Asset    = ('design',
                          'model',
                          'look',
                          'fur',
                          'shapes',
                          'setdress',
                          'rig',
                          'cloth',
                          'assfx'),
              Shot     = ('animatic',
                          'editorial',
                          'layout',
                          'block',
                          'anim',
                          #'cache_anim',
                          #'assetsim',
                          #'vfx',
                          #'clothsim',
                          #'hairsim',
                          #'light',
                          #'preview',
                          #'render',
                          #'comp'
                          ),
              Sequence = ('layout',
                          'block',
                          'anim',
                          #'water',
                          #'cache_anim',
                          #'assetsim',
                          #'vfx',
                          #'light',
                          #'preview',
                          #'render',
                          #'comp'
                          ),
              ),
    status = _(Task = TASK_STATUS)
    )


if __name__=='__main__':
    print 'STATUS_ASSET'
    print(STATUS_ASSET)

    print '\nTASK_STATUS (not including steps with default statuses)'
    for k,v in TASK_STATUS.items():
        print k.ljust(10), v

    print '\nPIPELINE_STEPS - shot'
    print PIPELINE_STEPS['steps']['Shot']

    print '\nPIPELINE_STEPS - asset'
    print PIPELINE_STEPS['steps']['Asset']