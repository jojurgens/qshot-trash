from __future__ import print_function, absolute_import
__all__ = ['print_errors', 'RAISE_HELL', 'reraise_exception']

import sys
import traceback
from . import config
from . import helpers


class DebugError(Exception):
	pass

def print_errors(func):
	"""
	Kind'a deprecated. Use equivalent Rollbar decorator in ``qdebug.reporter``.

	Decorator. Print and report an error, then keep on truckin' without raising the error.

	By default, when exceptions occur in decorated functions,
	the traceback is printed and the error is passed to Reporter.report_exception().

	if `qdebug.config.RAISE_CAUGHT_EXCEPTIONS` is True, the
	exception will be raised. This is recommended for dev environments.
	::

	   @print_errors
	   def miserable_failure():
	       raise ArithmeticError('oh no')
	   miserable_failure()

	"""
	def catch_errors_wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as err:
			if config.REPORT_CAUGHT_EXCEPTIONS:
				import reporter
				logger = Error2Logger('qscripts', suppress_reinit_warning=True)
				logger.report_exception()

			#if config.RAISE_CAUGHT_EXCEPTIONS:
			#	reraise_exception(err)

			if config.PRINT_CAUGHT_EXCEPTIONS:
				print('-' * 100)
				print('# **Caught error:**\n #',)
				trace = helpers.simple_traceback()
				if trace:
					print('\n# '.join(trace))

				etype, value, tb = sys.exc_info()
				print('# %s' + traceback.format_exception_only(etype, value)[-1].strip())
				print('-' * 100)
			return
		return res
	return catch_errors_wrapper

if config.REPORT_RAISED_HELL:
	_raise_hell_logger = None

def RAISE_HELL(message, force=False, exception_class=None, echo=False):
	"""
	Raise an exception when running in dev mode. Otherwise, just keep on
	truckin'. This is mainly to catch none-critical errors, for example refactor
	leftovers that should be be removed."""
	if config.DIE_ON_RAISE_HELL or force:
		if exception_class is None:
			exception_class = DebugError
		raise exception_class(message)
	else:
		if config.REPORT_RAISED_HELL:
			global _raise_hell_logger
			if _raise_hell_logger is None:
				_raise_hell_logger = qshot.loggers2.getLogger('qshot.RAISE_HELL')
			_raise_hell_logger._log(qshot.loggers2.error, 'Debug error: '+message, None)
			errlogger = qde()
			errlogger.report_message('Warning: '+message, level='warning')

		if echo:
			print('Debug error: '+message)

def reraise_exception(err):
	"""
	Re-raise an exception with the original message and traceback.

	This is equivalent to writing this in Python 2.7: ::

	    try:
		    # Do something that creates an exception
	        do_something_wrong()
	    except Exception ass err:
		    # First handle the error
			my_error_handling()
			# Then re-raise the original exception
	        raise type(err), err, sys.exc_info()[2]
	"""
	raise type(err), err, sys.exc_info()[2]