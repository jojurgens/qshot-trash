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

	def __init__(self, error_level='strict', mail=True, recipients='jo@qvisten.no'):
		"""
		Called when module is executed/imported. Sets the decorator arguments
		"""
		self.error_level = error_level
		self.mail = mail
		self.recipients = recipients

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
						  recipients = self.recipients)
					return -666
				else:
					stack = stacktrace(err)
					print '\n'.join(stack)
					raise err

		return wrapped_f
handle_errors = error_handler

def ERROR(error=None, level='strict',
          mail=True,
          exception_type=Exception,
          stack=None,
          recipients=None,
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
	if error is None:
		error = sys.exc_info()[1]

	if level=='panic':
		mail = True
		level = 'noisy'
	if not isinstance(error, Exception):
		try:
			raise exception_type(error)
		except Exception as error:
			pass

	formatted_exception = traceback.format_exception(*sys.exc_info())

	if mail:
		send_error_mail(recipients=recipients)

	if level in ('trace', 'noisy', 'strict', 'warn'):
		print '\n'.join(formatted_exception)

	if level in ('ignore', 'warn', 'trace'):
		return error

	if level in ('noisy', 'strict'):
		raise error
	else:
		return error, formatted_exception


def _demo():
	def a(*args, **kwargs):
		b(*args, **kwargs)

	def b(*args, **kwargs):
		c(*args, **kwargs)

	def c(*args, **kwargs):
		print defined

	@error_handler('warn', mail=False)
	def catch_error(*args, **kwargs):
		print defined

	try:
		a(1,2,3, foo='bar')
	except:
		ERROR()

#!/usr/bin/python
# -*- coding: utf-8-*-
#
from qshot.lib.error_handling import ERROR, error_handler

def a(*args, **kwargs):
	b(*args, **kwargs)

def b(*args, **kwargs):
	raise_hell(*args, **kwargs)

@error_handler('warn', True)
def raise_hell(*args, **kwargs):
	'''This function raises a ``NameError``. Nothing more.'''
	SILLY_STRING = u'זרו'
	print thisStringDoesntExist

if __name__=='__main__':
	#a(1,2,3,4, monkey=True)
	#import qshot.sql.helpers as sqh
	#sqh.execute('SELECT banana FROM swedish_pork')

	from qshot.sql.model import Project
	try:
		Project.find_one(Project.id==-1)
	except Exception as err:
		ERROR(err, 'warn', mail=True)

# error_reporter.py trash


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
##		version = __version__
##
##		if ROOT_EXTERNAL not in _sys.path:
##			_sys.path.append(ROOT_EXTERNAL)
##		import rollbar
##		rollbar.init('f976dc84a1d047af9051fe37d5dbaf1f', version)
##		ROLLBAR = True
##	return rollbar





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



if __name__=='__main__':
	_demo()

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