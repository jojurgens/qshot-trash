# https://stackoverflow.com/questions/39492471/how-to-extend-the-logger-logging-class
# https://github.com/symbolix/xlog_example
from __future__ import print_function, absolute_import

import os, sys, time
import traceback
from copy import deepcopy
import logging
import logging.handlers
from logging import DEBUG, INFO, WARN, ERROR, CRITICAL # type: ignore

import qshot
#from qshot.core._timing import _time_load, timing, print_timing, TIMING_QUERY, MAIN_TIMING # type: ignore
from qshot.qsix import basestring, unicode


DEBUG2 = logging.DEBUG + 5
NOTICE = logging.INFO + 5
NAG = 5
NAG2 = 4
PRINT = 100

logging.addLevelName(NAG, "NAG")
logging.addLevelName(NAG2, "NAG2")
logging.addLevelName(NOTICE, "NOTICE")
logging.addLevelName(PRINT, "PRINT")
logging.addLevelName(DEBUG2, "DEBUG2")

## CRITICAL ERROR WARNING NOTICE INFO DEBUG NAG NAG2
## re.findall(r'\b(CRITICAL|ERROR|WARNING|NOTICE|INFO|DEBUG|NAG|NAG2)\b', text)

if sys.version_info.major==3:
	_levelNames = logging._nameToLevel # type: ignore
	_levelNames.update({v: k for k, v in _levelNames.items()})
else:
	from logging import _levelNames # type: ignore

_NULLHANDLER = logging.NullHandler
#_FORMATTING_TEMPLATE = '%(levelname)5s %(asctime)s - %(name)s - %(filename)s:%(lineno)s - %(funcName)s - %(message)s'# (%(levelname)s)
#_FORMATTING_TEMPLATE = '%(name)s - %(lineno)s : %(funcName)s - %(message)s # %(levelname)5s %(asctime)s'# (%(levelname)s)
_FORMATTING_TEMPLATE = '%(message)s  //  %(funcName)s() - %(filename)s, line %(lineno)s  //  %(levelname)s,  %(asctime)s '

