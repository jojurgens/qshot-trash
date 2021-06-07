from __future__ import print_function, absolute_import, unicode_literals
from qshot import loggers

_LOG = loggers.getLogger('qshot.sync_hours')
_LOG.setLevel(loggers.NAG)

LOGLEVEL = loggers.NAG

def _log1(msg):
	if LOGLEVEL <= loggers.INFO:
		try:
			print(msg)
		except:
			print('unicode error')
		_LOG._log(loggers.INFO, msg, None)

def _log2(msg):
	if LOGLEVEL <= loggers.DEBUG:
		try:
			print(msg)
		except:
			print('unicode error')
		_LOG._log(loggers.DEBUG, '    '+msg, None)

def _log3(msg):
	if LOGLEVEL <= loggers.NAG:
		try:
			print(msg)
		except:
			print('unicode error')
		_LOG._log(loggers.NAG, '        '+msg, None)

def _log_error(msg):
	if LOGLEVEL <= loggers.ERROR:
		try:
			print(u'ERROR: '+msg)
		except:
			print('unicode error')
		_LOG._log(loggers.ERROR, 'ERROR: '+msg, None)

def _log_warn(msg):
	if LOGLEVEL <= loggers.ERROR:
		try:
			print(u'WARN: '+msg)
		except:
			print('unicode error')
		_LOG._log(loggers.ERROR, 'WARN: '+msg, None)
