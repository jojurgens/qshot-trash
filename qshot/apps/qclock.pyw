from __future__ import absolute_import
import os, sys, datetime
if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()

	import qshot
	filters = {'conditions': {'conditions': [{'_hello': u'standalone/TaskWork/SideBar/bx/projectname/e789',
                                'conditions': [['projectname',
                                                'is',
                                                [u'kardemommeby']]],
                                'operator': 'all'},
                               {'_hello': u'standalone/TaskWork/SideBar/bx/username/e789',
                                'conditions': [['username', 'is', qshot.LoggedInUser.shortname],
											   ['date', 'is', datetime.date.today()]],
                                'operator': 'all'}]}}

	import qclock
	qclock.show(filters)

# run with SqLite. Doesn't work with OmniBar
### -sqlite -create_demo_project -sqlite_file C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qclock.db
##sys.argv = [sys.argv[0], '-sqlite', '-create_demo_project',
##			'-sqlite_file', 'C:\\qvisten_pipeline\\QSHOT_DEPLOY-DEV\\qshot-dev\\qclock.db']

