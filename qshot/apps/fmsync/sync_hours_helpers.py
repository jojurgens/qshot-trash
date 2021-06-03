from qshot import loggers

_LOG = loggers.getLogger('qshot.sync_hours')
_LOG.setLevel(loggers.NAG)

LOGLEVEL = loggers.NAG

def _log1(msg):
	if LOGLEVEL <= loggers.INFO:
		print(msg)
		_LOG._log(loggers.INFO, msg, None)

def _log2(msg):
	if LOGLEVEL <= loggers.DEBUG:
		print(msg)
		_LOG._log(loggers.DEBUG, '    '+msg, None)

def _log3(msg):
	if LOGLEVEL <= loggers.NAG:
		print(msg)
		_LOG._log(loggers.NAG, '        '+msg, None)

def _log_error(msg):
	if LOGLEVEL <= loggers.ERROR:
		print('ERROR: '+msg)
		_LOG._log(loggers.ERROR, 'ERROR: '+msg, None)

def _log_warn(msg):
	if LOGLEVEL <= loggers.ERROR:
		print('WARN: '+msg)
		_LOG._log(loggers.ERROR, 'WARN: '+msg, None)
