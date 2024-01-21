import os, sys
import logging, logging.handlers
import datetime

global _LOGFILE

##import _qshot_bootstrap
##from qshot.qsix import basestring
from qshot import loggers
from qshot.loggers import QSHOT_LOGGER

LOGFILE_FORMATTING = '%(levelname)8s %(asctime)s - "%(funcName)35s" %(message)-120s - %(name)-45s - %(pathname)s:%(lineno)s'
STDOUT_FORMATTING = '%(funcName)35s %(message)-120s - %(name)-45s - %(pathname)s:%(lineno)s'

now = datetime.datetime.now()

if __name__=='__main__':
##	QSHOT_LOGGER = logging.getLogger('qshot')
	GET_QSHOT_ENVIRONMENT = False
else:
##	from qshot.loggers import QSHOT_LOGGER
	GET_QSHOT_ENVIRONMENT = True


def add_file_handler(
    logger=None, logfile='', format_template=LOGFILE_FORMATTING, error_handling='warn'
    ):
	logger = logger or logging.getLogger('qshot')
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

def add_socket_handler(logger=None, format_template=LOGFILE_FORMATTING):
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
	logger._socketHandler = True # type: ignore # Prevent duplicate handlers

def add_stdout_handler(logger=None, format_template=LOGFILE_FORMATTING):
	"""
	Adds a logging handler that directs log messages to the standard
	output (usually the console). It takes a logger (either a string name or
	an actual logger object) and an optional format template. If a logger of
	given name already has a stdout handler, the function does nothing.
	"""
	if isinstance(logger, str):
		logger = logging.getLogger(logger)
	else:
		logger = logger or QSHOT_LOGGER
	if getattr(logger, '_stdoutHandler', False):
		return
	logger._stdoutHandler = True # type: ignore # Prevent duplicate handlers
	set_formatting(logger, format_template)

def set_formatting(logger, format_template):
	handler = logging.StreamHandler(sys.stdout)
	formatter = logging.Formatter(format_template)
	handler.setFormatter(formatter or formatter)
	logger.addHandler(handler)

FORCE = True
def setup_logging(
	    loglevel = 0,
	    log_broadcast = False,
	    log_prints = False,
	    logwindow = False,
	    log_to_stdout = False,
	    format_template = '',
	    **swallow
	):
	if loglevel:
		if isinstance(loglevel, str):
			loglevel = loglevel.upper()
		logging.getLogger('qshot').setLevel(loglevel)

	if log_broadcast:
		# Attach a socket handler, allowing log messages to be sent to
		# a socket server at 'localhost' on port 9020.
		add_socket_handler()

	if log_to_stdout:
		# Add a logging handler that directs log messages to the standard output
		# (usually the console).
		add_stdout_handler(
			logger = 'qshot',
			format_template = format_template or STDOUT_FORMATTING,
		)

	if log_prints:# and not log_to_stdout:
		# Redirect printing to logger - this is mainly to help us locate
		# annoying print statements that we can't find the source of
		if hasattr(sys, '_original_sys_stdout'):
			raise RuntimeError('sys.sytdout has already been replaced with STDOUT_LOGGER')
		sys._original_sys_stdout = sys.stdout
		sys.stdout = loggers.STDOUT_LOGGER
		#handler = logging.StreamHandler(sys.stdout)
		#formatter = logging.Formatter('NBASJEPRINT %(message)s')
		#handler.setFormatter(formatter or formatter)
		#loggers.STDOUT_LOGGER.addHandler(handler)

##	if  log_prints:
##		# Redirect printing to log
##		if not hasattr(sys, '_original_sys_stdout'):
##			logging.addLevelName(1, "PRINT")
##
##			sys._original_sys_stdout = sys.stdout
##			stdout_logger = logging.getLogger('PRINT')#, logging.INFO)
##
##			handler = logging.StreamHandler(sys.stdout)
##			formatter = logging.Formatter('NBASJEPRINT %(message)')
##			handler.setFormatter(formatter or formatter)
##
##			#stdout_logger = loggers.STDOUT_LOGGER # StdoutLogger('qshot.stdout', 'INFO')
##			sys.stdout = LoggerWriter(stdout_logger)
##			stdout_logger.setLevel(100)


