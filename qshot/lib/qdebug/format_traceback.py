from __future__ import print_function, absolute_import
from .qsix import basestring, unicode

import os, sys, time
import warnings
import traceback
from fnmatch import fnmatch
from qshot.qsix import basestring
from qshot.qsix import unicode

def format_traceback(err=None, 
					 stack=None, 
					 show_locals=True,
					 exclude_unittest_package=True,
					 ignore_site_packages=False):
	r"""
	Big and dirty old function - this may be deprecated in the future.

	Based on ``print_exc_plus()`` -
	http://code.activestate.com/recipes/52215-get-more-information-from-tracebacks

	Python's standard Exception format_traceback provides a lot of useful information about
	where and why an error occurred. However, it is possible to provide a lot more
	information, such as all the local values at each step in the stack - from the
	initial call to down through other functions until we reach the point where the
	actual error occurred.

	This is particularly usefil for use in bugreports. By including the stack values,
	you can analyze more closely what was going on when Python keeled over.

	For example ::

		  from qdebug import format_traceback

		  def my_function(arg1, arg2):
			  hello = 123
			  raiseHell(arg1, arg2, hello)

		  def myDef2(*args):
			  someValue = 456
			  raiseHell(*args)

		  try:
		      my_function('a', 'b')
		  except Exce:
		      print('\n'.join(format_traceback(err, show_locals=True)))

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
	def main(stack):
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
				if ignore_site_packages:
					ignore = ['site-packages', '/multiprocessing/', '/asyncio/']
					if any([x in f.f_code.co_filename for x in ignore]):
						continue
				if not (exclude_unittest_package
				        and fnmatch(f.f_code.co_filename, '*Python*lib*unittest*')):
					stack.append(f)
				f = f.f_back
			stack.reverse()

			text = []
			for i, frame in enumerate(stack):
				_stacktrace_entry(frame, entries, errs, show_locals)

		errs.append('-'*79)
		errs.extend(entries)
		try:
			errs.append(repr(err[1]))
		except:
			errs.append(repr(err)) # huh?
		return errs


	STACK = [] # huh?
	def _stacktrace_entry(frame, entries, errs, show_locals=False):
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

		if show_locals and frame_locals:
			longest_key = max([len(k) for k in frame_locals.keys()])
			for key, value in frame_locals.items():
				# Add the frame's locals (values passed to each function)
				key_str = u"%s  %s = " % (' '*longest_key,key)
				# Calling str() on an unknown object can cause an error. Errors are bad.
				try:
					if callable(value):
						#print 'CALLABLE', value
						continue

					if isinstance(value, basestring):
						value = "'%s'" % value
					errs.append(key_str +  unicode(value)[:400])
				except Exception as err:
					# huh...
					errs.append(key_str +  str(type(err)) + ' ' + err.__str__())

		entries.append('# [%s]: "%s", line %s, in %s' % (stack_num, frame.f_code.co_filename, frame.f_lineno, frame.f_code.co_name))
		errs.append('')

	return main(stack)

def _demo():
	def foo(a):
		bar(a, 2)
	def bar(a, b):
		abc(a, b, 3)
	def abc(a, b, c):
		xyz(a, b, c, 4)
	def xys(*args):
		this_will_fail_miserably()

	try:
		foo(1)
	except Exception as err:
		print('\n'.join(format_traceback(err, show_locals=True)))

if __name__=='__main__':
	_demo()