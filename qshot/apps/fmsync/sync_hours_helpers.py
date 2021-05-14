from qshot import loggers

_LOG = loggers.getLogger('qshot.sync_hours')
_LOG.setLevel(loggers.NAG)
loggers.addSocketHandler()
loggers.addStdoutHandler(_LOG, '%(levelname)5s %(lineno)3s: %(message)s  #  %(funcName)s - ')

LOGLEVEL = loggers.NAG

def _log1(msg):
	if LOGLEVEL <= loggers.INFO:
		_LOG._log(loggers.INFO, msg, None)
def _log2(msg):
	if LOGLEVEL <= loggers.DEBUG:
		_LOG._log(loggers.DEBUG, '    '+msg, None)
def _log3(msg):
	if LOGLEVEL <= loggers.NAG:
		_LOG._log(loggers.NAG, '        '+msg, None)
def _log_error(msg):
	if LOGLEVEL <= loggers.ERROR:
		_LOG._log(loggers.ERROR, 'ERROR: '+msg, None)
def _log_warn(msg):
	if LOGLEVEL <= loggers.ERROR:
		_LOG._log(loggers.ERROR, 'WARN: '+msg, None)
