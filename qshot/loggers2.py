# https://stackoverflow.com/questions/39492471/how-to-extend-the-logger-logging-class
# https://github.com/symbolix/xlog_example
import os, sys, time
import traceback
import logging
import logging.handlers
from logging import *
from _timing import _time_load, timing, print_timing, TIMING_QUERY, MAIN_TIMING

DEBUG2 = logging.DEBUG + 5
NOTICE = logging.INFO + 5
NAG = 5
NAG2 = 4

logging.addLevelName(NAG, "NAG")
logging.addLevelName(NAG2, "NAG2")
logging.addLevelName(NOTICE, "NOTICE")
logging.addLevelName(DEBUG2, "DEBUG2")

_NULLHANDLER = logging.NullHandler
FORMATTING_TEMPLATE = '%(levelname)5s %(asctime)s - %(name)s - %(lineno)s : %(funcName)s - %(message)s'# (%(levelname)s)


EXTRA_LOGGERS_NAMES = {
    'prefs': 'qshot.PREFS',
    'note': 'qshot.NOTE',
    'sidebar': 'qshot.SIDEBAR',
    'build': 'qshot.BUILD',
    'load': 'qshot.LOAD',
    'qgrid': 'qshot.qgrid2',
    'explorer': 'qshot.EXPLORER',
    'explorer_old': 'qshot.EXPLORER_OLD'
}
EXTRA_LOGGERS = [x.replace('qshot.', '') for x in EXTRA_LOGGERS_NAMES]

