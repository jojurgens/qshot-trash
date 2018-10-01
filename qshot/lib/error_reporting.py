import os, sys
import warnings
import traceback
# ophWERgaa0jbbWqt4lv83

_ROLLBAR_ACCESS_TOKEN = {
	    'qshot': 'f976dc84a1d047af9051fe37d5dbaf1f',
	    'qscripts': 'ac72ab5a436641f5bca72d850699fdfb'
	}
class ErrorLogger(object):
	"""
    Send error and debug messages to RollBar - an online error logging error
    tracking tool, that Qvisten currently has a subscription to. We can use
    this to log errors and messages from any program.

    Support for other loggers may be added in the future
	"""
	_rollbar = None
	_shared_state = {}
	_original_sys_stdout = None


	def __init__(self, environment='qshot', suppress_reinit_warning=False):
		self.__dict__ = self._shared_state
		if not self._shared_state:
			self.environment = environment
			self.rollbar = None
		if environment != self.environment and not suppress_reinit_warning:
			warnings.warn("Rollbar has already been initialized with environment '%s'" % self.environment)

	def _connect(self):
		if self.rollbar:
			return
		if any([self.environment.startswith(x) for x in ('maya','nuke','qscripts')]):
			token = _ROLLBAR_ACCESS_TOKEN['qscripts']
		else:
			token = _ROLLBAR_ACCESS_TOKEN['qshot']

		import rollbar
		rollbar.init(token, self.environment)
		self.rollbar = rollbar

	def attach_rollbar(self, swallow_stdout=False):
		"""
        Attach to `sys.excepthook`, so that every exception is logged. Not
        reccomended in Maya, since there may be thousands of error mesages per
        session.
		"""
		if self._rollbar is False:
			raise RuntimeError("Rollbar wasn't inited correctly")
		if self.__class__._original_sys_stdout:
			warnings.warn('Rollbar already attached')
			return

		if swallow_stdout:
			# FIXME: No point to this happening here, should probably remove
			import qshot.lib.debug as debug
			debug.swallow_stdout()

		sys.excepthook = lambda *x: self.report_rollbar_exception(x, print_=True)


	def report_exception(self, exc_info=None, extra_data=None, request=None,
                         payload_data=None, level=None, print_=False):
		"""
        Reports an exception to Rollbar, using `exc_info` (from calling ``sys.exc_info()``)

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
		"""
		if not self.rollbar:
			self._connect()
		if print_:
			print('{0}\nROLLBAR EXCEPTION\n{1}\n{0}'.format('-'*100, exc_info))
		payload_data = payload_data or get_payload_data()
		result = self.rollbar.report_exc_info(exc_info, request, extra_data,
		                                      payload_data, level)
		return result


	def report_message(self, message, level='info', extra_data=None,
                       request=None, payload_data=None, return_all_data=False):
		"""
        Reports an arbitrary string message to Rollbar.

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
		payload_data = payload_data or get_payload_data()
		if not self.rollbar:
			self._connect()
		result = self.rollbar.report_message(message, level, request, extra_data, payload_data)
		return result
	send_message = report_message

##_ERRORLOGGER = None
##def ERRORLOGGER():
##	global _ERRORLOGGER
##	if _ERRORLOGGER is None:
##		_ERRORLOGGER = ErrorLogger()
##	return _ERRORLOGGER

def get_payload_data():
	if 'maya' in sys.executable.lower():
		return get_maya_info()
	return {}

def get_maya_info():
	import pymel.all as p
	import qscripts
	data = {'maya_scene': p.sceneName(),
	        'qscripts_version': qscripts.__version__}
	return data

def simple_traceback(): # also in lib.debug - probably belongs here
	"""Produce a traceback where each frame in the stack is represented by just one line of text"""
	import traceback
	etype, value, tb = sys.exc_info()
	tbstack = traceback.extract_tb(tb)
	##traceback.format_list( tbstack[1:] ) + traceback.format_exception_only(etype, value)
	##traceback.print_tb(tb)

	simpletrace = []
	for x in tbstack: # x = tb[0]
		if not any([txt in x[0] for txt in('Wing IDE', 'wingide',
		                                   'error_reporting.py')]):
			filename = os.path.split(x[0])[-1].replace('.py','')
			simpletrace.append('{filename} line {line}: {func} - `{text}`'
				               .format(filename=x[0], line=x[1], func=x[2], text=x[3]))
	return simpletrace

def catch_errors(func):
	"""Decorator. Print and report an error, then keep on truckin' without raising the error.

    By default, when exceptions occur in decorated functions,
    the traceback is printed and the error is passed to ErrorLogger.report_exception().

    if `qshot.config.DEBUG_SETTINGS['raise_caught_exceptions']` is True, the
    exception will be raised. This is recommended for dev environments.
    """
	def catch_errors_wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as e:
			from qshot.config import DEBUG_SETTINGS
			if DEBUG_SETTINGS['rollbar'] or DEBUG_SETTINGS['sentry']:
				logger = ErrorLogger('qscripts', suppress_reinit_warning=True)
				logger.report_exception()

			if DEBUG_SETTINGS['raise_caught_exceptions']:
				raise type(e), e, sys.exc_info()[2]
			elif DEBUG_SETTINGS['print_caught_exceptions']:
				print '-' * 100
				print '# **Caught error:**\n #',
				trace = simple_traceback()
				if trace:
					print '\n# '.join(trace)

				etype, value, tb = sys.exc_info()
				print '# %s' + traceback.format_exception_only(etype, value)[-1].strip()
				print '-' * 100
			return
		return res
	return catch_errors_wrapper


class CatchErrorContext():
	"""Context manager that reports any errors that are raised inside the context to Rollbar.::

       with CatchErrorContext(message = 'oh darn'):
	      result = foobar()

    Args:
       message (str): A message that will be printed if an eception is failed.
          When not passed (default), the eception message will be printed instead.
       dialog (bool): Display the error message in a Qt dialog. Only implemented in Maya for now.


    """
	def __init__(self, message='', dialog=False):
		self.message = message
		self.dialog = dialog

	def __enter__(self):
		pass

	def __exit__(self, exc_type, exc_val, traceback):
		if exc_type is not None:
			from qshot.config import DEBUG_SETTINGS
			logger = ErrorLogger('qscripts', suppress_reinit_warning=True)
			try:
				x = logger.report_exception()
			except Exception as err:
				print('Reporting error to RollBar failed')
				print(repr(err))

			if self.message:
				print(self.message)

			if self.dialog:
				import pymel.all as p
				if self.message:
					p.confirmDialog(t='Error', m=self.message)
				else:
					import traceback
					etype, value, tb = sys.exc_info()
					message = traceback.format_exception_only(etype, value)[-1].strip()
					p.confirmDialog(t='Error', m=message)

			if DEBUG_SETTINGS['raise_caught_exceptions']:
				raise exc_type, exc_val, traceback
			return True # Exception will be swallowed - see PEP-0343

# ------------------------------------------------------------------------------

# Stupid shit functions that just repeat existing functionality
# These report to the Qshot project, though - not Qscripts. Gotta fix support for both

##def _get_rollbar():
##	global ROLLBAR
##	if ROLLBAR:
##		import rollbar
##		return rollbar
##	else:
##		environment = get_environment()
##		version = __detailed_version__
##
##		if ROOT_EXTERNAL not in _sys.path:
##			_sys.path.append(ROOT_EXTERNAL)
##		import rollbar
##		rollbar.init('f976dc84a1d047af9051fe37d5dbaf1f', version)
##		ROLLBAR = True
##	return rollbar


def _get_error_reporter(): # closure
	import qshot
	ROLLBAR = {'inited': False,
	           'module': None}
	def _get_rollbar():
		if ROLLBAR['inited']:
			import rollbar
			return rollbar
		else:
			if qshot.ROOT_EXTERNAL not in sys.path:
				sys.path.append(qshot.ROOT_EXTERNAL)
			import rollbar
			rollbar.init('f976dc84a1d047af9051fe37d5dbaf1f', qshot.__version__)
			ROLLBAR['inited'] = True
			ROLLBAR['module'] = rollbar
		return rollbar
	return _get_rollbar
get_error_reporter = _get_error_reporter() # closure



##_BOOGER = {'inited': {'qshot': False, 'qscripts': False},
##            'module': None}
##def fuckdiddle(project='qshot', environment=''):
##	import qshot
##	#def _get_rollbar():
##	#if ROLLBAR['inited']:
##	#	import rollbar
##	#	return rollbar
##	#else:
##	if qshot.ROOT_EXTERNAL not in sys.path:
##		sys.path.append(qshot.ROOT_EXTERNAL)
##	import rollbar
##	if project=='qshot':
##		environment = environment or qshot.__version__
##	else:
##		environment = environment or 'qscripts'
##	basj = rollbar.init(_ROLLBAR_ACCESS_TOKEN[project], environment)
##
##	_BOOGER['inited'][environment] = True
##	_BOOGER['module'] = rollbar
##	return rollbar



def report_exception(exc_info=None, extra_data=None, request=None,
                     payload_data=None, level=None, print_=False,
                     return_all_data=False, use_qshot_errorlogger=True):
	if use_qshot_errorlogger:
		rollbar = ErrorLogger(environment='qshot', suppress_reinit_warning=True)
		return rollbar.report_exception(exc_info, extra_data, request,
		                                payload_data, level, print_)
	else:
		rollbar = get_error_reporter()
		return rollbar.report_exc_info(exc_info, extra_data, request,
		                                payload_data, level)


def report_message(message, level='info', extra_data=None, request=None,
                   payload_data=None, return_all_data=False, use_qshot_errorlogger=True):
	"""
	Send a message to RollBar - optionally using original ``rollbar`` module
	instead of ``ErrorLogger`` if ``use_qshot_errorlogger`` is False"""
	if use_qshot_errorlogger:
		rollbar = ErrorLogger(environment='qshot', suppress_reinit_warning=True)
		return rollbar.report_message(message, level, extra_data, request,
		                              payload_data, return_all_data)
	else:
		# FixMe - Does it make any sense to not use the ErrorLogger class for all this?
		rollbar = get_error_reporter()
		return rollbar.report_message(message, level, extra_data, request, payload_data)


def report_errors(func):
	"""Decorator. Report the error, then raise the exception."""
	# FixMe: Not sure what to call this - or whether it should just be merged with the catch_errors decorator.
	# Maya still needs it, so will have to fix qscripts statup first
	def catch_errors_wrapper(*args, **kw):
		try:
			res = func(*args, **kw)
		except Exception as e:
			from qshot.config import DEBUG_SETTINGS
			if DEBUG_SETTINGS['rollbar'] or DEBUG_SETTINGS['sentry']:
				logger = ErrorLogger('qscripts', suppress_reinit_warning=True)
			logger.report_exception()
			return
		return res
	return catch_errors_wrapper

##class report_exception2():
##	_rollbar = False
##
##	def __init__(self):
##		if not self._rollbar:
##			self._connect()
##		self._rollbar.report_exc_info()
##
##	def _connect(self):
##		environment = get_environment()
##		version = __version__.split('-')[0]
##
##		if ROOT_EXTERNAL not in _sys.path:
##			_sys.path.append(ROOT_EXTERNAL)
##		import rollbar
##		self._rollbar.init('f976dc84a1d047af9051fe37d5dbaf1f', version)

##if __name__=='__main__':
##	report_message('oh noes', use_qshot_errorlogger=True)
##	report_message('oh noes 2', use_qshot_errorlogger=False)
####	qshot_logger    = fuckdiddle('qshot')
####	qscripts_logger = fuckdiddle('qscripts')
####	qshot_logger.report_message('qshot fuckdiddle', 'info')
####	qscripts_logger.report_message('qscripts fuckdiddle', 'info')

# no workie
##	qshot_logger = ErrorLogger(environment='qshot',
##	                           suppress_reinit_warning=False)
##	qshot_logger2 = ErrorLogger(environment='qshot',
##	                            suppress_reinit_warning=False)
##	qscripts_logger = ErrorLogger(environment='qscripts',
##	                              suppress_reinit_warning=False)
##	qshot_logger.report_message('Qshot message')
##	qscripts_logger.report_message('Qscripts message')

if __name__=='__main__':
##	report_message('fun with bananas', use_qshot_errorlogger=True)
##	report_message('more fun with bananas', use_qshot_errorlogger=False)
	@catch_errors
	def _make_mistake():
		decorator_fail()

	def _do_nice_thing():
		return 123

	def _context_fail1():
		_context_fail2()

	def _context_fail2():
		this_will_fail()

	_make_mistake()

	with CatchErrorContext(message='oh darn'): # won't swallow anything
		result = _do_nice_thing()
		assert result==123

	with CatchErrorContext(message='oh darn'): # will swallow
		result2 = _context_fail1()

##	logger = ErrorLogger('Test')
##	logger = ErrorLogger('Pung')
##	try:
##		FUNKY_BANANA()
##	except:
##		report_exception()
##
##	try:
##		UGLY_WATER()
##	except:
##		logger.report_exception()