from qshot.lib.dicts import sdict, odict
_ = sdict
# ------------------------------------------------------------------------------


STATUS = ['wtg', # Not Ready
          'rdy', # Ready
          'ip',  # In Progress
          'view',# View
          'rev', # To Approval
          'apr', # Approved
          'rej', # Rejected
          'fin', # Final
          'hld', # Stopped
          'omt', # Omit
          #'smhld'# On Hold
          ]


PIPELINE_STEPS = _(
    steps = _(Asset    = ('design',
                          'model',
                          'paint',
                          'texture',
                          'shading',
                          'shapes',
                          'rig'),
              Shot     = ('layout',
                          'block', 
                          'anim', 
                          'light', 
                          'vfx', 
                          'comp'),
              Sequence = ('layout',
                          'block', 
                          'anim', 
                          'light', 
                          'vfx', 
                          'comp'),
              ),
    status = _(Task = STATUS)
    )