class QshotLogger(logging.getLoggerClass()):
	def __init__(self, name, level=logging.NOTSET):
		super(QshotLogger, self).__init__(name, level)
		self._print = 666

		# Hack: Set emittedNoHandlerWarning to 1, to avoid that annoying
		# 'No handlers could be found for logger...' message until
		# we can fix it for real
		self.manager.emittedNoHandlerWarning = 1

	def __repr__(self):
		return "<%s (%s) at %s>" % (str(self.__class__).split("'")[1],
		                            self.name,
		                            hex(id(self)).upper().replace('X', 'x'))

	def _log(self, level, msg, args, exc_info=None, extra=None, frame=None, **kwargs):
		"""
		Low-level logging routine which creates a LogRecord and then calls
		all the handlers of this logger to handle the record.
		"""
		if self._print <= level:
			print(msg)

		# Hack: Set this emittedNoHandlerWarning to 1, to avoid that annyoing
		# 'No handlers could be found for logger...' message until
		# I can fix it for real
		self.manager.emittedNoHandlerWarning

		logging.Logger._log
		# If `frame`, use tracback instead of original method, so that we can walk
		# further up the stack. This is useful when the main function calls another
		# function that does the actual logging, but we want the original message
		# file, name and line number to show up in the log.
		# This isnt implemented on the public logging functions yet, and actually
		# just calling this method diretly has the exact same effect, but anyway...
		if frame is not None:
			tb = traceback.extract_stack()
			fn, lno, func, x = tb[frame]
			print fn, lno, func, msg
		else:
			fn, lno, func = self.findCaller()

		# ---------------------------------------------------------------------

		# hack: Add name of class to function name where applicable.
		if 'classname' in kwargs:
			# Class name passed by caller. This is useful when caller is a classmethod, for example
			func = '%s.%s' % (kwargs['classname'], func)
		else:
			locals_ = sys._getframe(2).f_locals
			if 'self' in locals_:
				func = '%s.%s' % (locals_['self'].__class__.__name__, func)

		record = self.makeRecord(self.name, level, fn, lno, msg, args, exc_info, func, extra)
		self.handle(record)

	def nag(self, msg, *args, **kwargs):
		if ((self.name.startswith('qshot') and NAG < QSHOT_LOGGER.level)
		    and not any([self.name.startswith('qshot.'+x) for x in EXTRA_LOGGERS])): # and NAG < GLOBAL_LEVEL:
			return
		if self.isEnabledFor(NAG):
			kwargs['caller_args'] = kwargs.pop('args', None)
			self._log(NAG, msg, args, **kwargs)

	def nag2(self, msg, *args, **kwargs):
		if ((self.name.startswith('qshot') and NAG2 < QSHOT_LOGGER.level)
		    and not any([self.name.startswith('qshot.'+x) for x in EXTRA_LOGGERS])): # and NAG2 < GLOBAL_LEVEL:
			return
		if self.isEnabledFor(NAG2):
			kwargs['caller_args'] = kwargs.pop('args', None)
			self._log(NAG2, msg, args, **kwargs)

	def debug2(self, msg, *args, **kwargs):
		if ((self.name.startswith('qshot') and DEBUG2 < QSHOT_LOGGER.level)
		    and not any([self.name.startswith('qshot.'+x) for x in EXTRA_LOGGERS])): # and DEBUG2 < GLOBAL_LEVEL:
			return
		if self.isEnabledFor(DEBUG2):
			kwargs['caller_args'] = kwargs.pop('args', None)
			self._log(DEBUG2, msg, args, **kwargs)

	def notice(self, msg, *args, **kwargs):
		if ((self.name.startswith('qshot') and NOTICE < QSHOT_LOGGER.level)
		    and not any([self.name.startswith('qshot.'+x) for x in EXTRA_LOGGERS])): # and NOTICE < GLOBAL_LEVEL:
			return
		if self.isEnabledFor(NOTICE):
			kwargs['caller_args'] = kwargs.pop('args', None)
			self._log(NOTICE, msg, args, **kwargs)
	important = notice

	# The remainder are copies of code from Python's original logging class,
	# with some extra hacks to stop the logging calls early, without making
	# further method calls. This makes some difference speed wise when we
	# have thousands of calls to the logger happening quickly.
	def debug(self, msg, *args, **kwargs):
		if ((self.name.startswith('qshot') and DEBUG < QSHOT_LOGGER.level)
		    and not any([self.name.startswith('qshot.'+x) for x in EXTRA_LOGGERS])): # and DEBUG < GLOBAL_LEVEL:
			return
		if self.isEnabledFor(DEBUG):
			self._log(DEBUG, msg, args, **kwargs)

	def info(self, msg, *args, **kwargs):
		if ((self.name.startswith('qshot') and INFO < QSHOT_LOGGER.level)
		    and not any([self.name.startswith('qshot.'+x) for x in EXTRA_LOGGERS])): # and INFO < GLOBAL_LEVEL:
			return
		if self.isEnabledFor(INFO):
			self._log(INFO, msg, args, **kwargs)

	def warning(self, msg, *args, **kwargs):
		if ((self.name.startswith('qshot') and WARNING < QSHOT_LOGGER.level)
		    and not any([self.name.startswith('qshot.'+x) for x in EXTRA_LOGGERS])): # and WARNING < GLOBAL_LEVEL:
			return
		if self.isEnabledFor(WARNING):
			self._log(WARNING, msg, args, **kwargs)

	warn = warning

	def error(self, msg, *args, **kwargs):
		if ((self.name.startswith('qshot') and ERROR < QSHOT_LOGGER.level)
		    and not any([self.name.startswith('qshot.'+x) for x in EXTRA_LOGGERS])): # and ERROR < GLOBAL_LEVEL:
			return
		if self.isEnabledFor(ERROR):
			self._log(ERROR, msg, args, **kwargs)

	def RAISE(self, msg, *args, **kwargs):
		"""
		Raise ``qshot.exc.DebugError`` if debug mode is on, otherwise log an
		Exception message. This is for catching none-critical errors that are
		allowed to happen when running in production mode
		"""
		import qshot.core.support
		if qshot.core.support._DIE_ON_ALL:
			raise qshot.exc.DebugError(msg)
		else:
			try:
				raise qshot.exc.DebugError(msg)
			except exception as err:
				self.exception(err)

