from __future__ import print_function

import os, sys, time
import warnings
import traceback
# ophWERgaa0jbbWqt4lv83

# FIXME:
# `qshot.core.support.ErrorLogger` and
# `qshot.lib.error_reporting.ErrorLogging`
# are fairly identical. Don't think qshot.lib.error_reporting is used much, except by @catch_errors

_ROLLBAR_ACCESS_TOKEN = {
	    'qshot': 'f976dc84a1d047af9051fe37d5dbaf1f',
	    'qscripts': 'ac72ab5a436641f5bca72d850699fdfb'
	}
class ErrorLogger(object):
	"""
    Send error and debug messages to RollBar - an online error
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
			# Multiple environments not working yet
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
		try:
			import rollbar
			rollbar.init(token, self.environment)
			self.rollbar = rollbar
		except ImportError as err:
			print(repr(err))
			print('Rollbar unavailable')
			self.rollbar = False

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
		if self.rollbar is False:
			tb = simple_traceback(tb=None)
			print('Rollbar Exception:\n%s' % '\n'.join(sys.path))
			return
		if print_ or self.rollbar is False:
			print('{0}\nROLLBAR EXCEPTION\n{1}\n{0}'.format('-'*100, exc_info))
		if self.rollbar :
			payload_data = payload_data or get_payload_data()
			result = self.rollbar.report_exc_info(exc_info, request, extra_data,
												  payload_data, level)
			return result


	def report_message(self, message, level='info', extra_data=None,
                       request=None, payload_data=None, return_all_data=False, add_traceback=False):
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
		if self.rollbar is False:
			print(message)
			return
		payload_data = get_payload_data(payload_data)
		if not self.rollbar:
			self._connect()
		result = self.rollbar.report_message(message, level, request,
		                                     extra_data, payload_data, add_traceback=add_traceback)
		return result
	send_message = report_message

##_ERRORLOGGER = None
##def ERRORLOGGER():
##	global _ERRORLOGGER
##	if _ERRORLOGGER is None:
##		_ERRORLOGGER = ErrorLogger()
##	return _ERRORLOGGER

def get_payload_data(data=None):
	data = data or {}
	if 'maya' in sys.executable.lower():
		for k, v in get_maya_info().items():
			data[k] = v
	return {}

def get_maya_info():
	import pymel.all as p
	import qscripts
	import studio
	data = {
	    'maya_scene': p.sceneName(),
	    'qscripts_version': qscripts.__version__,
	    'studio_version': studio.__version__,
	    'user': os.getenv('USERNAME', os.getenv('USER'))
	}
	return data

def simple_traceback(tb=None): # also in lib.debug - probably belongs here
	"""Produce a traceback where each frame in the stack is represented by just one line of text"""
	if tb is None:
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
	# fixme: This is same as catch_errors(), swallow() in C:\qvisten_pipeline\qshot-dev\qshot\core\support.py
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
				print('-' * 100)
				print('# **Caught error:**\n #'),
				trace = simple_traceback()
				if trace:
					print('\n# '.join(trace))

				etype, value, tb = sys.exc_info()
				print('# %s' + traceback.format_exception_only(etype, value)[-1].strip())
				print('-' * 100)
			return
		return res
	return catch_errors_wrapper


class CatchErrorContext():
	"""
	Context manager that reports any errors raised inside the context to Rollbar.::

	   def foo(bar):
	       assert bar==2

       with CatchErrorContext(message='oh darn'):
	      foo(bar=1)

    Args:
       message (str): A message that will be printed if an exception is caught.
          When not passed (default), the exception message will be printed instead.
       dialog (bool): Display the error message in a Qt dialog. Only implemented in Maya for now.
	   raise_exception (bool): Raise the exception after reporting it. Default False.
    """
	def __init__(self, message='', dialog=False, raise_exception=False):
		self.message = message
		self.dialog = dialog
		self.raise_exception = raise_exception

	def __enter__(self):
		pass

	def __exit__(self, exc_type, exc_val, traceback):
		if exc_type is not None:
			from qshot.config import DEBUG_SETTINGS
			logger = ErrorLogger('qscripts', suppress_reinit_warning=True)
			try:
				x = logger.report_exception()
				print('Rollbar: %s' % x)
			except Exception as err:
				print('Reporting error to RollBar failed')
				print(repr(err))

			if self.message:
				print(self.message)

			if self.dialog:
				import pymel.all as p
				if self.message:
					# Maya only
					p.confirmDialog(t='Error', m=self.message)
				else:
					import traceback
					etype, value, tb = sys.exc_info()
					message = traceback.format_exception_only(etype, value)[-1].strip()
					p.confirmDialog(t='Error', m=message)

			if self.raise_exception or DEBUG_SETTINGS['raise_caught_exceptions']:
				raise exc_type, exc_val, traceback
			return True # Exception will be swallowed - see PEP-0343


def _get_error_reporter(): # closure, but why?
	import qshot
	ROLLBAR = {
	    'inited': False,
	    'module': None}
	def _get_rollbar():
		if ROLLBAR['inited']:
			import rollbar
			return rollbar
		else:
			import rollbar
			rollbar.init(_ROLLBAR_ACCESS_TOKEN['qshot'], qshot.__version__)
			ROLLBAR['inited'] = True
			ROLLBAR['module'] = rollbar
		return rollbar
	return _get_rollbar
get_error_reporter = _get_error_reporter() # closure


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

# -----------------------------------------------------------------------------

_DEFAULT_RECIPIENTS = ['jo@qvisten.no']
def send_error_mail(subject='', recipients='', print_=True):
	stack = traceback.extract_stack()
	filename = os.path.basename(stack[-1][0])
	formatted_exception =  traceback.format_exception(*sys.exc_info())
	if not subject:
		subject = '%s: %s' % (filename, formatted_exception[-1])
	text = ['<pre>']
	text.extend(formatted_exception)
	text.extend(['</pre>','<br><br>'])

	import qshot
	text.append(qshot.get_environment()['html'])
	_send_mail(subject, message= '\n'.join(text),
	          recipients=recipients, print_=print_)

def _send_mail(subject='', message='', recipients='',
              mail_server=None, print_=True):
	tm = time.time()
	from gmail import GMail
	from email.mime.text import MIMEText
	import qshot
	from qshot.lib.gmail import GMail, Message

	recipients = recipients or _DEFAULT_RECIPIENTS
	if isinstance(recipients, (list, tuple)):
		recipients = ','.join(recipients)

	TM = tm = time.time()
	gmail = GMail('Qshot <%s>' % qshot.config.MAIL[0], qshot.config.MAIL[1])
	connection = gmail.connect()
	if print_:
		print('Connected to Gmail in %s seconds' % round(time.time()-tm, 3))

	tm = time.time()
	mimetext = MIMEText(message, 'plain', _charset='utf-8')
	msg_obj = Message(to = recipients,
	                  subject = subject,
	                  text = message,
	                  html = message,
	                  sender = 'Qshot <%s>' % qshot.config.MAIL[0])
	gmail.send(msg_obj)
	print('Sent mail in %s seconds' % round(time.time()-tm, 3))
	print('Send mail total: %s seconds' % round(time.time()-TM, 3))

# -----------------------------------------------------------------------------


def stacktrace(err, stack=None, show_locals=False):
	"""
	Big and dirty old function - this may be deprecated in the future.

	Based on ``print_exc_plus()`` -
	http://code.activestate.com/recipes/52215-get-more-information-from-tracebacks

	Python's standard Exception traceback provides a lot of useful information about
	where and why an error occurred. However, it is possible to provide a lot more
	information, such as all the local values at each step in the stack - from the
	initial call to down through other functions until we reach the point where the
	actual error occurred.

	This is particularly usefil for use in bugreports. By including the stack values,
	you can analyze more closely what was going on when Python keeled over.

	For example ::

		  from qlib.error_reporting import *

		  def my_function(arg1, arg2):
			  hello = 123
			  raiseHell(arg1, arg2, hello)

		  def myDef2(*args):
			  someValue = 456
			  raiseHell(*args)

		  my_function('a', 'b')

	This will result in an error, and print something like this: ::

		  ---------------------------------------------------------------------------------------------------------------------
		  Stack trace, innermost last:

		  <module> in <maya console> at line 15
		  locals()

		  my_function in <maya console> at line 8
							  arg1 =  a
							  arg2 =  b
							 hello =  123


		  raiseHell in s:\scripts\jjscripts_beta\qbrain\util\stacktrace.py at line 89
							  args =  ('a', 'b', 123)
							kwargs =  {}


		  # Error: global name 'undeclared_variable' is not defined
		  # Traceback (most recent call last):
		  #   File "<maya console>", line 14, in <module>
		  #   File "s:\scripts\jjscripts_beta\qbrain\util\stacktrace.py", line 24, in wrapper
		  #     raise TotalDeath, str(err)
		  # TotalDeath: global name 'undeclared_variable' is not defined #
	"""
	entries = []
	errs = []
	errs.append('\n'+'-'*79)
	errs.append('Stack trace, innermost last:\n')

	if stack:
		for frame in stack:
			_stacktrace_entry(frame, entries, errs, show_locals)
	else:
		# exc_info: Return information about the most recent exception caught
		# by an except clause in the current stack frame or in an older stack frame.
		tb = sys.exc_info()[2]
		while 1:
			if not tb.tb_next:
				break
			tb = tb.tb_next

		stack = []
		# The first stack frame represents the state at the point where we crashed,
		# and contains all previous item in the call stack.
		f = tb.tb_frame

		# From there we step backwards in the stack, with each frame
		# representing the state at that point.
		while f:
			stack.append(f)
			f = f.f_back
		stack.reverse()

		text = []
		for i, frame in enumerate(stack):
			_stacktrace_entry(frame, entries, errs)

	errs.append('-'*79)
	errs.extend(entries)
	errs.append('')
	errs.append('%s: %s' % (err.__class__.__name__, err))
	return errs


STACK = [] # huh?
def _stacktrace_entry(frame, entries, errs, show_locals=False):
	global STACK
	filename = frame.f_code.co_filename
	if  any([f in filename for f in ('Wing IDE', 'tserver', 'error_handling.py')]):
		return

	# Start each frame's section with the function/method name, filename, linenum
	name = frame.f_code.co_name # module, class, function
	filename = frame.f_code.co_filename
	filename = os.name=='nt' and filename.replace('/', '\\') or filename
	linenum = frame.f_lineno
	frame_locals = frame.f_locals

	# try to get hold of class name (stupid hack)
	if 'self' in frame_locals.keys():
		name = '%s.%s' % (frame_locals['self'].__class__.__name__, name)

	stack_num = len(entries)

	if filename == 'wrapper': # skip decorators
		errs.append("[%stack_num)s]: %(name)s in %(filename)s at line %(linenum)s (decorator; skipped)" % locals())
		return

	# Start each frame's section with the function/method name, filename, linenum
	# for example
	# cmd_submitRender in s:\scripts\...\rendersubmit.pyw at line 598
	errs.append("[%(stack_num)s]: %(name)s\n(%(filename)s - line %(linenum)s)" % locals())

	if name.startswith('<module>'):
		# The first item is the initial module that the call originated from
		# we have no need for that, as it'll only show the globals
		errs.append('...')
		return

	if show_locals:
		for key, value in frame_locals.items():
			# Add the frame's locals (values passed to each function)
			errs.append(u"%20s = " % key)
			# Calling str() on an unknown object can cause an error. Errors are bad.
			try:
				if callable(value):
					#print 'CALLABLE', value
					continue

				if isinstance(value, basestring):
					value = "'%s'" % value
				errs[-1] = errs[-1] + unicode(value)[:400]
			except Exception, err:
				errs[-1] = errs[-1] + str(type(err)) + ' ' + err.__str__()

	#entries.append('# STACK[%s]:  File "%s", line %s, in %s' % (len(STACK), frame.f_code.co_filename, frame.f_lineno, frame.f_code.co_name))
	entries.append('# [%s]: "%s", line %s, in %s' % (stack_num, frame.f_code.co_filename, frame.f_lineno, frame.f_code.co_name))
	errs.append('')

if __name__=='__main__':
##	report_message('fun with bananas', use_qshot_errorlogger=True)
##	report_message('more fun with bananas', use_qshot_errorlogger=False)
##	@catch_errors
##	def _make_mistake():
##		decorator_fail()
##	_make_mistake()

	def _do_nice_thing():
		return 123

	def _context_fail_x1():
		_context_fail_x2()

	def _context_fail_x2():
		this_will_fail()


	with CatchErrorContext(message='oh darn'): # won't swallow anything
		result = _do_nice_thing()
		assert result==123

	with CatchErrorContext(message='oh darn'): # will swallow
		_context_fail_x1()

	with CatchErrorContext(message='damnit', extra_data={'a': 1, 'b': 2}): # will swallow
		_context_fail_x1()
	print(result2)