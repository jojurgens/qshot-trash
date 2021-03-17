from __future__ import print_function
from qshot.lib.dicts import sdict, odict
_ = sdict
# ------------------------------------------------------------------------------


ODD_STATUS_DEFAULT = ['wtg', # Not Ready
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

ODD_TASK_STATUS = _(# SHOT steps - only overrides; anim light comp etc are same as always 
                     bgsketch   = ODD_STATUS_DEFAULT[:],
                     projection = ['wtg','rdy','ip','anim_ready','rev','apr','fin','omt'],
                     block      = ODD_STATUS_DEFAULT[:],
                     block2d    = ODD_STATUS_DEFAULT[:],
                     anim2d     = ODD_STATUS_DEFAULT[:],
                     clean2d    = ODD_STATUS_DEFAULT[:],
                     color2d    = ODD_STATUS_DEFAULT[:],
                     bglayout   = ODD_STATUS_DEFAULT[:],
                     bgcolor    = ODD_STATUS_DEFAULT[:],
                     
                     # ASSET steps (only overrides)
                     design     = ODD_STATUS_DEFAULT[:],
                     paint      = ODD_STATUS_DEFAULT[:]
                    )

ODD_PIPELINE_STEPS = _(
    steps = _(Asset    = ('design',
                          'model',
                          'paint',
                          'texture',
                          'shading',
                          'shapes',
                          'rig'),
              Shot     = ('edit',
                          'layout',
                          'bgsketch',
                          'projection',
                          'block', 
                          'anim', 
                          'block2d', 
                          'anim2d', 
                          'clean2d', 
                          'color2d', 
                          'bglayout', 
                          'bgcolor',
                          'light', 
                          'vfx', 
                          'comp'),
              Sequence = ('edit', 
                          'layout', 
                          'bgsketch', 
                          'projection',
                          'block', 
                          'anim', 
                          'block2d', 
                          'anim2d', 
                          'clean2d', 
                          'color2d', 
                          'bglayout', 
                          'bgcolor',
                          'light', 
                          'vfx', 
                          'comp')
              ),
    status = _(Task = ODD_TASK_STATUS)
    )  


if __name__=='__main__':
    print('ODD_STATUS_DEFAULT')
    print(ODD_STATUS_DEFAULT)

    print('\nODD_TASK_STATUS (not including steps with default statuses)')
    for k,v in ODD_TASK_STATUS.items():
        print(k.ljust(10), v)

    print('\nODD_PIPELINE_STEPS - shot')
    print(ODD_PIPELINE_STEPS['steps']['Shot'])

    print('\nODD_PIPELINE_STEPS - asset')
    print(ODD_PIPELINE_STEPS['steps']['Asset'])