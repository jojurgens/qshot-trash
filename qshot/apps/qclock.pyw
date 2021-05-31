from __future__ import absolute_import
import os, sys, datetime

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()

	from qshot import loggers
	for logname in ('qshot.sync_hours', 'qshot.api', 'qshot.qclock'):
		log = loggers.getLogger(logname)

if 'QSHOT_DEPLOY-DEV' not in __file__:
	if 1:
		import _qshot_bootstrap
		LOGDIR = os.path.join(_qshot_bootstrap.PACKAGE_ROOT, 'logs', 'qclock')
		if not os.path.exists(LOGDIR):
			os.makedirs(LOGDIR)
		NOW = datetime.datetime.now().strftime('%Y-%m-%d_%H.%M.%S')
		#LOGDIR += '/' + NOW
		#os.mkdir(LOGDIR)

		QSHOT_OUTPUT = LOGDIR + '/%s_QCLOCK_OUTPUT.txt' % NOW
		#QSHOT_ERRORS = LOGDIR + '/%s_QSHOT_ERRORS.txt' % NOW
		#QSHOT_LOG    = LOGDIR + '/%s_QSHOT_LOG.txt' % NOW
		##sys.stderr = open(QSHOT_ERRORS, 'w')
		#
		#with open(QSHOT_OUTPUT, 'w') as f:
		#	f.write('SHITBOING: %s\n' % datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S'))
		#STDOUT_FILE = open(QSHOT_OUTPUT, 'w')
		#
		#class Unbuffered:
		#	def __init__(self, stream):
		#		self.stream = stream
		#
		#	def write(self, data):
		#		self.stream.write(data)
		#		self.stream.flush()
		#		STDOUT_FILE.write(data)
		#
		sys.stdout = open(QSHOT_OUTPUT, 'w')

		from qshot.lib.qdebug import Reporter
		rollbar = Reporter('qshot')
		rollbar.attach_rollbar()

##	except Exception as err:
##		pass


if __name__ == '__main__':
	import _init_qt
	_qapp, _splashscreen = _init_qt._show_splashscreen('schedule.jpg')
	print('hello')
	#_splashscreen = None
	from qclock import qclock_gui
	qclock_gui.show(splashscreen=_splashscreen)
	sys.stdout.close()

# run with SqLite. Doesn't work with OmniBar
### -sqlite -create_demo_project -sqlite_file C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qclock.db
##sys.argv = [sys.argv[0], '-sqlite', '-create_demo_project',
##			'-sqlite_file', 'C:\\qvisten_pipeline\\QSHOT_DEPLOY-DEV\\qshot-dev\\qclock.db']
"""




"""