EXTRA_LOGGERS_NAMES = {
    'prefs':    'qshot.gui.PREFS',
    'note':     'qshot.gui.NOTE',
    'sidebar':  'qshot.gui.SIDEBAR',
    'build':    'qshot.gui.BUILD',
    'load':     'qshot.gui.LOAD',
    'qgrid':    'qshot.gui.qgrid',
    'explorer': 'qshot.gui.EXPLORER',
    'explorer_old': 'qshot.EXPLORER_OLD'
}
_EXTRA_LOGGERS = [x.replace('qshot.', '') for x in EXTRA_LOGGERS_NAMES]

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
		if self.name=='qshot.stdout' and msg=='\n':
			qshot.RAISE_HELL('ballz')
		if isinstance(level, str):
			raise TypeError('level must be int')
		if self._print <= level:
			print(msg)

		# Hack: Set this emittedNoHandlerWarning to 1, to avoid that annyoing
		# 'No handlers could be found for logger...' message until
		# I can fix it for real
		self.manager.emittedNoHandlerWarning

		# If `frame`, use tracback instead of original method, so that we can walk
		# further up the stack. This is useful when the main function calls another
		# function that does the actual logging, but we want the original message
		# file, name and line number to show up in the log.
		# This isnt implemented on the public logging functions yet, and actually
		# just calling this method diretly has the exact same effect, but anyway...
		if frame is not None:
			tb = traceback.extract_stack()
			fn, lno, func, x = tb[frame]
		else:
			if sys.version_info.major==3:
				fn, lno, func, sinfo = self.findCaller()
			else:
				fn, lno, func = self.findCaller()

		if self.name=='qshot.stdout' and fn.endswith('pprint.py'):
			return

		if not msg or not msg.strip():
			# If empty message, use the fucntion name
			msg = '<%s: %s>' % (func , lno)

		# ---------------------------------------------------------------------

		# DEPRECATEDISH: Add name of class to function name where applicable.
		##if 'classname' in kwargs:
		##	# Class name passed by caller. This is useful when caller is a classmethod, for example
		##	func = '%s.%s' % (kwargs['classname'], func)
		##else:
		locals_ = sys._getframe(2).f_locals
		if 'self' in locals_:
			func = '%s.%s' % (locals_['self'].__class__.__name__, func)

		record = self.makeRecord(self.name, level, fn, lno, msg, args, exc_info, func, extra)
		# Todo: Replace the call to self.handle(), self.filter() and self.callHandlers()
		# with the code from the original method, to save ourself an expensive method call.
		# FixMe: Replace filter as well
		self.handle(record)


	# ------------------------------------------------------------------------------------------------
	# A few extra log methods, and replacement of the default debug(), info() etc methods.
	# These all repeat the same code in order to avoid the calls to  `self.isEnabledFor()`
	# and  self.getEffectiveLevel() that the default logging methods make. This is to avoid
	# extra method calls, as this can can make a certain amount of difference speed-wise when
	# emitting thousands of log statements.
	# info(), warn(), critical() and error() are called a lot less often (presumably), so we
	# won't bother overriding them here

	def nag(self, msg, *args, **kwargs):
		self.isEnabledFor(NAG)
		if self.manager.disable >= NAG:
			return
		logger = self
		while logger:
			if logger.level:
				if logger.level <= NAG:
					self._log(NAG, msg, args, **kwargs)
				return
			logger = logger.parent

	def nag2(self, msg, *args, **kwargs):
		if self.manager.disable >= NAG2:
			return
		logger = self
		logger = self
		while logger:
			if logger.level:
				if logger.level <= NAG2:
					self._log(NAG2, msg, args, **kwargs)
				return
			logger = logger.parent

	def debug2(self, msg, *args, **kwargs):
		if self.manager.disable >= DEBUG2:
			return
		logger = self
		while logger:
			if logger.level:
				if logger.level <= DEBUG2:
					self._log(DEBUG2, msg, args, **kwargs)
				return
			logger = logger.parent

	def notice(self, msg, *args, **kwargs):
		if self.manager.disable >= NOTICE:
			return
		logger = self
		while logger:
			if logger.level:
				if logger.level <= NOTICE:
					self._log(NOTICE, msg, args, **kwargs)
				return
			logger = logger.parent
	important = notice

	def debug(self, msg, *args, **kwargs):
		if self.manager.disable >= DEBUG:
			return
		logger = self
		while logger:
			if logger.level:
				if logger.level <= DEBUG:
					self._log(DEBUG, msg, args, **kwargs)
				return
			logger = logger.parent

	def info(self, msg, *args, **kwargs):
		if self.manager.disable >= INFO:
			return
		logger = self
		while logger:
			if logger.level:
				if logger.level <= INFO:
					self._log(INFO, msg, args, **kwargs)
				return
			logger = logger.parent

	def RAISE(self, msg, *args, **kwargs):
		"""
		Raise ``qshot.exc.DebugError`` if debug mode is on, otherwise log an
		Exception message. This is for catching none-critical errors that are
		allowed to happen when running in production mode
		"""
		# Probably deprecate this. Too much of a good thing
		import qshot.core.support
		if qshot.core.support._DIE_ON_ALL:
			raise qshot.exc.DebugError(msg)
		else:
			try:
				raise qshot.exc.DebugError(msg)
			except exception as err:
				self.exception(err)

	# A few extra methods for use when redirecting print statements to the logger
	def close(self):
		pass
	def flush(self):
		pass
	def write(self, *args):
		if args[0]=='\n':
			return
		self._log(NOTICE, u' '.join(args), [])


##logging.setLoggerClass(QshotLogger) # NO NO NO!

QSHOT_LOGGER = logging.getLogger('qshot')
QLOAD_LOGGER = logging.getLogger('qload')

# Avoid passing log events up to the root logger, so that we don't get duplicate
# log messages being printed in cases where both the Qshot logger and the root
# logger have an stdout handler.
# https://docs.python.org/2/library/logging.html#logging.Logger.propagate
QSHOT_LOGGER.propagate = False
QLOAD_LOGGER.propagate = False

def _getDefaultLevel():
	if os.getenv('LOGLEVEL') not in ('', '0'):
		logLevel = os.getenv('LOGLEVEL')
		if all([x.isdigit() for x in str(logLevel)]):
			logLevel = int(logLevel)
		elif logLevel in _levelNames:
			logLevel = _levelNames[logLevel]
	else:
		logLevel = WARN
	return logLevel


