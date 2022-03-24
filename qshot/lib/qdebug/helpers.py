from __future__ import print_function, absolute_import
import os, sys
##_PY3 = sys.version_info.major==3
##if not _PY3:
##	from . refresh import refresh

def swallow_stdout():
	"""
	Disable stdout (printing). This is recomended when running with pythonw.exe,
	as printing can sometimes cause 'Bad File Descriptor' errors.
	"""
	class SwallowStdOut:
		def write(self, string):
			pass
		def close(self):
			pass
		def flush(self):
			pass

	if not hasattr(sys, '_original_sys_stdout'):
		sys._original_sys_stdout = sys.stdout
		sys.stdout = SwallowStdOut()

		import warnings
		warnings.filterwarnings("ignore")

def wing(ignore_errors=True, quiet=True):
	"""Connect to WingIDE's debugger."""
	if os.getenv('WINGDB_ACTIVE'):
		return
	def do_IT(pth):
		try:
			sys.path.insert(0, pth)
			import wingdbstub
			print(wingdbstub)
			wingdbstub.Ensure()
			if not quiet:
				print('Connected to Wing IDE')
			sys.path.pop(0)
		except Exception as err:
			sys.path.pop(0)
			if not quiet:
				print('Imported wingdbstub from %s' % pth)
				print('Connecting to WingIDE failed:\n%s' % repr(err))
			if ignore_errors:
				return False
			else:
				raise err
		return True

	if os.getenv('WINGHOME'):
		# Note that WINGHOME is only set when the debugger is running.
		# So if we want to use a specific version of Wing when executing in
		# standalone Python or from Debug / Debug Environment, we need to set
		# this env var somewhere - like in Project Properties when launching as
		# external process from Wing.
		do_IT(os.getenv('WINGHOME'))
		return

	for pth in (
		#r'C:\Program Files (x86)\Wing Pro 8',
		r'C:\Program Files (x86)\Wing Pro 7.2',
		r'C:\Program Files (x86)\Wing Pro 7.1',
		r'C:\Program Files (x86)\Wing Pro 7.0'):
		if os.path.exists(pth):
			break
	if pth:
		if do_IT(pth):
			return
	if not ignore_errors:
		raise OSError('Could not find WingIDE')

def simple_traceback(print_=False, full_path=True):
	"""
    Print a traceback to the point where this function is called from. ::

        def first():
           second()
        def second():
           print_traceback()
        def print_traceback():
           simple_traceback(full_path=True)

        first()

    This produces output like this: ::

        c:/script.py 13 <module>
        c:/script.py 4 first
        c:/script.py 8 second
        c:/script.py 11 print_traceback
	"""
	import os, traceback
	tb = [x for x in traceback.extract_stack()
          if ('Wing' not in x[0]
	          and 'wingide' not in x[0]
	          and x[2] not in ('simple_traceback', '_print_error',
	                           'report_message', 'catch_errors_wrapper'))]
	simpletrace = []
	for x in tb: # x = tb[0]
		if not full_path:
			filename = os.path.split(x[0])[-1].replace('.py','')
		else:
			filename = x[0].replace('\\', '/').split('/qshot/')[-1]
		simpletrace.append('{filename} {line} {func}'
	                       .format(filename=filename, line=x[1], func=x[2]))
	if print_:
		print('\n'.join(simpletrace))
	else:
		return simpletrace

def assert_raises(exception, function, *args, **kw):
	"""
    Assert that calling ``function`` with given arguments results in the
    expected ``exception`` and (optionally) error message. ::

        def do_something(arg1, args2=2):
            raise RuntimeError('Total Fail')

        def do_something2():
            return

        assert_raises(RuntimeError, do_something, 1, 3, error_message='Total Fail')
        # result: True

        assert_raises(TypeError, do_something, 1, 3, error_message='Bad Stuff')
        # Result:
        # AssertionError: Wrong error message: Got "Total Fail"; expected "Bad Stuff"


        assert_raises(RuntimeError, do_something2)
        # Result:
        # AssertionError: Expected RuntimeError; got TypeError
    """
	error_message = kw.pop('error_message', '')
	if 'error_message_match' in kw:
		raise DeprecationWarning('error_message_match - use error_message with `*`')

	def assert_message(err):
		if not fnmatch(err.args[0], error_message):
			raise AssertionError('Wrong error message: Got "%s"; expected message to contain "%s"'
		                         % (err.args[0], error_message))

	if isinstance(exception, basestring):
		# We may pass the name of the exception we want, as isinstance may not
		# agree with us because of import paths etc
		try:
			function(*args, **kw)
		except Exception as err:
			if err.__class__.__name__ == exception:
				if error_message:
					# got the expected exception, now test that the error message is correct
					assert_message(err)
				return err
			else:
				raise AssertionError("Expected %s; caught %s" \
								     % (exception, err.__class__.__name__))
		raise AssertionError("Function didn't raise any exceptions")
	else:
		try:
			function(*args, **kw)
		except Exception as err:
			if error_message:
				# got the expected exception, now test that the error message is correct
				assert_message(err)
			return err
		except Exception as err:
			raise AssertionError("expected %s; got %s"
						         % (exception.__name__, repr(err)))
		raise AssertionError("Function didn't raise any exceptions")

