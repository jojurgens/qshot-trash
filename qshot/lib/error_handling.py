import sys, os, time
import datetime
import traceback
_DEFAULT_RECIPIENTS ='jo@qvisten.no'

class error_handler(object):
	'''
	Decorator to handle errors. Default behaviour is to print
	an error and mail a detailed traceback to the developers.

	If global_usersetup is run from a development folder, the original
	exception is raised.
	'''

	def __init__(self, error_level='strict', mail=True, mailto='jo@qvisten.no'):
		"""
		Called when module is executed/imported. Sets the decorator arguments
		"""
		self.error_level = error_level
		self.mail = mail
		self.mailto = mailto

	def __call__(self, func):
		"""
		If there are decorator arguments, __call__() is only called
		once, as part of the decoration process! You can only give
		it a single argument, which is the function object.
		"""
		def wrapped_f(*args, **kwargs):
			try:
				return func(*args, **kwargs)
			except Exception as err:
				if self.error_level:
					ERROR(err,
					      self.error_level,
					      mail = self.mail,
						  mailto = self.mailto)
					return -666
				else:
					stack = stacktrace(err)
					print '\n'.join(stack)
					raise err

		return wrapped_f
handle_errors = error_handler

def ERROR(error, level='strict',
          mail=True,
          exception_type=Exception,
          stack=None,
          mailto=None,
          message=''):
	'''
	Handle errors by passing silently, printing or raising exceptions.

	:param str error:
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
	if level=='panic':
		mail = True
		level = 'noisy'
##	def mail_and_stack_shit(error):
####		if stack:
####			if mail:
####				send_mail(text='\n'.join(stack), mailto='jojurgens@gmail.com')
####			return stack, None
	if not isinstance(error, Exception):
		try:
			raise exception_type(error)
		except Exception as error:
			pass

	stack  = stacktrace(error)

	if mail:
		if message:
			text = '%s\n\n%s' % (message, '\n'.join(stack))
		else:
			text = '\n'.join(stack)
		send_mail(message=text, recipients=mailto)

	if level in ('trace', 'noisy', 'strict', 'warn'):
		print '\n'.join(stack)

	if level in ('ignore', 'warn', 'trace'):
		return error

	if level in ('noisy', 'strict'):
		raise error
	else:
		return error, stack



def stacktrace(err, stack=None, show_locals=False):
	"""
	Big and diry old function - this may be deprecated in the future.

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

		  from qlib.error_handling import *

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

	# Start each frame's section with the function/method name, filenamem, linenum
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


def send_mail(subject='', message='', recipients=None,
              mail_server=None, use_gmail=True):
	tm = time.time()
	from socket import gethostname
	import qshot.lib.gmail as mail

	recipients = recipients or 'jo@qvisten.no'

	hostname = gethostname()
	username = os.environ.get('USER', os.environ.get('USERNAME'))
	date = datetime.datetime.now().strftime('%Y-%m-%d %H.%M.%S')
	subject = u'Error on %(hostname)s, user %(username)s, at %(date)s.'% locals()

	if isinstance(message, (list, tuple)):
		message = '\n'.join(message)

	if isinstance(recipients, basestring):
		recipients = [recipients]
	#recipients.append('automated.massage@gmail.com')

	body = message
	body_html = '<font size=2><pre>2%s</pre></font>' % message

	mail = {
	    'recipient': recipients,
	    'author': os.getenv('USERNAME', os.getenv('USER')),
	    'subject': subject,
	    'text': '<span style="font-size:12px"><pre>'+body+'</pre></span>'
	}
	import qshot
	from qshot import Path
	tempfile = Path().tempfile(suffix='.qshot_bug_report').write(mail, pickle=True)
	import subprocess
	import qlib.mail
	
	#mail_py = Path(qshot.ROOT, 'lib/mail_command.py')
	#cmd = '"%s" "%s"'%(mail_py, tempfile)
	##print cmd
	##process = subprocess.Popen(['"%s\\qmail.py"'%qlib.mail.__path__[0], tempfile.str], shell=0)
	##process.communicate()
	#bat = Path().tempfile(suffix='.bat').write(cmd)
	##os.system(bat)
	#process = subprocess.Popen(qshot.PYTHON + ' '+cmd)
	#process.communicate()
	
	#print bat

##	#qlib.mail.send_gmail(recipients, 'qScripts', subject, html=body)
##	mail.send_mail(to=recipients, sender='qScripts@qvisten.no',
##	               subject=subject, text=body)
##	print 'Mail:', (round(time.time()-tm, 3))
def a(*args, **kwargs):
	b(*args, **kwargs)

def b(*args, **kwargs):
	raise_hell(*args, **kwargs)

@error_handler('warn', mail=False)
def raise_hell(*args, **kwargs):
	'''This function raises a ``NameError``. Nothing more.'''
	print thisStringDoesntExist

if __name__=='__main__':
	try:
		this_fuction_doesnt_exist(1,2,3, foo='bar')
	except Exception as err:
		import traceback
		tb = traceback.extract_stack()
		trace = stacktrace(err)
		trace

##print 'frame.f_back         ', frame.f_back
##print 'frame.f_builtins     ', frame.f_builtins
##print 'frame.f_code         ', frame.f_code
##print 'frame.f_exc_traceback', frame.f_exc_traceback
##print 'frame.f_exc_type     ', frame.f_exc_type
##print 'frame.f_exc_value    ', frame.f_exc_value
##print 'frame.f_globals      ', frame.f_globals
##print 'frame.f_lasti        ', frame.f_lasti
##print 'frame.f_lineno       ', frame.f_lineno
##print 'frame.f_locals       ', frame.f_locals
##print 'frame.f_restricted   ', frame.f_restricted
##print 'frame.f_trace        ', frame.f_trace

##print 'frame.f_code.co_cellvars    ', frame.f_code.co_cellvars
##print 'frame.f_code.co_code        ', frame.f_code.co_code
##print 'frame.f_code.co_consts      ', frame.f_code.co_consts
##print 'frame.f_code.co_filename    ', frame.f_code.co_filename
##print 'frame.f_code.co_firstlineno ', frame.f_code.co_firstlineno
##print 'frame.f_code.co_flags       ', frame.f_code.co_flags
##print 'frame.f_code.co_freevars    ', frame.f_code.co_freevars
##print 'frame.f_code.co_lnotab      ', frame.f_code.co_lnotab
##print 'frame.f_code.co_name        ', frame.f_code.co_name
##print 'frame.f_code.co_names       ', frame.f_code.co_names
##print 'frame.f_code.co_nlocals     ', frame.f_code.co_nlocals
##print 'frame.f_code.co_stacksize   ', frame.f_code.co_stacksize
##print 'frame.f_code.co_varnames    ', frame.f_code.co_varnames