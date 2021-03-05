from __future__ import print_function
from qshot.lib.dicts import sdict, odict
_ = sdict
# ------------------------------------------------------------------------------


K4_STATUS_DEFAULT = ['wtg', # Not Ready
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

K4_TASK_STATUS = _(comp = K4_STATUS_DEFAULT[:],)

K4_PIPELINE_STEPS = _(
    steps = _(Asset    = ['design',
                          'model',
                          'rig'],
              Shot          = ['editorial', 'shoot', 'track', 'setup', 'layout', 'block','anim','cache_anim','vfx','light','render','comp',],
              Shot_playable = ['animatic','shoot','denoise','track','layout','block','anim','cache_anim','vfx','light','render','comp',],
              #Shot_notable  = ['editorial','track','setup', 'block','anim','light','comp',],
              Sequence = ['shoot', 'track', 'setup', 'block','anim','light','comp',]
              ),
    status = _(Task = K4_TASK_STATUS)
    )


if __name__=='__main__':
    print('K4_STATUS_DEFAULT')
    print(K4_STATUS_DEFAULT)

    print('\nK4_TASK_STATUS (not including steps with default statuses)')
    for k,v in K4_TASK_STATUS.items():
        print(k.ljust(10), v)

    print('\nK4_PIPELINE_STEPS - shot')
    print(K4_PIPELINE_STEPS['steps']['Shot'])

    print('\nK4_PIPELINE_STEPS - asset')
    print(K4_PIPELINE_STEPS['steps']['Asset'])