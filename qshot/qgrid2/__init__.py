GLOBAL_GRID_OPTIONS = {
    'singleclick_edit': False,
    'show_filmstrip_overlay': False,
    'pixmap_thread': True,
    'local_cache': False,
}

if __name__=='__main__':
	import qshot.api
	print 'Start qgrid import'
	import time as _time
	_tm = _time.time()

import columns
import config
import controller
import data
##import delegates.delegates_base as delegates_base
#import delegates
##import delegates.delegates_filmstrip as delegates_filmstrip
##import delegates.editors as editors
import gridCombo
import grouping
import menus
import methods
import model
import store2 as store
import toolbar
import view
import view_manager

if __name__=='__main__':
	all_items = []
	from types import ModuleType
	glob = globals().copy()
	for k, v in glob.items():
		if k not in ('qshot', 'config', '__builtins__', '_time'):
			if isinstance(v, ModuleType):
				if getattr(v, '__all__', None):
					for x in getattr(v, '__all__'):
						if x in all_items:
							print('Duplicate name: %s.%s' % (v.__name__, x))
						else:
							all_items.append(x)
				else:
					print 'Module %s has no __all__' % k


from columns import *
from controller import *
from data import *
from delegates.delegates_base import *
from delegates import *
from delegates.delegates_filmstrip import *
#from delegates.htmlbox_delegate import *
from delegates.editors import *
from gridCombo import *
from grouping import *
from menus import *
from methods import *
from model import *
from store2 import *
from toolbar import *
from view import *
from view_manager import *

if __name__=='__main__':
	print 'Imported modules in {0:.2f}'.format(_time.time()-_tm)

##if __name__=='__main__':
##	import qshot.lib.debug
##	qshot.lib.debug.list_callable(__file__, print_names=True, all_string=True)

##"""
##The ``secret`` argument is just a hack that helps us quickly search for
##occurrences of a method call, and to make sure we don't have calls coming from
##places we don't know ahbout"""
