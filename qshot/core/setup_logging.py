"""
A comprehensive logging setup for Python, with functionalities for
creating and configuring various log handlers, such as file handlers,
socket handlers, and standard output handlers, along with utilities for
setting up the logging environment and formatting.

### Main functions:
* `setup_logging`:
    Configures the logging environment, including log level, broadcasting log messages,
	and redirecting print statements to a logger.

* `setup_logging_output`:
    Write log satements to file on disk.

### Helper functions:

* `add_file_handler`:
   Adds a file handler to the specified logger, for writing logs to a file on disk.

* `add_socket_handler`:
  Attaches a socket handler to a logger, for sending log messages to a socket server at
  'localhost' on port 9020.

* `add_stdout_handler`:
  Adds a logging handler that directs log messages to the standard output (console).

* `set_formatting`:
    Sets the formatting for log messages directed to the standard output using the
	provided format template.

* `_environment_info`:
  Generates and returns a string with environment information such as host name,
  user name, start time, Python version, and system path.
"""

import os, sys
import logging, logging.handlers
from qshot import loggers
from qshot.loggers import QSHOT_LOGGER

LOGFILE_FORMATTING = '%(levelname)8s %(asctime)s - "%(funcName)35s" %(message)-120s - %(name)-45s - %(pathname)s:%(lineno)s'
STDOUT_FORMATTING = LOGFILE_FORMATTING #'%(funcName)35s %(message)-120s - %(name)-45s - %(pathname)s:%(lineno)s'

def add_file_handler(
    logger=None, logfile='', format_template=LOGFILE_FORMATTING, error_handling='warn'
    ):
	"""Adds a file handler to the specified logger, for writing logs to a file on disk."""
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
	to a socket server at 'localhost' on port 9020.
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
	an actual logger object) and an optional format template.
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

	if logwindow:
		# Hard coded hack - deal with this later
		pyw = 'C:\qvisten_pipeline\qshot\packages\logview\__main__.pyw'
		if os.name=="nt" and os.path.exists(pyw):
			os.startfile(pyw)

def setup_logging_output(
	    name = '',
	    echo = True,
	    log_format_template = '',
	    logfile = '',
        env = None, # type: dict | None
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
	if echo:
		print('Writing logs to %s' % logfile)
		print('-'*100)

	if not env:
		env = _environment_info()

	logdir = os.path.dirname(logfile)
	if not os.path.exists(logdir):
		os.makedirs(logdir)

	with open(logfile, 'w') as f:
		try:
			f.write(env + '\n\n' + ('-' * 100) + '\n\n')
		except UnicodeEncodeError:
			f.write('FUCK PYTHON 2') # The usual problems
			
	add_file_handler(
		logfile = logfile,
		format_template = log_format_template or LOGFILE_FORMATTING
	)

def _environment_info(sys_path=True, minimal=False):
	import datetime as dt
	import socket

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
