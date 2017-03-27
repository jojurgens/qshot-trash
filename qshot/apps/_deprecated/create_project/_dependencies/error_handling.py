'''
Based on ``print_exc_plus()``

http://code.activestate.com/recipes/52215-get-more-information-from-tracebacks

Python's standard Exception traceback provides a lot of useful information about
where and why an error occurred. However, it is possible to provide a lot more
information, such as all the local values at each step in the stack - from the
initial call to down through other functions until we reach the point where the
actual error occurred.

This is particularly usefil for use in bugreports. By including the stack values,
you can analyze more closely what was going on when Python keeled over.

For example ::

	  from qlib.error_handling import *

	  def myDef1(arg1, arg2):
		  hello = 123
		  raiseHell(arg1, arg2, hello)

	  def myDef2(*args):
		  someValue = 456
		  raiseHell(*args)

	  myDef1('a', 'b')

This will result in an error, and print something like this: ::

	  """

	  ---------------------------------------------------------------------------------------------------------------------
	  Stack trace, innermost last:

	  <module> in <maya console> at line 15
	  locals()

	  myDef1 in <maya console> at line 8
						  arg1 =  a
						  arg2 =  b
						 hello =  123


	  raiseHell in s:\scripts\jjscripts_beta\qbrain\util\stacktrace.py at line 89
						  args =  ('a', 'b', 123)
						kwargs =  {}


	  # Error: global name 'thisStringDoesntExist' is not defined
	  # Traceback (most recent call last):
	  #   File "<maya console>", line 14, in <module>
	  #   File "s:\scripts\jjscripts_beta\qbrain\util\stacktrace.py", line 24, in wrapper
	  #     raise TotalDeath, str(err)
	  # TotalDeath: global name 'thisStringDoesntExist' is not defined #
	  ""
'''
import sys, os, time
import datetime
import traceback

def ERROR(message_or_exception_instance, level='strict',
          exception_type=Exception, mail=False, stack=None, mailto=None):
	'''Handle errors by passing silently, printing or raising exceptions.

	:param str message_or_exception_instance:
	   The message to print or use in exception - OR an actual exception instance to handle.
	:param str level:
	   How to handle the expressions. 'ignore', 'warn', 'strict' or 'panic'. See below.
	:param str exception_object:
	   Optional.
	:param str exception_type:
	   Optional. What type of exception to raise. Raises ``Exception`` if not specified.

	The different levels for errors are:

	============    ==============================================================================================
	*ignore*        Does nothing.
	*warn*          Print a warning.
	*strict*        Raise an exception.
	*trace*         Prints a detailed traceback *without* raising an exception.
	*noisy*         Prints a detailed traceback *and* raises an exception.
	*mail*          Mail the traceback.
	============    ==============================================================================================

	Note that the function name is upper case (very un-Pythonic) so that
	it's easier to spot when reading the source code.
	'''
	raise message_or_exception_instance
	#if 'mail' or level in ('trace', 'noisy', 'panic'):
	if level=='panic':
		mail = True
		level = 'noisy'
	def mail_and_stack_shit():
##		if stack:
##			if mail:
##				email_bugreport(text='\n'.join(stack), mailto='jojurgens@gmail.com')
##			return stack, None
		if isinstance(message_or_exception_instance, Exception):
			# Exception instance passed; use that
			stack = stacktrace(message_or_exception_instance)
			if mail:
				print 'mail 1'
				email_bugreport('\n'.join(stack))
			return stack, message_or_exception_instance
		else:
			try:
				raise exception_type(message_or_exception_instance)
			except Exception as err:
				stack  = stacktrace(err)
				if mail:
					print 'mail2'
					email_bugreport('\n'.join(stack), 'jojurgens@gmail.com')
		return stack, message_or_exception_instance

	if mail or level in ('trace', 'noisy', 'trace'):
		stack, x = mail_and_stack_shit()
		if level in ('trace', 'noisy', 'trace'):
			print '\n'.join(stack)

	if level=='warn':
		print str(message_or_exception_instance)

	if level in ('ignore', 'warn', 'trace'):
		return message_or_exception_instance

	if isinstance(message_or_exception_instance, Exception):
		# Exception instance passed' raise that
		if level in ('noisy', 'trace'):
			print '\n'.join(stack)

		if level in ('noisy', 'strict'):
			raise message_or_exception_instance

		try:
			raise exception_type(message_or_exception_instance)
		except Exception as err:
			stack = stacktrace(err)
			print '\n'.join(stack)
			if level=='noisy':
				raise exception_type(message_or_exception_instance)
	else:
		raise exception_type(message_or_exception_instance)



def stacktrace(err, stack=None):
	makeShits = []
	errs = []
	errs.append('\n'+'-'*79)
	errs.append('Stack trace, innermost last:\n')

	if stack:
		for frame in stack:
			_stacktrace_doPrint(frame, makeShits, errs)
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
			_stacktrace_doPrint(frame, makeShits, errs)

	errs.append('-'*79)
	errs.extend(makeShits)
	errs.append('')
	errs.append('%s: %s' % (err.__class__.__name__, err))
	return errs

