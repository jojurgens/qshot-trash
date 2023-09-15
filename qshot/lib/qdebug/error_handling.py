from __future__ import print_function, absolute_import
import six

__all__ = ['catch_errors', 'RAISE_HELL', 'raise_exception', 'print_error', 'DebugError', 'HandledError']

import sys
import traceback
import logging
import six
from . import config
from . import helpers
from . import reporter
_log = logging.getLogger('qdebug')

if 'qshot' in __file__:
	# Vendorized QDebug version used by QShot
	from qshot.core.exceptions import HandledError, DebugError
else:
	# Standalone QDebug version
	class DebugError(Exception):
		pass
	class HandledError(Exception):
		pass

_REPORTED_MESSAGES = {}
def catch_errors(func):
	"""Decorator. Print and report an error, then keep on truckin' without raising the error.

    By default, when exceptions occur in decorated functions,
    the traceback is printed and the error is passed to ErrorLogger.report_exception().

    if `config.RAISE_CAUGHT_EXCEPTIONS` is True, the
    exception will be raised. This is recommended for dev environments.
    """
	# Note that tracebacks aren't really working here - it swallows what
	# happens before this decorator is called

	# ToDo:
	def catch_errors_wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as e:
			if config.REPORT_CAUGHT_EXCEPTIONS:
				# Track reported exceptions, to avoid hammering RollBar with thousands of messages
				rpr = repr(e)
				_REPORTED_MESSAGES.setdefault(rpr, 0)
				_REPORTED_MESSAGES[rpr] += 1
				if _REPORTED_MESSAGES[rpr] > 1000:
					print('%i occurences of error %s' % rpr)
				else:
					# send report to RollBar
					reporter.report_exception(print_=False)

			if config.RAISE_CAUGHT_EXCEPTIONS:
				six.reraise(*sys.exc_info())

			if config.PRINT_CAUGHT_EXCEPTIONS:
				print_error('qdebug.catch_errors',
							function_with_wrongness=func)
			return
		return res
	return catch_errors_wrapper

if config.REPORT_RAISED_HELL:
	_raise_hell_reporter = None

def RAISE_HELL(message, force=False, exception_class=None, echo=True):
	"""
	Raise an exception when running in dev mode. Otherwise, just keep on
	truckin'. This is mainly to catch none-critical errors, for example refactor
	leftovers that should be be removed.

	To make errors raise an eception, set ``qdebug.config.DIE_ON_RAISE_HELL=True``
	or call with ``force=True``.
	"""
	if config.DIE_ON_RAISE_HELL or force: #  config.REPORT_RAISED_HELL?
		if exception_class is None:
			exception_class = HandledError
		raise exception_class(message)
	else:
		if config.REPORT_RAISED_HELL:
			global _raise_hell_logger, _raise_hell_reporter
			if _raise_hell_reporter is None:
				_raise_hell_reporter = reporter.Reporter()
			_raise_hell_reporter.report_message('raised hell: %s' % message, level='warning')
		# FixMe: RollBar reporting - use _REPORTED_MESSAGES
		# Careful - we may get thousands of errors here - deal with this later

		if echo:
			_log.warn('Debug error: '+message)
			print('Debug warning: '+message)

def raise_exception(err):
	"""
    Re-raise an exception with the original message and traceback.

    This is equivalent to ``raise type(err), err, sys.exc_info()[2]``in Python 2.7: ::

        try:
            # Do something that creates an exception
            str('There is' + 1 + 'mistake here')
        except Exception ass err:
            # First handle the error
            my_error_handler(err)
            # Then re-raise the original exception
            raise_exception(err)
	"""
	six.reraise(*sys.exc_info())

def print_error(prefix, exc_info=None, function_with_wrongness=None):
	if exc_info is None:
		exc_info = sys.exc_info()

	# FixMe: filter out "qdebug/error_handling", qdebug/reporter.py from simple_traceback
	trace_text = helpers.simple_traceback()
	sep = ('# ' + '-'*100)
	text = [u'{sep}\nError caught by `{prefix}`:'.format(**locals()),
			('  %s' % '\n  '.join(trace_text))]
	if function_with_wrongness:
		text.append(u'Exception raised by `%s`:'
					% repr(function_with_wrongness).split(' at ')[0]+'>')
	text.append(repr(exc_info[1]))
	text.append(sep)
	try:
		print((u'\n'.join(text)))
	except:
		from .helpers import stupid_unicode_printer
		stupid_unicode_printer('\n'.join(text))