def typecheck(value, objtype, required=False, name=''):
	if value in (None,'') and required:
		raise TypeError('Required argument is None')
	elif value and not isinstance(value, objtype):
		raise TypeError('Argument is %s - expected %s' % (type(value), objtype))

##def typecheck_list(x, list_content=None):
##	if not isinstance(x, list):
##		raise TypeError('Expected list; got %s' % type(x))
##	if list_content and x:
##		for xx in x:
##			if not isinstance(xx, list_content):
##				for ,  in enumerate():
##					if isinstance(list_content, (list,tup;
##				expect = [str(type(t)).split("'")[1]
##				raise TypeError('Expected list of %s; found %s'
##				                % (str(type(x)).split("'")[1],
##				                   str(type(xx)).split("'")[1]))

##def typecheck_int_long(x):
##	if not isinstance(x, (int,long)):
##		raise TypeError('Expected int; got %s' % type(x))


def address(obj, address_only=True):
	"""Return object address as a string: ``'<classname @ address>'``"""
	if address_only:
		return hex(id(obj)).upper().replace('X', 'x')
	return "<%s @ %s>" % (obj.__class__.__name__,
		                  hex(id(obj)).upper().replace('X', 'x'))

def resolve_pyc(filepath):
	if sys.version_info.major > 2:
		# Not tested
		filepath = filepath.replace('\\', '/')\
			               .replace('/__pycache__/', '')\
			               .split('.cpython-3')[0]+'.py'
	else:
		filepath = filepath.replace('.pyc', '.py').replace('.PYC', '.PY')
	return filepath

def print_sys_argv(indent=10):
	"""Formats sys.argvs so that each argument is on a new line"""
	text = []
	args = sys.argv[1:]

	if len(args)>1:
		y = 0
		for x in args:
			if y > len(args)-1:
				break
			elif y==len(args)-1:
				this, next_ =  args[y], ''
			else:
				this, next_ =  args[y], args[y+1]
				
			if y!=len(args)-1 and next_.startswith('-'):
				y += 1
				text.append(this)
			elif y==len(args)-1:
				text.append(this)
				break
			else:
				key, value = this, next_.strip()
				if ' ' in value:
					value = '"%s"' % value
				text.append('%s %s' % ((key, value)))
				y = y+2
	prefix = '\n' + (' ' * indent)
	print('python %s%s%s' % (sys.argv[0], prefix, prefix.join(text)))
	
	
def list_callable(filepath, public_only=True, print_names=False, all_string=False):
	"""http://stackoverflow.com/questions/139180/listing-all-functions-in-a-python-module"""
	# print sorted([x[0] for x in list_callable(r'c:\qvisten_pipeline\qshot-dev\qshot\lib\debug.py')])

	import ast
	filepath = resolve_pyc(filepath)
	
	def top_level_functions(body):
		return (f for f in body
		        if isinstance(f, ast.FunctionDef) or isinstance(f, ast.ClassDef))

	def parse_ast(filepath):
		with open(filepath, "rt") as file:
			return ast.parse(file.read(), filename=filepath)

	tree = parse_ast(filepath)
	result = []
	for func in top_level_functions(tree.body):
		if public_only is False or not func.name.startswith('_'):
			result.append((func.name,func))
	if print_names:
		if all_string:
			print('__all__ = %s' % sorted([o[0] for o in result]))
		else:
			print(sorted([o[0] for o in result]))
	return result
	
"""
list_callable() can be quite useful for populating ``__all``, so that we 
don't have to make sure that we remember to include all new none-private functions.
See how much time we save here? Make sure you use that time for something valuable!
"""
import qsix
__all__ = sorted([x[0] for x in list_callable(__file__)])