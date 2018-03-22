"""
Set up logging for Qshot. By default, evey log statement is sent over
TCP/IP, to be displayed in the LogWindow gui.

By default, LOGGING is set to False, in which case we just use an empty lambda
in place of log.debug, log.warn, etc. This saves us several function calls on
each call to the logging system.
"""
import time, sys, os, socket, types
import qshot
from _timing import *
from _timing import _time_load
import _qshot_bootstrap

# TODO 2015-06-11: Refactor this so that we just use loglevel?
if 'maya' in sys.executable.lower():
	import pymel.all as p
	LOGGING = (p.optionVar.get('qscripts_logging', False)
	           or _qshot_bootstrap.LOGGING
	           or qshot.USERNAME in ('jo','joju'))
elif 'nuke' in sys.executable.lower():
	LOGGING = _qshot_bootstrap.LOGGING #or 'qshot-dev' in __file__
else:
	LOGGING = _qshot_bootstrap.LOGGING #or 'qshot-dev' in __file__

# The following probably doesnt work:
# If ALWAYS_CREATE_LOGGERS is True, we always create the loggers, so that we
# can start actual logging while a process is running
ALWAYS_CREATE_LOGGERS = False

LOCALS = False
LOG_TO_STDOUT = False

LOADLOG = lambda *x: x
LOADLOG2 = lambda *x: x
_timelog = lambda *x: x
_startup = lambda *x: x


import logging
_LEVELS = {
    'CRITICAL': logging.CRITICAL, # 50
    'ERROR':    logging.ERROR, # 40
    'WARNING':  logging.WARNING, # 30
    'IMPORTANT':logging.INFO + 5, # 15
    'INFO':     logging.INFO, # 20
    'DEBUG':    logging.DEBUG, # 10
    'NAG':      5,
    'NAG2':     4
    }
LOGLEVEL = _LEVELS['NAG2']

CUSTOM_LEVELS = {'debugv': 9,
                 'nag': 8,
                 'insane': 1}

logging.addLevelName(_LEVELS['NAG'], "NAG")
logging.addLevelName(_LEVELS['NAG2'], "NAG2")
logging.addLevelName(_LEVELS['IMPORTANT'], "IMPORTANT")

def nag(self, message, *args, **kws):
	if self.isEnabledFor(_LEVELS['NAG']):
		self._log(_LEVELS['NAG'], message, args, **kws)

def nag2(self, message, *args, **kws):
	if self.isEnabledFor(_LEVELS['NAG2']):
		self._log(_LEVELS['NAG'], message, args, **kws)

def important(self, message, *args, **kws):
	if self.isEnabledFor(_LEVELS['IMPORTANT']):
		self._log(_LEVELS['IMPORTANT'], message, args, **kws)

logging.Logger.nag = nag
logging.Logger.nag2 = nag2
logging.Logger.important = important

DEFAULT = False
THREADS = True

# Disable various Qshot logging
annoying_logging = {
    'Sidebar-debug1': True,
    'Sidebar-debug2': True,
    'Sidebar-debug3': False,

    'qgrid': False,
    'sidebar': False,
    'Accordion.mouseMove': False,
    'view_mouseMoveEvent': DEFAULT,
    'View.getSelected': DEFAULT,
    'Model.data': DEFAULT,
    'Model.flags': DEFAULT,
    'Model.headerData': DEFAULT,
    'Model.index': DEFAULT,
    'Model.parent': DEFAULT,
    'Model.rowCount': DEFAULT,
    'Model.columnCount': DEFAULT,
    'Model.getItem': DEFAULT,
    'Model.columnCount': DEFAULT,
    'Model.setupModelData_addRow': DEFAULT,
    'Model.sort': DEFAULT,
    'Model.group': DEFAULT,
    'TreeView.onColumnResized': DEFAULT,
    'TreeView.thumbnail_resize': DEFAULT,
    'Version.cell': DEFAULT,
    'qt.widgets.CheckBoxCombo': False
}
print_calls = {
    'startup': False,
    'api.query/args': False,
    'sql.find.find_shots - query': False
}



def nada(*x):
	pass

def make_logger(name, level=1):
	if level <= LOGLEVEL:
		return register_logger(name).debug
	else:
		return nada

