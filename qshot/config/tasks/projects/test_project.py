from __future__ import print_function
from qshot.lib.dicts import sdict, odict
_ = sdict
# ------------------------------------------------------------------------------


STATUS_DEFAULT = [
    'wtg',   # Not Ready
    'hand',  # Handout
    'rdy',   # Ready
    'urg',   # Ready
    'ip',    # In Progress
    'pend',
    'started',
    'run',
    'wait',  # Wait
    'rsum',  # Resume
    'view',  # View
    'rev',   # To Approval
    'apr',   # Approved
    'rej',   # Rejected
    'tchk',  # TeckCheck
    #'tfix',  # TechFix
    'wish',  # WishList
    'fin',   # Final
    #'hld',  # Stopped
    'omt',   # Omit
    'hld',   # Stopped
    'stop',  # Stop
]
STATUS_DEFAULT = ['wtg', 'hand', 'rdy', 'dlvr', 'slap', 'prw', 'prw_apr', 'urg', 'ip', 'hld', 'smhld',
                  'prv_ip', 'prv_fin', 'pend', 'cloud_pend', 'cloud_run', 'started', 'run', 'view',
                  'rev', 'apr', 'rej', 'cmpt', 'tchk', 'tfix', 'wish', 'fin', 'omt', 'Omit', 'ign',
                  'paused', 'vwd', 'shoot_done', 'resized', 'denoised', 'stbrd_1', 'edit_1',
                  'audio_xsheet_error', 'audio_error', 'audio_fixed', 'audio_correct', 'edit_error',
                  'conform_error', 'conform_error_fixed', 'merge_shots', 'split_shots', 'retime',
                  'length_change', 'tv_crowd', 'missing', 'new', 'in_edit', 'test', 'unknown', 'use_cleanup',
                  'deflickered', 'autocrop', 'purge', 'purged', 'moved', 'redo', 'anim_ready', 'unread',
                  'read', 'closed']

TASK_STATUS = _(# SHOT steps - only overrides; anim light comp etc are same as always
                     # ASSET steps (only overrides)
                     design  = STATUS_DEFAULT[:],
                     model   = STATUS_DEFAULT[:],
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
                          'texture',
                          'look',
                          'fur',
                          'drape',
                          'groom',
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
    print('STATUS_DEFAULT')
    print(STATUS_DEFAULT)

    print('\nTASK_STATUS (not including steps with default statuses)')
    for k,v in TASK_STATUS.items():
        print(k.ljust(10), v)

    print('\nODD_PIPELINE_STEPS - shot')
    print(ODD_PIPELINE_STEPS['steps']['Shot'])

    print('\nODD_PIPELINE_STEPS - asset')
    print(ODD_PIPELINE_STEPS['steps']['Asset'])