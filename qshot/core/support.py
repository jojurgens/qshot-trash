__all__ = ['ErrorLogger', 'catch_errors', 'swallow', 'RAISE_HELL', 'get_rollbar']

import os, sys
import warnings
USERNAME = os.getenv('USER', os.getenv('USERNAME')).lower()

class ErrorLogger(object):
	"""
	**Rollbar** is an online error tracking tool that Qvisten currently has a
	subscription to. We can use this to log errors and messages from any
	program. Support for other error trackers may be added in the future.

	All errors that occur in Qshot (when not running inside Maya, Nuke or
	similar) are logged automatically. For other systems, we need to decide
	which functions to track errors on.

	"""
	# TODO: Dont use classmethods on ErrorLogger class - should always be an
	# instance so we can set environment
	_rollbar = None
	_original_sys_stdout = None
	_original_sys_stderr = None
	environment = ''
##	def __init__(self, environment=''):
##		import qshot
##		self.environment = environment or qshot.__version__

	def _get_rollbar(cls):
		if cls._rollbar is None:
			cls.init_rollbar()
		return cls._rollbar
	_get_rollbar=classmethod(_get_rollbar)

	class _ClassProperty(property):
		def __get__(self, cls, owner):
			return self.fget.__get__(None, owner)()

	rollbar = _ClassProperty(_get_rollbar, None)

	@classmethod
	def init_rollbar(cls):
		import qshot
		if cls._rollbar:
			warnings.warn('Rollbar already inited')

		#try:
		if qshot.ROOT_EXTERNAL not in sys.path:
			sys.path.append(qshot.ROOT_EXTERNAL)

		import rollbar
		# Todo: `environnment` may be a bit clunky as long as this is a classmethod
		# and the value needs to be set on the class. We *may* want to have multiple
		# Rollbars, like when running inside Maya
		rollbar.init('f976dc84a1d047af9051fe37d5dbaf1f',
	                 cls.environment or qshot.__version__)
		cls._rollbar = rollbar
		#except Exception as err:
			#print(repr(err))
			#cls._rollbar = False

	def attach_rollbar(self, swallow_stdout=False):
		if self._rollbar is False:
			raise RuntimeError("Rollbar wasn't inited correctly")
		if self.__class__._original_sys_stdout:
			raise RuntimeError('Rollbar already attached')

		if swallow_stdout:
			# FIXME: No point to this happening here, should probably remove
			import qshot.lib.debug as debug
			debug.swallow_stdout()

		sys.excepthook = lambda *x: self.report_rollbar_exception(x, print_=True)


	def report_rollbar_exception(self, exc_info=None, extra_data=None,
	                             request=None, payload_data=None, level=None,
	                             print_=False, ignore_if_attached=False):
		"""
		Reports an exception to Rollbar, using exc_info (from calling sys.exc_info())

		exc_info: optional, should be the result of calling sys.exc_info(). If omitted, sys.exc_info() will be called here.
		request: optional, a WebOb or Werkzeug-based request object.
		extra_data: optional, will be included in the 'custom' section of the payload
		payload_data: optional, dict that will override values in the final payload
					  (e.g. 'level' or 'fingerprint')
		kw: provided for legacy purposes; unused.

		rollbar.init(access_token='YOUR_PROJECT_ACCESS_TOKEN')
		try:
			do_something()
		except:
			rollbar.report_exc_info(sys.exc_info(), request, {'foo': 'bar'}, {'level': 'warning'})
	    """
		if ignore_if_attached and self._original_sys_stderr is not None:
			return
		if print_:
			print('{0}\nROLLBAR EXCEPTION\n{1}\n{0}'.format('-'*100, exc_info))

		if not extra_data:
			import qshot
			extra_data = qshot.get_environment()
			for k in ('mysqldb_path','pyqt_path','pysideqt_version', 'syspath',
			          'qshot_version_string','qt_version','uptime', 'rollbar',
			          'sqlalchemy_path', 'sqlalchemy_version'):
				extra_data.pop(k,'')
			#extra_data['qshot_version'] = extra_data.pop('qshot_version')
			extra_data['started'] = extra_data['started'].strftime('%Y-%m-%d %H.%M.%S')
			instance = self.rollbar
			result = instance.report_exc_info(exc_info, extra_data=extra_data)
		return result


	def report_rollbar_message(self, message, level='info', extra_data=None,
	                           request=None, payload_data=None):
		"""
		Reports an arbitrary string message to Rollbar.

		message: the string body of the message
		level: level to report at. One of: 'critical', 'error', 'warning', 'info', 'debug'
		request: the request object for the context of the message
		extra_data: dictionary of params to include with the message. 'body' is reserved.
		payload_data: param names to pass in the 'data' level of the payload; overrides defaults.
		"""
		instance = self.rollbar
		result = instance.report_message(message, 'error', request, extra_data, payload_data)
		return result




class Debug(object):
	def __init__(self, app):
		self.app = app # app ok

	def show_logwindow(self, *x):
		import qshot.lib.debug
		qshot.lib.debug.show_logwindow()
		#except UserWarning:

	def wing_debug(self, *x):
		import qshot.lib.debug
		qshot.lib.debug.wing()

	def reload_scripts(self, *x):
		import qshot.lib.debug
		qshot.lib.debug.reload_scripts()

	def _add_errorlogger(self, which='rollbar', attach=False,
	                     swallow_stdout=False, **kwargs):
		errorlogger = ErrorLogger(**kwargs)
		if attach:
			errorlogger.attach_rollbar(swallow_stdout=swallow_stdout)
		elif swallow_stdout:
			import qshot
			raise qshot.ArgumentError("'swallow_stdout' can't be True when 'attach' is False")
		return errorlogger

_DIE_ON_ALL  = USERNAME in ('jo','joju')
_DIE_ON_ALL2 = USERNAME in ('jo','joju')
from qshot.lib.error_reporting import report_exception, report_message

def catch_errors(func):
	def catch_errors_wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as e:
			print('CAUGHT ERROR: '+repr(e))
			if _DIE_ON_ALL:
				raise type(e), e, sys.exc_info()[2]
			return
		return res
	return catch_errors_wrapper

_DIE_ON_ALL2 = False # 'qshot-dev' in __file__
def swallow(func):
	def swallow_wrapper(*args, **kw):
		if _DIE_ON_ALL2:
			return func(*args, **kw)
		try:
			res = func(*args, **kw)
		except Exception as err:
			return
		return res
	return swallow_wrapper

def RAISE_HELL(message):
	if _DIE_ON_ALL:
		raise DebugError(message)
	else:
		import warnings
		warnings.warn(message)

def get_rollbar():
	from support import ErrorLogger
	return qshot.core.ErrorLogger.rollbar