def Logger__log(self, level, msg, args, exc_info=None, extra=None):
	"""
	Low-level logging routine which creates a LogRecord and then calls
	all the handlers of this logger to handle the record.
	"""
	if not LOGGING:
		return
	#if 'maya' in sys.executable or 'hiero' in sys.executable.lower():
	#	return
	if self.name=='startup':
		if msg.endswith(' 0.0'):
			return
		MAIN_TIMING['startup'].append(msg)

	import logging, logging.handlers
	if INCLUDE:
		if not any([x in self.name for x in EXCLUDE]):
			return
	if any([x in self.name for x in EXCLUDE]):
		return

# test if we need this:
	if logging._srcfile:
		#IronPython doesn't track Python frames, so findCaller throws an
		#exception. We trap it here so that IronPython can use logging.
		try:
			fn, lno, func = self.findCaller()
		except ValueError:
			fn, lno, func = "(unknown file)", 0, "(unknown function)"
	else:
		fn, lno, func = "(unknown file)", 0, "(unknown function)"

	if exc_info:
		import types
		if type(exc_info) != types.TupleType:
			exc_info = sys.exc_info()

	locals_ = sys._getframe(2).f_locals
	if 'self' in locals_:
		#frame_locals = loc(locals_)
		#if frame_locals == '{}':
		#	frame_locals = ''
		func = '%s.%s' % (locals_['self'].__class__.__name__, func)


	#extra = extra or {'args': frame_locals}
	if 'qgrid' in fn and not annoying_logging['qgrid']:
		return
	if not annoying_logging['Accordion.mouseMove'] \
	   and fn in ('AccordionItem.leaveEvent','AccordionItem.enterEvent'):
		return

	if _qshot_bootstrap.LOG_TO_FILE:
		prefix = '- [%s, %i] - %s' % (fn.split('qshot')[-1][1:], lno, func)
		if not msg:
			msg = prefix
		else:
			try:
				msg = '%s - %s' % (prefix, str(msg))
			except:
				msg = 'LOGGING ERROR'

	record = self.makeRecord(self.name, level, fn, lno, msg, args, exc_info, func, extra)
	if LOCALS:
		try:
			record.LOCALS = loc(locals_)
		except Exception as err:
			# incompatibility with other loggers
			return
	self.handle(record)
	return 123



class FakeLogger(object):
	def debug(self, x):
		pass
	def critical(self, x): pass
	def error(self, x): pass
	def info(self, x): pass
	def important(self, x): pass
	def warn(self, x): pass
	def warning(self, x): pass
	def nag(self, x): pass
	def nag2(self, x): pass
_fake_logger = FakeLogger()

def register_logger(name):
	import logging
	if LOGGING or ALWAYS_CREATE_LOGGERS:
		return logging.getLogger(name)
	else:
		return _fake_logger

# ------------------------------------------------------------------------------

def setup(force=False, log_to_stdout=LOG_TO_STDOUT):
	import logging, logging.handlers
	global LOADLOG, LOADLOG2, _timelog, _startup

	if _qshot_bootstrap.LOG_TO_FILE:
		_setup_log_to_file()

	logging.Logger._log = Logger__log
	rootLogger = logging.getLogger('')
	rootLogger.setLevel(LOGLEVEL)

##	logging.addLevelName(CUSTOM_LEVELS['debugv'], "DEBUGV")
##	def debugv(self, message, *args, **kws):
##		# Yes, logger takes its '*args' as 'args'.
##		if self.isEnabledFor(CUSTOM_LEVELS['debugv']):
##			self._log(CUSTOM_LEVELS['debugv'], message, args, **kws)
##	logging.Logger.debugv = debugv

	LOADLOG = register_logger('loading').info
	LOADLOG2 = register_logger('loading').debug
	_timelog = register_logger('timer').debug
	_startup = register_logger('startup').debug

	if log_to_stdout:
		handler = logging.StreamHandler(sys.stdout)
		handler.setLevel(LOGLEVEL) # set it to debug or nag?
		formatter = logging.Formatter('PRINTFUCK %(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s')
	else:
		handler = logging.handlers.SocketHandler('localhost', 9020)

	formatter = logging.Formatter('%(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s')
	handler.setFormatter(formatter)
	rootLogger.addHandler(handler)

