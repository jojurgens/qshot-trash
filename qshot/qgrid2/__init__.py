# Crash FUCK BANG
"""
Gallery/ImageViewer
File "C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgridx\model.py", line 439, in parent
    childItem = self.getItem(index, 'parent')
  File "C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgridx\model.py", line 514, in getItem
    raise ModelFuckFail(msg)
qshot.qgridx.model.ModelFuckFail: item is <type 'list'> (python27-64)
Process terminated with an exit code of -1073741819

  File "C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgridx\model.py", line 439, in parent
    childItem = self.getItem(index, 'parent')
  File "C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qgridx\model.py", line 514, in getItem
    raise ModelFuckFail(msg)
qshot.qgridx.model.ModelFuckFail: item is <type 'list'> (python27-64)
"""

GLOBAL_GRID_OPTIONS = {
    'singleclick_edit': False,
    'show_filmstrip_overlay': False,
    'pixmap_thread': True,
    'local_cache': False,
    'hello': 390291
}
from . import columns
from . import config
from . import controller
from . import data
from . import delegates
from . import gridCombo
from . import grouping
from . import menus
from . import methods
from . import model
from . import store2 as store
from . import toolbar
from . import view
from . import view_manager
from . import formatters
from . import preferences

from .columns import *
from .controller import *

##def _assert_no_dupe_names():
##	all_items = []
##	from types import ModuleType
##	glob = globals().copy()
##	for k, v in glob.items():
##		if k not in ('qshot', 'config', '__builtins__', '_time'):
##			if isinstance(v, ModuleType):
##				if getattr(v, '__all__', None):
##					for x in getattr(v, '__all__'):
##						print '%s.%s' % (v.__name__, x)
##						if x in all_items:
##							print('Duplicate name: %s.%s' % (v.__name__, x))
##						else:
##							all_items.append(x)
##				else:
##					print 'Module %s has no __all__' % k
##_assert_no_dupe_names()
##del _assert_no_dupe_names

from .columns import *
from .controller import *
from .data import *
from .gridCombo import *
from .grouping import *
from .menus import *
from .methods import *
from .model import *
from .store2 import *
from .toolbar import *
from .view import *
from .view_manager import *
from .preferences import *
from .delegates.htmlbox_delegate import *
from .delegates.delegates import *
from .delegates.delegates_base import *
from .delegates.delegates_filmstrip import *