def getLogger(name, level=logging.NOTSET, loggerClass=QshotLogger):
	# type: (str, int, object) -> QshotLogger
	# Some butt ugly hacking to use QShot logger
	# on all loggers inited by this function
	current_class = logging.Logger.manager.loggerClass # type: ignore

	logging.Logger.manager.loggerClass = loggerClass # type: ignore # oh just shut up, studpid type hint fucker
	logger = logging.Logger.manager.getLogger(name) # type: QshotLogger # type checking goes bananas otherwise

	# restore
	logging.Logger.manager.loggerClass = current_class # type: ignore

	if level:
		logger.setLevel(level)
	return logger # type: QshotLogger


class StdoutLogger(QshotLogger):
	def __init__(self, *args, **kwargs):
		super(StdoutLogger, self).__init__(*args, **kwargs)

	def _log(self, level, msg, args, exc_info=None, extra=None, frame=None, **kwargs):
		if '\n' in msg:
			# For print statements that span multiple lines, insert a linebreak at
			# the beginning so that the first line appears aligned iwth the remainder.
			msg = '...\n' + msg

		if frame is not None:
			tb = traceback.extract_stack()
			fn, lno, func, x = tb[frame]
		else:
			if sys.version_info.major==3:
				fn, lno, func, sinfo = self.findCaller()
			else:
				fn, lno, func = self.findCaller()

		if fn.endswith('pprint.py'):
			return

		record = self.makeRecord(self.name, level, fn, lno, msg, args, exc_info, func, extra)
		self.handle(record)

	# A few extra methods for use when redirecting print statements to the logger
	def close(self):
		pass

	def flush(self):
		pass

	def write(self, *args):
		if args[0]=='\n':
			return
		self._log(PRINT, u' '.join(args), [])

STDOUT_LOGGER = getLogger('qshot.stdout', PRINT, StdoutLogger) # type: StdoutLogger # type: ignore
##STDOUT_LOGGER.propagate = False
##STDOUT_LOGGER.setLevel(100)

# Various loggers that are disabled by default, to avoid insane amounts of
# logging on things we usually don't need to see
getLogger('qshot.PREFS', WARN)

LOADLOG = getLogger('qshot.gui.LOAD.load', WARN)

for x in _EXTRA_LOGGERS:
	getLogger('qshot.'+x).setLevel(INFO)


def _basjeHack(d, key='_hello'):
	if not isinstance(d, dict):
		return

	to_pop = []
	for k, v in d.items():
		if k == key:
			to_pop.append(k)
		elif isinstance(v, dict):
			_basjeHack(v, key)
		elif isinstance(v, list):
			for item in v:
				_basjeHack(item, key)

	for k in to_pop:
		d.pop(k)

def shortenedLog(logger, level, message='', args=None):
	"""Limit length of log statements"""
	if logger.getEffectiveLevel() <= level:
		if args:
			args2 = []
			for arg in args:
				if arg in (None, ''):
					args2.append(arg)
				else:
					# ABSOLUTE FILTH IN THE FACE
					if isinstance(arg, dict) and 'conditions' in arg:
						arg = deepcopy(arg)
						_basjeHack(arg)
					arg_str = unicode(arg)
					arg_str = arg_str.replace("{'conditions': {'conditions': [{'operator': 'all', 'conditions':", '..cond: ')
					arg_str = arg_str.replace("{'conditions': {'conditions': [{'conditions': ", '..cond: ')
					arg_str = arg_str.replace("'operator': ", 'op:').replace("'conditions':", 'cond:')
					arg_str = arg_str.replace(', ', ',')
					if len(arg_str)>150:
						arg_str = arg_str[:130] + '...'
					args2.append(arg_str.replace(', ', ',')[:60])
			if '%' in message:
				message = message.replace('%s', '{}').format(*args2)
			else:
				message = message.format(*args)
		logger._log(level, message, None)

def setLevel(level):
	import qshot
	qshot.RAISE_HELL('QSHOT_LOGGER.setLevel')
	QSHOT_LOGGER.setLevel(level)

def addSocketHandler(logger=None, format_template=_FORMATTING_TEMPLATE):
	"""
	Attach a socket handler to a logger, allowing log messages to be sent
	to a socket server at 'localhost' on port 9020. If the logger already has
	a socket handler, no changes are made.
	"""
	logger = logger or QSHOT_LOGGER
	if getattr(logger, '_socketHandler', False):
		return
	handler = logging.handlers.SocketHandler('localhost', 9020)
	formatter = logging.Formatter(format_template)
	handler.setFormatter(formatter or formatter)

	logger.addHandler(handler)
	logger._socketHandler = True

