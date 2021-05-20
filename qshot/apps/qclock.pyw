from __future__ import absolute_import
import os, sys, datetime
if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()

##	import _init_qt
##	_qapp, _splashscreen = _init_qt._show_splashscreen('schedule.jpg')
	_splashscreen = None
	from qclock import qclock_gui
	qclock_gui.show(splashscreen=_splashscreen)

# run with SqLite. Doesn't work with OmniBar
### -sqlite -create_demo_project -sqlite_file C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qclock.db
##sys.argv = [sys.argv[0], '-sqlite', '-create_demo_project',
##			'-sqlite_file', 'C:\\qvisten_pipeline\\QSHOT_DEPLOY-DEV\\qshot-dev\\qclock.db']