STACK = [] # huh?
def _stacktrace_doPrint(frame, makeShits, errs):
	global STACK
	filename = frame.f_code.co_filename
	if  any([f in filename for f in ('Wing IDE 4.0', 'tserver', 'error_handling.py')]):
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

	stack_num = len(makeShits)

	if filename == 'wrapper': # skip decorators
		errs.append("[%stack_num)s]: %(name)s in %(filename)s at line %(linenum)s (decorator; skipped)" % locals())
		return

	# Start each frame's section with the function/method name, filenamem, linenum
	# for example
	# cmd_submitRender in s:\scripts\...\rendersubmit.pyw at line 598
	errs.append("[%(stack_num)s]: %(name)s\n(%(filename)s - line %(linenum)s)" % locals())

	if name.startswith('<module>'):
		# The first item is the initial module that the call originated from
		# we have no need for that, as it'll only show the globals
		errs.append('...')
		return

	for key, value in frame_locals.items():
		# Add the frame's locals (values passed to each function)
		errs.append(u"%20s = " % key)
		# Calling str() on an unknown object can cause an error. Errors are bad.
		try:
			if isinstance(value, basestring):
				value = "'%s'" % value
			errs[-1] = errs[-1] + unicode(value)
		except Exception, err:
			errs[-1] = errs[-1] + str(type(err)) + ' ' + err.__str__()

	#makeShits.append('# STACK[%s]:  File "%s", line %s, in %s' % (len(STACK), frame.f_code.co_filename, frame.f_lineno, frame.f_code.co_name))
	makeShits.append('# [%s]: "%s", line %s, in %s' % (stack_num, frame.f_code.co_filename, frame.f_lineno, frame.f_code.co_name))
	errs.append('')

def email_bugreport(errormessage, recipients=None, mail_server=None, use_gmail=True):
	tm = time.time()
	from socket import gethostname
	import qlib.mail
	import qscripts_config as config

	recipients = recipients or config.mail['mail_to']

	hostname = gethostname()
	username = os.environ.get('USER', os.environ.get('USERNAME'))
	date = datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
	subject = u'Error on %(hostname)s, user %(username)s, at %(date)s.'% locals()

	if isinstance(errormessage, (list, tuple)):
		errormessage = '\n'.join(errormessage)

	recipients = recipients or config.mail['mail_to']

	if isinstance(recipients, basestring):
		recipients = [recipients]
	#recipients.append('automated.massage@gmail.com')

	body = errormessage
	body_html = '<font size=2><pre>2%s</pre></font>' % errormessage


	#qlib.mail.send_gmail(recipients, 'qScripts', subject, html=body)
	qlib.mail.send_mail(recipients, message=body)
	print 'Mail:', (round(time.time()-tm, 3))


'''
print 'frame.f_back         ', frame.f_back
print 'frame.f_builtins     ', frame.f_builtins
print 'frame.f_code         ', frame.f_code
print 'frame.f_exc_traceback', frame.f_exc_traceback
print 'frame.f_exc_type     ', frame.f_exc_type
print 'frame.f_exc_value    ', frame.f_exc_value
print 'frame.f_globals      ', frame.f_globals
print 'frame.f_lasti        ', frame.f_lasti
print 'frame.f_lineno       ', frame.f_lineno
print 'frame.f_locals       ', frame.f_locals
print 'frame.f_restricted   ', frame.f_restricted
print 'frame.f_trace        ', frame.f_trace

print 'frame.f_code.co_cellvars    ', frame.f_code.co_cellvars
print 'frame.f_code.co_code        ', frame.f_code.co_code
print 'frame.f_code.co_consts      ', frame.f_code.co_consts
print 'frame.f_code.co_filename    ', frame.f_code.co_filename
print 'frame.f_code.co_firstlineno ', frame.f_code.co_firstlineno
print 'frame.f_code.co_flags       ', frame.f_code.co_flags
print 'frame.f_code.co_freevars    ', frame.f_code.co_freevars
print 'frame.f_code.co_lnotab      ', frame.f_code.co_lnotab
print 'frame.f_code.co_name        ', frame.f_code.co_name
print 'frame.f_code.co_names       ', frame.f_code.co_names
print 'frame.f_code.co_nlocals     ', frame.f_code.co_nlocals
print 'frame.f_code.co_stacksize   ', frame.f_code.co_stacksize
print 'frame.f_code.co_varnames    ', frame.f_code.co_varnames
'''

def handle_errors(func):
	"""
	Decorator to handle all errors with the ``ERRORS`` function.

	Adding this to any function will ensure that the ``errors` argument (if passed)
	is observed, so that we can do stuff like email and such.

	This is kinda stupid and should take arguments lalala.

	This should only be used as a last line of defense to handle errors in
	production code. You will not have debugger access to the frame where
	the error actually ocurred when using this, so disable while debugging.
	"""
	def wrapper(*args, **kwargs):
		try:
			return func(*args, **kwargs)
		except Exception as err:
			error_level = kwargs.get('errors')
			if error_level:
				ERROR(unicode(err), error_level, err.__class__)
			else:
				stack = stacktrace(err)
				print '\n'.join(stack)
				raise err
		return -666
	try:
		return wrapper
	except:
		sys.stdout.restore()
