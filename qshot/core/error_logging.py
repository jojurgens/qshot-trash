from __future__ import print_function as _print_function

import sys
import warnings
_PRINT_ERRORS = True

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
			return

		import rollbar
		if cls.environment:
			version = cls.environment
		else:
			version = qshot.__version__
			if not version[-1].isdigit():
				version = version[:-1]
		rollbar.init('f976dc84a1d047af9051fe37d5dbaf1f', version)
		cls._rollbar = rollbar

	def attach_rollbar(self, swallow_stdout=False):
		if self._rollbar is False:
			raise RuntimeError("Rollbar wasn't inited correctly")
		if self.__class__._original_sys_stdout:
			raise RuntimeError('Rollbar already attached')

		if swallow_stdout:
			# FIXME: No point to this happening here, should probably remove
			import qshot.lib.debug as debug
			debug.swallow_stdout()

		sys.excepthook = lambda *x: self.report_exception(x, print_=True)


	def report_exception(self, exc_info=None, extra_data=None,
	                     request=None, payload_data=None, level=None,
	                     print_=_PRINT_ERRORS, ignore_if_attached=False):
		"""
		Reports an exception to Rollbar, using exc_info (from calling sys.exc_info())

		https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L392

		exc_info: optional, should be the result of calling sys.exc_info(). If omitted, sys.exc_info() will be called here.
		request: optional, a WebOb or Werkzeug-based request object.
		extra_data: optional, will be included in the 'custom' section of the payload
		payload_data: optional, dict that will override values in the final payload
					  (e.g. 'level' or 'fingerprint')
		kw: provided for legacy purposes; unused.

        Args:
            exc_info (str): Optional, should be the result of calling sys.exc_info().
        	    If omitted, sys.exc_info() will be called here.
            request (object): Optional, a WebOb or Werkzeug-based request object.
            extra_data (dict): Optional, will be included in the 'custom' section of the payload
            payload_data (dict): Optional, dict that will override values in the final payload
                (e.g. 'level' or 'fingerprint')
        ::

		    logger = ErrorLogger('Test')
		    try:
		        do_something()
		    except:
		        logger.report_exception()

		Or, using original Rollbar module: ::

		    rollbar.init(access_token='YOUR_PROJECT_ACCESS_TOKEN')
		    try:
		        do_something()
		    except:
		        rollbar.report_exc_info(sys.exc_info(), request, {'foo': 'bar'}, {'level': 'warning'})
	    """
		if ignore_if_attached and self._original_sys_stderr is not None:
			return
		if print_:
			_print_error('ErrorLogger.report_rollbar_exception', exc_info)

		extra_data = self._get_extra_data(extra_data)

		instance = self.rollbar
		result = instance.report_exc_info(exc_info, extra_data=extra_data)
		return result
	report_rollbar_exception = report_exception


	def report_message(self, message, level='info', extra_data=None,
	                   request=None, payload_data=None, add_traceback=False):
		"""
		Reports an arbitrary string message to Rollbar.

		https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L420

        Args:
           message (str): the string body of the message
           level (str): level to report at. One of: 'critical', 'error', 'warning', 'info', 'debug'
           request: Optional, the request object for the context of the message
           extra_data: Optional, dictionary of params to include with the message. 'body' is reserved.
           payload_data: Optional, param names to pass in the 'data' level of the payload; overrides defaults.
        ::

           logger = ErrorLogger('Test')
           logger.report_message('Hey there, Boogie Bear', level='info')
		"""
		extra_data = self._get_extra_data(extra_data, add_traceback)

		##from qshot.lib.debug import simple_traceback
		##extra_data['x-traceback'] = '\n'.join(simple_traceback())
        #
		#payload_data = extra_data.copy()
		#extra_data = dict(('ed:'+k,v) for k,v in extra_data.items())
		#payload_data = dict(('pl:'+k,v) for k,v in payload_data.items())

		instance = self.rollbar
		result = instance.report_message(message, level, request, extra_data, payload_data)
		return result
	report_rollbar_message = report_message

	def _get_extra_data(self, extra_data, add_traceback=False):
		extra_data = extra_data or {}

		if 'maya' in sys.executable.lower():
			import pymel.all as p
			try:
				from qscripts import __version__
			except ImportError:
				__version__ = 'NA'
			data = {'maya_scene': p.sceneName(),
					'qscripts_version': __version__}

		import qshot
		env = qshot.get_environment()
		extra_data.update(dict((k, env[k]) for k in ('qshot_version', 'username')))
		#extra_data['uptime'] = env['uptime_pretty']
		##extra_data['qshot_version'] = extra_data.pop('qshot_version')
		extra_data['started'] = env['started'].strftime('%Y-%m-%d %H.%M.%S')

		if add_traceback:
			from qshot.lib.debug import simple_traceback
			extra_data['x-traceback'] = '\n'.join(simple_traceback())

		return extra_data

def get_rollbar():
	# this uses a DIFFERENT RollBar wrapper class. How stupid
	#from support import ErrorLogger
	return ErrorLogger.rollbar

def rollbar():
	import qshot
	errlogger = ErrorLogger()
	isinstance(errlogger, qshot.core.support.ErrorLogger)
	return errlogger

def report_message(message, level='info', extra_data=None,
                   request=None, payload_data=None):
	"""
	Reports an arbitrary string message to Rollbar.

	https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L420
	"""
	return ErrorLogger().report_message(**locals())

def report_exception(exc_info=None, extra_data=None,
                     request=None, payload_data=None, level=None):
	"""
	Reports an exception to Rollbar, using exc_info (from calling sys.exc_info())

	https://github.com/rollbar/pyrollbar/blob/33ef2e723a33d09dd6302f978f4a3908be95b9d2/rollbar/__init__.py#L392
	"""
	return ErrorLogger().report_exception(**locals())

def _print_error(prefix, exc_info=None):
	if exc_info is None:
		exc_info = sys.exc_info()
	import qshot.lib.error_reporting
	trace_text = qshot.lib.error_reporting.simple_traceback(exc_info[2])
	print('{sep}\nError caught by `{prefix}`:\nTraceback: {trace}\n{err}\n{sep}'
	      .format(sep = ('# ' + '-'*100),
	              err = exc_info[1],
	              prefix = prefix,
	              trace = ('# %s' % '\n# '.join(trace_text))))