##	def exception(self, msg, *args, **kwargs):
##		"""
##		Delegate an exception call to the underlying logger, after adding
##		contextual information from this adapter instance.
##		"""
##		currentLevel = self.level
##		if currentLevel > ERROR:
##			# Temporarily change logging level to ensure that this is shown
##			self.level = ERROR
##		kwargs["exc_info"] = 1
##		self._log(ERROR, msg, args, **kwargs)
##
##		if currentLevel > ERROR:
##			# Restore level, if required
##			self.level = currentLevel

	def critical(self, msg, *args, **kwargs):
		if CRITICAL < QSHOT_LOGGER.level: # and KUK < GLOBAL_LEVEL:
			return
		if self.isEnabledFor(CRITICAL):
			self._log(CRITICAL, msg, args, **kwargs)

	# A few extra methods for use when redirecting print statements to the logger
	def close(self):
		pass
	def flush(self):
		pass
	def write(self, *args):
		self._log(NOTICE, u' '.join(args), [])


logging.setLoggerClass(QshotLogger)

QSHOT_LOGGER = logging.getLogger('qshot')

def _getDefaultLevel():
	if os.getenv('LOGLEVEL') not in ('', '0'):
		logLevel = os.getenv('LOGLEVEL')
		if all([x.isdigit() for x in str(logLevel)]):
			logLevel = int(logLevel)
		elif logLevel in logging._levelNames:
			logLevel = logging._levelNames[logLevel]
	else:
		logLevel = WARN
	return logLevel
QSHOT_LOGGER.level = _getDefaultLevel()

if not os.getenv('QSHOT_LOGGER_PROPAGATE'):
	# Avoid passing log events up to the root logger, so that we don't get duplicate
	# log messages being printed in cases where both the Qshot logger and the root
	# logger have an stdout handler.
	# https://docs.python.org/2/library/logging.html#logging.Logger.propagate
	QSHOT_LOGGER.propagate = False
LOGGERS = {'qshot': QSHOT_LOGGER}

def getLogger(name, level=0):
	logger = logging.getLogger(name)
	if level:
		logger.setLevel(level)
	LOGGERS[name] = logger
	return logger

# Various loggers that are disabled by default, to avoid insane amounts of
# logging on things we usually don't need to see
getLogger('qshot.PREFS').setLevel(WARN)

LOADLOG = getLogger('qshot.LOADING.load')
getLogger('qshot.LOADING').setLevel(WARN)

for x in EXTRA_LOGGERS:
	getLogger('qshot.'+x).setLevel(INFO)
getLogger('qshot.EXPLORER2').setLevel(DEBUG)

def getLogName(path):
	"""Qshot/Qvisten hack"""
	import qshot
	#qshot.RAISE_HELL('getLogName')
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
	#qshot.RAISE_HELL('QSHOT_LOGGER.setLevel')
	QSHOT_LOGGER.setLevel(level)

def addSocketHandler(logger=None, format_template=FORMATTING_TEMPLATE):
	logger = logger or QSHOT_LOGGER
	if getattr(logger, '_socketHandler', False):
		return
	handler = logging.handlers.SocketHandler('localhost', 9020)
	formatter = logging.Formatter(format_template)
	handler.setFormatter(formatter or formatter)

	logger.addHandler(handler)
	logger._socketHandler = True

def addStdoutHandler(logger=None, format_template=FORMATTING_TEMPLATE):
	if isinstance(logger, basestring):
		logger = getLogger(logger)
	else:
		logger = logger or QSHOT_LOGGER
	if getattr(logger, '_stdoutHandler', False):
		return
	handler = logging.StreamHandler(sys.stdout)
	formatter = logging.Formatter(format_template)
	handler.setFormatter(formatter or formatter)

	logger.addHandler(handler)
	logger._stdoutHandler = True

