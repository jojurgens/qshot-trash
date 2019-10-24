"""
To modify the TASK_STATUS for a step, replace STATUS_ASSET[:] or STATUS_SHOT[:]
with a custom list of task. Check that it looks okay in Qwshot, then mail the list to Jo

For example
   TASK_STATUS = _(
                         design  = STATUS_ASSET[:],
                         model   = ['wtg','hld','tchk','rej','omt'],
                         texture = STATUS_ASSET[:],
"""
from copy import deepcopy
import knutsen2 as _knut
PIPELINE_STEPS = deepcopy(_knut.PIPELINE_STEPS)

PIPELINE_STEPS.Asset = ('design',
                        'model',
                        'look',
                        'groom',
                        'shapes',
                        'setdress',
                        'rig',
                        'drape',
                        'assfx')