def _setup_log_to_file():
	import logging
	logdir = r'C:\qvisten_pipeline\qshot_logs'
	if not os.path.exists(logdir):
		try:
			os.mkdir(logdir)
		except:
			_qshot_bootstrap.LOG_TO_FILE = False
			return

		rootLogger = logging.getLogger('')

		fileHandler = logging.FileHandler(r"N:\kutoppen\editorial\qshot_import\q001.0_animatic_v001\log.log".format(logPath, fileName))
		fileHandler.setFormatter(logFormatter)
		rootLogger.addHandler(fileHandler)

		consoleHandler = logging.StreamHandler()
		consoleHandler.setFormatter(logFormatter)
		rootLogger.addHandler(consoleHandler)

#logfile =  ('%s/qshot_%s_%s_%s_%s.txt' \
#	        % (logdir, qshot.__version__,
#               socket.gethostname(),
#	           os.environ.get('USER', os.environ.get('USERNAME')),
#	           time.strftime("%Y-%m-%d %I-%M%p")))
#
#logging.basicConfig(filename=logfile,
#                    level=0,
#                    #format = '%(levelname)s %(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s')
#                    format='%(asctime)s %(message)s')

def stop():
	global LOGGING
	LOGGING = False
	if 'maya' in sys.executable:
		rootLogger.setLevel(logging.ERROR)
	else:
		rootLogger.setLevel(logging.INFO)


def loc(locals_):
	if not LOCALS:
		return ''
	try:
		loc = locals_.copy()
		for k, v in loc.items():
			if isinstance(v, (list, tuple, dict)):
				1
			if isinstance(v, (list, tuple, dict)) and len(v)>5:
				typ = str(type(v)).split("'")[1]
				loc[k] = '%s(<len: %s>)' % (typ, len(v))

		loc.pop('self', None)
		try:
			loc.update(loc.pop('kwargs', {}))
		except:
			# wtf, check this - ShotPage.__init__
			pass
		loc.update(loc.pop('swallow', {}))

		argstring = []
		for k, v in loc.items():
			if isinstance(v, basestring):
				argstring.append("%s='%s'" % (k, v))
			else:
				argstring.append("%s=%s" % (k, v))

		return ', '.join(argstring)
	except Exception as err:
		return str(err)


def get_logname(path):
##	root = qshot.ROOT_PACKAGE.replace('\\','/')
##	path2 = path.replace('\\','/').replace(root,'')
	path2 = path.replace('\\','/')
	if '/qshot' in path2:
		path2 = 'qshot/'+path2.split('/qshot/')[-1]

	if '/qscripts/' in path2:
		path2 = 'qscripts/'+path2.split('/qscripts/')[-1]
	if '/published/' in path2:
		path2 = 'qload/'+path2.split('/published/')[-1]
	if '/apps/snapshot/' in path2:
		path2 = 'qload/snapshot/'+path2.split('/snapshot/')[-1]
	path2 = path2.split('/site-packages/')[-1]
	path2 = path2.split('.py')[0]
	#for thing in ('qscripts','qshot','qload','qrender','qpublish'):
	#	if thing in path2:
	#		path2 = path2.split('/%s/' % thing)[-1]
	#		print '.'+thing+path2.replace('/','.')
	return path2.replace('/','.')

def setLevel(level):
	import logging
	rootLogger = logging.getLogger()
	rootLogger.level
	rootLogger.setLevel(level)

	#LOG = register_logger('qshot.loggers')
	#LOG.debug('log level 10 - DEBUG')
	#LOG.info('log level 20 - INFO')
	#LOG.warn('log level 30 - WARN')
	#LOG.error('log level 40 - ERROR')
	#LOG.critical('log level 50 - CRITICAL')


def _make_sidebar_loggers(name): # qshot only
	NAG     = annoying_logging['Sidebar-debug2']
	LOGALOT = annoying_logging['Sidebar-debug3']
	logger = register_logger(name)
	return (logger.warn, logger.info, logger.debug, logger.error)


def _make_sidebar_loggers2(what, name):
	#NAG     = annoying_logging[what] > 1
	#LOGALOT = annoying_logging['Sidebar-debug3']
	logger = register_logger(name)
	return (logger.warn, logger.info, logger.debug, logger.error)

if LOGGING or ALWAYS_CREATE_LOGGERS:
	setup()