def addStdoutHandler(logger=None, format_template=_FORMATTING_TEMPLATE):
	"""
	Adds a logging handler that directs log messages to the standard
	output (usually the console). It takes a logger (either a string name or
	an actual logger object) and an optional format template. If a logger of
	given name already has a stdout handler, the function does nothing.
	"""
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
                   format_template=_FORMATTING_TEMPLATE,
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
	# FIXME: Hardly used at all and several similar functions al over the place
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
			logfunc('{}() took {:.2f} seconds'.format(func.__name__, tm))

			return result
		return wrapper
	return decorator

# -----------------------------------------------------------------------------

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
	Qshot loggers, and additional loggers listed in _EXTRA_LOGGERS. Also activates
	log broadcasting.
	"""
	# Main class is inside this function, so that loggers don't import Qt
	from functools import partial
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

		def showWindow(self):
			try:
				self.parent().app.execute_command(c.CMD_SHOW_LOGWINDOW)
			except:
				from qshot.lib.qdebug import widgets
				widgets.show_logwindow(addSocketHandler=True, setLevel=DEBUG)

		def populate(self):
			self.clear()
			qshotLogger = getLogger('qshot')
			qth.makeAction(self, 'Show LogWindow', self.showWindow)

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
			allLevels = sorted(
				[(k, v) for k, v in list(_levelNames.items()) if isinstance(k, int)]
			)[1:]

			loggers = ['', 'qshot'] + ['qshot.'+x for x in _EXTRA_LOGGERS]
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
			if logname=='qshot.qgrid':
				getLogger('qshot.gui.pages.entity_grid.PageGrid').level = level

			# Should maybe support restoring levels from QSettings. Deal with later
			##from qshot.qt import QtGui, QtCore, Qt
			##settings = QtCore.QSettings('qlog', 'logLevels')
			##settings[logname] = level

		def setLogLevelAll(self, level):
			loggers = ['', 'qshot'] + ['qshot.'+x for x in _EXTRA_LOGGERS]
			for logname in loggers:
				LOG.info('setLogLevelAll %s=%s' % (logname, level))
				getLogger(logname).setLevel(level)

	return LogLevelMenu(parent)
"""
_loggy = getLogger('qshot.loggers', level=NAG)

_loggy.critical('loggg: Something really bad happened')
time.sleep(0.1)
_loggy.error('loggg: Shit got sick')
time.sleep(0.1)
_loggy.warn('loggg: Look behind you!')
time.sleep(0.1)
_loggy.notice('loggg: Note this notice')
time.sleep(0.1)
_loggy.info('loggg: Here\'s some info for ya')
time.sleep(0.1)
_loggy.debug('loggg: Debug my ass')
time.sleep(0.1)
_loggy.nag('loggg: Naggy nanny')
time.sleep(0.1)
_loggy.nag('loggg: Naggety nag nag nag')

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


	_logger0 = getLogger('_logger0')
	_logger0.setLevel(NAG)

	_logger1 = getLogger('_logger1')
	_logger1.setLevel(WARN)

	addSocketHandler(_logger0)
	addSocketHandler(_logger1)

	# Add StdOut handler
	addStdoutHandler(_logger0, ('%(name)s - %(lineno)s : '
	                                       '%(funcName)s - %(message)s (%(levelname)s) -  %(pathname)s'))
	addStdoutHandler(_logger1, ('%(name)s - %(lineno)s : '
	                                       '%(funcName)s - %(message)s (%(levelname)s) -  %(pathname)s'))
	_logger0.nag2(  '_logger0 nag2')
	_logger1.nag2(  '_logger1 nag2')
	_logger0.nag(   '_logger0 nag')
	_logger1.nag(   '_logger1 nag')
	_logger0.debug( '_logger0 debug')
	_logger1.debug( '_logger1 debug')
	_logger0.info(  '_logger0 info')
	_logger1.info(  '_logger1 info')
	_logger0.notice('_logger0 notice')
	_logger1.notice('_logger1 notice')
	_logger0.warn( '_logger0 warn')
	_logger1.warn( '_logger1 warn')
	_logger0.critical( '_logger0 critical')
	_logger1.critical( '_logger1 critical')

"""