def addFileHandler(logger=None, logfile='',
                   format_template=FORMATTING_TEMPLATE,
                   error_handling='warn'):
	logger = logger or QSHOT_LOGGER
	logdir = os.path.dirname(logfile)

	try:
		if not os.path.exists(logdir):
			os.makedirs(logdir)
	except:
		msg = 'Failed to create log output folder at %s' % logdir
		if error_handling.startswith('warn'):
			logger.warn(msg)
			return
		elif error_handling=='ignore':
			return
		else:
			raise OSError(msg)

	handler = logging.FileHandler(logfile)
	formatter = logging.Formatter(format_template)
	handler.setFormatter(formatter)
	logger.addHandler(handler)

def showWindow(level=DEBUG):
	"""Enable logging over TCP/IP and show the funky Qt LogWindow"""
	import qshot
	import subprocess
	addSocketHandler()
	#cmd = '"%s" "%s/logview/MAIN.pyw"' % (qshot._PYTHONW, qshot.VENDOR_DIR)
	cmd = '%s %s' % (qshot._PYTHONW, r'C:\qvisten_pipeline\qshot\packages\logview\logview\MAIN.pyw')
	print(cmd)
	subprocess.Popen(cmd)
	QSHOT_LOGGER.setLevel(DEBUG)

def chooseLevel(logger, tm, treshold=0.5):
	if tm < treshold:
		return logger.nag
	elif tm < treshold * 1.01:
		return logger.debug
	elif tm < treshold * 3:
		return logger.info
	#elif tm < treshold * 4:
	return logger.warn

def calltime(treshold, log=None):
	"""
	Decorator to time a function and log the time it took. The log level is
	selected based on how much time the call took."""
	def decorator(func):
		def wrapper(*args, **kwargs):
			if log is None:
				class_ = args[0]
				logg = getattr(class_, '_log',  getattr(class_, 'log', None))
			else:
				logg = log

			tm = time.time()
			result = func(*args, **kwargs)
			tm = time.time()-tm

			logfunc = chooseLevel(logg, tm, treshold)
			logfunc('{}() took {:.2f} seconds'.format(func.func_name, tm))
			#print('{}() took {:.2f} seconds'.format(func.func_name, tm))

			return result
		return wrapper
	return decorator

# -----------------------------------------------------------------------------

# Ugly old, mostly deprecated crap
def _make_sidebar_loggers(name): # qshot only
	from qshot.config.debug2 import ANNOYING_LOGGING
	NAG     = ANNOYING_LOGGING['Sidebar-debug2']
	LOGALOT = ANNOYING_LOGGING['Sidebar-debug3']
	logger = getLogger(name)
	return (logger.info, logger.debug, logger.nag, logger.nag2)

class FakeLogger(object):
	def debug(self, *x, **xx):
		pass
	def critical(self, *x, **xx): pass
	def error(self, *x, **xx): pass
	def info(self, *x, **xx): pass
	def notice(self, *x, **xx): pass
	def warn(self, *x, **xx): pass
	def warning(self, *x, **xx): pass
	def nag(self, *x, **xx): pass
	def nag2(self, *x, **xx): pass
	def exception(self, x): pass
	def setLevel(self, x): pass
# ------------------------------------------------------------------------------

