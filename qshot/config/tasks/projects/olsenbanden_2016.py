from __future__ import print_function
from qshot.lib.dicts import sdict, odict
_ = sdict
# ------------------------------------------------------------------------------


OLSENBANDEN_2016_STATUS_DEFAULT = ['wtg', # Not Ready
                                   'rdy', # Ready
                                   'ip',  # In Progress
                                   'view',# View
                                   'rev', # To Approval
                                   'apr', # Approved
                                   'rej', # Rejected
                                   'fin', # Final
                                   'hld', # Stopped
                                   'omt', # Omit
                                   'smhld'# On Hold
                                   ]

OLSENBANDEN_2016_TASK_STATUS = _(# SHOT steps - only overrides; anim light comp etc are same as always
                     layout      = OLSENBANDEN_2016_STATUS_DEFAULT[:],
                     block      = OLSENBANDEN_2016_STATUS_DEFAULT[:],
                     anim     = OLSENBANDEN_2016_STATUS_DEFAULT[:],


                    )

PIPELINE_STEPS = _(
    steps = _(Asset    = ('design',
                          'model',
                          'paint',
                          'texture',
                          'look',
                          'shading',
                          'shapes',
                          'rig'),
              Shot     = ('layout',
                          'block',
                          'anim',
                          'light',
                          'cache_anim',
                          'vfx',
                          'comp'),
              Sequence = ('layout',
                          'block',
                          'anim',
                          'light',
                          'vfx',
                          'comp'),
              ),
    status = _(Task = OLSENBANDEN_2016_TASK_STATUS)
    )


if __name__=='__main__':
    print('OLSENBANDEN_2016_STATUS_DEFAULT')
    print(OLSENBANDEN_2016_STATUS_DEFAULT)

    print('\nOLSENBANDEN_2016_TASK_STATUS (not including steps with default statuses)')
    for k,v in OLSENBANDEN_2016_TASK_STATUS.items():
        print(k.ljust(10), v)

    print('\nOLSENBANDEN_2016_PIPELINE_STEPS - shot')
    print(OLSENBANDEN_2016_PIPELINE_STEPS['steps']['Shot'])

    print('\nOLSENBANDEN_2016_PIPELINE_STEPS - asset')
    print(OLSENBANDEN_2016_PIPELINE_STEPS['steps']['Asset'])