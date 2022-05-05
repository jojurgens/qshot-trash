from __future__ import print_function, absolute_import, unicode_literals
from qshot import loggers

_LOG = loggers.getLogger('qshot.qclock.sync_hours')
_LOG.setLevel(loggers.NAG)

LOGLEVEL = loggers.DEBUG
PRINT_LOGMESSAGES = False
PRINT_SQL_MESSAGES = False

def _log1(msg, logger=_LOG):
	if LOGLEVEL <= loggers.INFO:
		_print(msg)
		logger._log(loggers.INFO, msg, None)

def _log2(msg, logger=_LOG):
	if LOGLEVEL <= loggers.DEBUG:
		_print(msg)
		logger._log(loggers.DEBUG, '    '+msg, None)

def _log3(msg, logger=_LOG):
	if LOGLEVEL <= loggers.NAG:
		_print(msg)
		logger._log(loggers.NAG, '        '+msg, None)

def _log_error(msg, logger=_LOG):
	if LOGLEVEL <= loggers.ERROR:
		_print(msg)
		logger._log(loggers.ERROR, 'ERROR: '+msg, None)

def _log_warn(msg, logger=_LOG):
	if LOGLEVEL <= loggers.ERROR:
		_print(msg)
		logger._log(loggers.ERROR, 'WARN: '+msg, None)


def _print(text, force=False):
	if PRINT_LOGMESSAGES or force:
		try:
			print(msg)
		except:
			print('unicode error')

def _log_sql_message(msg, logger=_LOG):
	if PRINT_SQL_MESSAGES:
		try:
			print(msg)
		except:
			print('unicode error')
	if LOGLEVEL <= loggers.INFO:
		_print(msg)
		logger._log(loggers.INFO, msg, None)