def setup_logging_output(
	    name = '',
	    echo = True,
	    log_format_template = '',
		#logdir = '',
	    logfile = '',
		error_handling = 'warn',
		**swallow
	):
	"""
    Configure log output for a script or app - usually Qshot or QClock.

    This sets up output of stdout and Python logging. The logging directory and
    filename is dynamically determined based on the current date and qshot session name
	- unless `logdir` or logfile` is specified.

    If `broadcast` is True (default is False), log statements are broadcast
    on the network, usually for display in the Qt LogView gui.
    """
	#if not logfile:
	#	if not logdir:
	#		if _qshot_bootstrap.MAC:
	#			logdir = os.path.join(
	#				os.getenv("HOME"), 'logs', name,
	#				now.strftime('%Y-%m-%d'), now.strftime('%H-%M-%S'),
	#			)
	#		else:
	#			logdir = os.path.join(
	#				_qshot_bootstrap.PACKAGE_ROOT,
	#				'logs', name, now.strftime('%Y-%m-%d')#_%H.%M.%S')
	#			)
	#	if not os.path.exists(logdir):
	#		os.makedirs(logdir)
    #
	#	# Log filenames are made up of date and Qshot session name - which
	#	# contains hostname, start time and qshot version. The session names are
	#	# added to EventLog records and RollBar reports, to make it easier to
	#	# locate the corresponding log file
	#	logname = '{session}_%s.%s'.format(
	#		session = _qshot_bootstrap.SESSION_NAME
	#	)
	#	logfile = os.path.join(logdir, logname % ('log', 'log'))
	if echo:
		print('Writing logs to %s' % logfile)
		print('-'*100)

	if GET_QSHOT_ENVIRONMENT:
		from qshot.startup import get_environment
		info = get_environment()['text']
	else:
		info = get_basic_environment()

	with open(logfile, 'w') as f:
		f.write(info + '\n\n' + ('-' * 100) + '\n\n')

##	set_formatting(QSHOT_LOGGER)
	add_file_handler(
		logfile = logfile,
		format_template = log_format_template or LOGFILE_FORMATTING
	)



def get_basic_environment(sys_path=True, minimal=False):
	import socket
	import datetime as dt
	syspath = sorted([
	    p for p in sys.path
	    if 'python2' not in p.lower()
		and 'python3' not in p.lower()
		and p.lower() not in ('c:/', 'c:\\')
	])
	syspath = '\n'.join(syspath)

	data = dict(
	    qshot_deploy          = 'N/A',
	    started               = str(dt.datetime.now()),
	    python_version        = sys.version,
	    syspath               = '    ' + '\n    '.join(sys.path),
	    hostname              = socket.gethostname(), #.HOSTNAME,
	    username              = os.getenv('USER', os.getenv('USERNAME'))
	)

	text = u'\n'.join((
	    u'Host Name: {hostname}',
	    u'User Name: {username}',
	    u'Started: {started}',
	    u'Python {python_version}',
	    u'\nSYS.PATH:\n{syspath}'
	    )).format(**data)
	return text


class LoggerWriter:
	def __init__(self, logger):
		self.logger = logger

	def write(self, message):
		if message != '\n':
			self.logger._log(loggers.PRINT, message, None, None)

	def flush(self):
		self  # This might be relevant depending on how you handle buffering


"""
import traceback
class StdoutLogger(logging.getLoggerClass()):
	def __init__(self, *args, **kwargs):
		super(StdoutLogger, self).__init__(*args, **kwargs)

	def _log(self, level, msg, args, exc_info=None, extra=None, frame=None, **kwargs):
		msg = '# ' + '\n# %s'.join(msg.split('\n')) # + '^\n@'
		# Todo: Replace the call to self.handle(), self.filter() and self.callHandlers()
		# with the code from the original method, to save ourself an expensive method call.
		# FixMe: Replace filter as well
		if frame is not None:
			tb = traceback.extract_stack()
			fn, lno, func, x = tb[frame]
		else:
			if sys.version_info.major==3:
				fn, lno, func, sinfo = self.findCaller() # type: ignore
			else:
				fn, lno, func = self.findCaller() # type: ignore

		if fn.endswith('pprint.py'):
			return

		record = self.makeRecord(self.name, level, fn, lno, msg, args, exc_info, func, extra)
		self.handle(record)
"""

if __name__=='__main__':
	setup_logging(
		loglevel=logging.DEBUG,
		log_broadcast=False,
		log_prints=True,
		log_to_stdout=True,
		logwindow=False,
		format_template=LOGFILE_FORMATTING,
	)
	setup_logging_output(
		logfile = r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\logs\qclock-LOG.log',
		log_format_template = LOGFILE_FORMATTING,
	)
	print("""setup_logging(
		loglevel=logging.DEBUG,
		log_broadcast=False,
		log_prints=True,
		log_to_stdout=True,
		logwindow=False,
		format_template=LOGFILE_FORMATTING,
	)
	setup_logging_output(
		logfile = r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\logs\qclock-LOG.log',
		log_format_template = LOGFILE_FORMATTING,
	)""")
	print('A foo')
	print('A ding\ndang\ndong')
	print('A bar')
	print('A a\nb\nc')

	logger = logging.getLogger('qshot')
	logger.info('info')
	logger.debug('debug')
	logger.warning('warning')
	logger.error('error')
	logger.critical('critical')
##	logger.exception('exception')
	print('foo')
	print('bar')
	print('a\nb\nc')
	print('ding\ndang\ndong')