def logLevelMenu(parent):
	"""
	Build a custom Qshot menu for enabling various loggers - both the default
	Qshot loggers, and additional loggers listed in EXTRA_LOGGERS. Also activates
	log broadcasting.
	"""
	# Main class is inside this function, so that loggers don't import Qt
	from functools import partial
	from logging import _levelNames
	from qshot import constants as c
	from qshot.qt import QtGui, QtCore
	import qshot.qt.qthelpers as qth
	LOG = getLogger('LogLevelMenu')
	LOG.setLevel(DEBUG)

	class LogLevelMenu(QtGui.QMenu):
		def __init__(self, parent):
			super(LogLevelMenu, self).__init__(parent)

		def showEvent(self, e):
			super(LogLevelMenu, self).showEvent(e)
			self.populate()

		def populate(self):
			#settings = QtCore.QSettings('qlog', 'logLevels')
			#settings = dict((k, settings.value(k) for k in settings.allKeys()))
			self.clear()
			qshotLogger = getLogger('qshot')
			qth.makeAction(self, 'Show LogWindow',
					       lambda: self.parent().app.execute_command(c.CMD_SHOW_LOGWINDOW))
			qth.makeAction(self, 'Broadcast Log',
					       lambda: addSocketHandler(),
					       enabled = not getattr(qshotLogger, '_socketHandler', False),
					       checkable = True,
					       checked = getattr(qshotLogger, '_socketHandler', False))
			self.addSeparator()

			currentLevelName = _levelNames.get(qshotLogger.level)
			for name in ('WARNING', 'NOTICE', 'INFO', 'DEBUG', 'NAG', 'NAG2'):
				qth.makeAction(self, name,
						       lambda x, lv=name: qshotLogger.setLevel(lv),
						       checkable = True,
						       checked=name==currentLevelName)

			self.addSeparator()
			allLevels = sorted([(k,v) for k, v in _levelNames.items() if isinstance(k, int)])[1:]

			loggers = ['', 'qshot'] + ['qshot.'+x for x in EXTRA_LOGGERS]
			for logName in loggers:
				logger = getLogger(logName)
				currentLevel = logger.level
				curentLevelName = _levelNames.get(currentLevel)

				logNameText = 'ROOT' if logName=='' else logName.replace('qshot.', '')
				customLoggerMenu = QtGui.QMenu('%s (%s)' % (logNameText, curentLevelName), self)
				self.addMenu(customLoggerMenu)

				for levelValue, levelName in allLevels:
					qth.makeAction(customLoggerMenu, levelName,
							       partial(self.setLogLevel, logName, levelValue),
							       checkable = True,
							       checked = currentLevel == levelValue)

			self.addSeparator()
			allLoggersMenu = QtGui.QMenu('All', self)
			self.addMenu(allLoggersMenu)
			for levelValue, levelName in allLevels:
				qth.makeAction(allLoggersMenu, levelName,
						       partial(self.setLogLevelAll, levelValue),
						       checkable = True,
						       checked = qshotLogger.level == levelValue)

		def setLogLevel(self, logname, level):
			LOG.info('setLogLevel %s=%s' % (logname, level))
			logger = getLogger(logname)
			logger.setLevel(level)
			if logname=='qshot.qgrid2':
				getLogger('qshot.gui.pages.entity_grid.PageGrid').level = level

			# Should maybe support restoring levels from QSettings. Deal with later
			##from qshot.qt import QtGui, QtCore, Qt
			##settings = QtCore.QSettings('qlog', 'logLevels')
			##settings[logname] = level

		def setLogLevelAll(self, level):
			loggers = ['', 'qshot'] + ['qshot.'+x for x in EXTRA_LOGGERS]
			for logname in loggers:
				LOG.info('setLogLevelAll %s=%s' % (logname, level))
				getLogger(logname).setLevel(level)

	return LogLevelMenu(parent)

def _demo(log, prefix='', echo=True):
	def log_stuff(log):
		log.debug('debug message (%i)' %  DEBUG)
		log.info('info message (%i)' %  INFO)
		log.warn('warning message (%i)' %  WARN)
		log.error('error message (%i)' %  ERROR)
		log.critical('error message (%i)' %  CRITICAL)
	assert isinstance(log, QshotLogger)
	default_level = log.level

	if echo:
		print('\nWith default level')
	log_stuff(log)

	if echo:
		print('\nLog instance set to level ERROR')
	log.setLevel(ERROR)
	log_stuff(log)
	log.setLevel(default_level)

	if echo:
		print('\nWith global level set to CRITICAL')
	QSHOT_LOGGER.setLevel(CRITICAL)
	log_stuff(log)
	QSHOT_LOGGER.setLevel(DEBUG)

if __name__ == '__main__':
	import time
	tm = time.time()
	QSHOT_LOGGER.setLevel(DEBUG)
	_demo(QSHOT_LOGGER)