import os as _os, sys as _sys
from fnmatch import fnmatch as _fnmatch

if _sys.version_info.major==3:
	basestring = str

__all__ = [
	'address', 'assert_raises', 'compare_dicts', 'list_callable', 'print_sys_argv',
	'print_sys_argv', 'resolve_pyc', 'run_test', 'simple_traceback', 'coverage_end',
	'stupid_unicode_printer', 'swallow_stdout', 'typecheck', 'typecheck_many', 'wing',
	'Coverage', 'black_print', 'locals_to_dict', 'dot_dict', 'black_format', 'typecheck2',
	'text_diff'
]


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

	if not hasattr(_sys, '_original_sys_stdout'):
		_sys._original_sys_stdout = _sys.stdout
		_sys.stdout = SwallowStdOut()

		import warnings
		warnings.filterwarnings("ignore")

def wing(ignore_errors=True, quiet=True):
	"""Connect to WingIDE's debugger."""
	#if _os.getenv('WINGDB_ACTIVE'):
	#	return
	def do_IT(pth):
		try:
			_sys.path.insert(0, pth)
			import wingdbstub # type: ignore
			print(wingdbstub)
			wingdbstub.Ensure()
			if not quiet:
				print('Connected to Wing IDE')
			_sys.path.pop(0)
		except Exception as err:
			_sys.path.pop(0)
			if not quiet:
				print('Imported wingdbstub from %s' % pth)
				print('Connecting to WingIDE failed:\n%s' % repr(err))
			if ignore_errors:
				return False
			else:
				raise err
		return True

	if _os.getenv('WINGHOME'):
		# Note that WINGHOME is only set when the debugger is running.
		# So if we want to use a specific version of Wing when executing in
		# standalone Python or from Debug / Debug Environment, we need to set
		# this env var somewhere - like in Project Properties when launching as
		# external process from Wing.
		do_IT(_os.getenv('WINGHOME'))
		return

	for pth in (r'C:\Program Files\Wing Pro 9',):
		if _os.path.exists(pth):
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
	import traceback
	tb = [x for x in traceback.extract_stack()
          if ('Wing' not in x[0]
	          and 'wingide' not in x[0]
	          and 'reporter.py' not in x[0]
	          and 'error_handling.py' not in x[0]
	          and x[2] not in (
	              'simple_traceback', '_print_error', 'report_message', 'catch_errors_wrapper'
	          ))
	    ]
	simpletrace = []
	for x in tb: # x = tb[0]
		if not full_path:
			filename = _os.path.split(x[0])[-1].replace('.py','')
		else:
			filename = x[0].replace('\\', '/').split('/qshot/')[-1]
		simpletrace.append('{filename} {line} {func}'
	                       .format(filename=filename, line=x[1], func=x[2]))
	if print_:
		print('\n'.join(simpletrace))
	else:
		return simpletrace


def run_test(module, verbosity=1):
	"""Execute the tests in a ``unittest`` class."""
	import unittest
	suite = unittest.TestLoader().loadTestsFromTestCase(module)
	unittest.TextTestRunner(verbosity=verbosity).run(suite)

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
		if not _fnmatch(err.args[0], error_message):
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


_LAST_TEXT_DIFF = ''
def text_diff(line1, line2):
	diff_index = -1
	for i in range(min(len(line1), len(line2))):  # use xrange for Python 2
		if line1[i] != line2[i]:
			diff_index = i
			break

	if diff_index == -1 and len(line1) != len(line2):
		diff_index = min(len(line1), len(line2))

	if diff_index != -1:
		global _LAST_TEXT_DIFF

		marker = ' ' * diff_index + '#'
		print("{}\n{}\n{}".format(line1, line2, marker))

		if len(line1) > 50 and len(line2) > 50:
			start = max(0, diff_index - 20)
			end = min(len(line1), diff_index + 20)
			snippet1 = line1[start:end]
			snippet2 = line2[start:end]
			_LAST_TEXT_DIFF = "'...{}' != 'n{}...'".format(snippet1, snippet2)
		else:
			_LAST_TEXT_DIFF = "{}\n{}\n{}".format(line1, line2, marker)
		return True
	return False

def typecheck(value, objtype, required=False, name=''):
	if value in (None,'') and required:
		raise TypeError('Required argument is None')
	elif value is not None and not isinstance(value, objtype):
		raise TypeError('Argument is %s - expected %s' % (type(value), objtype))

def typecheck_many(args):
	for x in args:
		typecheck(*x)

def typecheck2(
	    value, objtype,
	    ignore_none = False,
	    check_first_child = False,
		callback = None # type: Callable
	):
	if check_first_child:
		if value:
			value = value[0]
		else:
			return

	errors = []
	if value is None and not ignore_none:
		errors.append('Required argument is None')
	elif value is not None and not isinstance(value, objtype):
		errors.append('Argument is %s - expected %s' % (type(value), objtype))

	if errors:
		errormessage = ', '.join(errors)
		if callback:
			callback(errormessage)
		else:
			raise TypeError(errormessage)

if __name__=='__main__':
	typecheck2([1,2,3], list)
	typecheck2([1,2,3], int, check_first_child=True)
	def foo(x):
		print('Got error:', x)
	typecheck2([1,2,3], int, callback=foo)
	typecheck2([1,2,3], int)

def address(obj, address_only=True):
	"""Return object address as a string: ``'<classname @ address>'``"""
	if address_only:
		return hex(id(obj)).upper().replace('X', 'x')
	return "<%s @ %s>" % (obj.__class__.__name__,
		                  hex(id(obj)).upper().replace('X', 'x'))

def resolve_pyc(filepath):
	if _sys.version_info.major==3:
		if '.pyc' in filepath:
			raise RuntimeError('Well, THERE you are')
		## Not tested
		#filepath = filepath.replace('\\', '/')\
		#	               .replace('/__pycache__/', '')\
		#	               .split('.cpython-3')[0]+'.py'
	else:
		filepath = filepath.replace('.pyc', '.py').replace('.PYC', '.PY')
	return filepath

def print_sys_argv(indent=10):
	"""Formats _sys.argvs so that each argument is on a new line"""
	text = []
	args = _sys.argv[1:]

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
	print('python %s%s%s' % (_sys.argv[0], prefix, prefix.join(text)))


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

def print_sys_argv(indent=10):
	"""Formats _sys.argvs so that each argument is on a new line"""
	text = []
	args = _sys.argv[1:]

	if len(args)>1:
		y = 0
		for x in args:
			if y>len(args)-1:
				break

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
	print('python %s%s%s' % (_sys.argv[0], prefix, prefix.join(text)))


def compare_dicts(a, b, prefix='', raise_on_error=False,
				  ignore_missing_1=False, ignore_missing_2=False):
	"""
    ::

          >>> compare_dicts(
                  {'a': 1, 'b': {'foo': 'bar'}},
                  {'a': 2, 'b': {'foo': 'barf'}},
                  prefix = 'dict'
          )

          - Mismatch:   dict.a:
          -   Expected: 1
          -   Got:      2

          - Mismatch:   dict.b.foo:
          -   Expected: bar
          -   Got:      barf

	"""
	def report_error(key, expect, result, errors=None, raise_on_errors=True):
		print ('\n* Mismatch:   %s:'
			   '\n*   Expected: %s'
			   '\n*   Got:      %s' % (key, expect, result))
		if raise_on_errors:
			raise AssertionError(key)
		else:
			if errors is not None:
				errors.append([key, expect, result])
			else:
				print(key)

	def compare_values(a, b, compare_case=True, compare_slashes=True):
		if isinstance(a, basestring):
			return _compare_str(a, b)
		else:
			return a == b

	def compare_textlist(elements, result):
		# Should use a regex for this, but I have enough roblems aready
		wrongs = []
		for chunk in elements:
			if not _compare_str(chunk, result):
				wrongs.append(chunk)
			#if '*' in chunk:
			#	if not _fnmatch(result, '*'+chunk+'*'):
			#		wrongs.append(chunk)
			#elif chunk not in result:
			#	wrongs.append(chunk)
		return wrongs

	def _compare_str(token, full_text):
		result = None
		if '|' in token:
			result = any([_compare_str(x, full_text) for x in token.split('|')])
		elif '*' in token:
			result = _fnmatch(full_text, '*'+token+'*')
		elif '!' in token:
			result = token.replace('!', '/') in full_text.replace('\\', '/')
		else:
			result = token == full_text
		return result

	def do_compare(a, b, errors, prefix, raise_on_error, ignore_missing_1, ignore_missing_2):
		for k in sorted(a.keys()):
			if k not in b:
				print("Missing expected key '%s' in second dict (1)" % k)
				report_error(prefix+'.'+k, a[k], None, errors, raise_on_error)
			elif isinstance(a[k], dict):
				compare_dicts(a[k], b[k], prefix=prefix+'.'+k)
			else:
				##if isinstance(a[k], basestring):
				##	a[k] = a[k].replace('  ',' ') # Couldn't get rid of an extra space in Arnold cmdline
				##	b[k] = b[k].replace('  ',' ')

				if k not in a and ignore_missing_1:
					continue
				elif k not in a:
					raise KeyError("Missing expected key '%s' in first dict" % k)

				if k not in b and ignore_missing_2:
					continue
				elif k not in b:
					print("Missing expected key '%s' in second dict (2)" % k)
					report_error(prefix+'.'+k, a[k], None, errors, raise_on_error)
				elif not compare_values(a[k], b[k]):
					##if k not in ('PYTHONPATH','QSHOT_VERSION','MAYA_PLUGIN_PATH_REFACTOR','MAYA_PLUG_IN_PATH'):
					report_error(prefix+'.'+k, a[k], b[k], errors, raise_on_error)

	errors = []
	do_compare(a, b, errors, prefix, raise_on_error, ignore_missing_1, ignore_missing_2)
	return errors

def stupid_unicode_printer(text):
	text2 = []
	for x in list(text):
		try:
			x2 = x.decode('utf8', 'ignore') or '$'
		except:
			x2 = '#'
		text2.append(x2)
	return ''.join(text2)


class Coverage(object):
	def __init__(self, output_dir=''):
		self.output_dir = output_dir
		self.coverer = None

	def __enter__(self):
		import coverage
		self.coverer = coverage.coverage()
		self.coverer.start()
		print('RUNNING WITH COVERAGE')

	def __exit__(self, *args):
		coverage_end(self.coverer, self.output_dir)


def coverage_end(coverer, output_dir):
	import os
	import coverage
	if not isinstance(coverer, coverage.control.Coverage):
		raise TypeError('Expected `coverer` to be an instance of `coverage.control.Coverage`')
	import os
	if not os.path.exists(output_dir):
		os.makedirs(output_dir)

	coverer.stop()
	print('Writing coverage to ' + os.path.normpath(output_dir))
	coverer.html_report(directory=output_dir)
	os.startfile(output_dir + '/index.html')
	print('Coverage done')


def black_print(data, single_quotes=True):
	print(black_format(data, single_quotes))

def black_format(data, single_quotes=True):
	try:
		from black import format_str, FileMode
		text =  format_str(str(data), mode=FileMode(magic_trailing_comma=False))
	except:
		import pprint
		text = pprint.pformat(data)

	if single_quotes:
		text = text.replace('"', "'")
	return text

def locals_to_dict(values, exclude=None, merge_kwargs=True):
	if isinstance(exclude, str):
		exclude = [exclude]
	elif exclude is None:
		exclude = []
	exclude.extend(['self', '__class__'])
	dct = {
		k: v for
		k, v in values.items()
		if k not in exclude
	}
	if 'kwargs' in dct and merge_kwargs:
		dct.update(dct.pop('kwargs'))
	return dct

_memo = object()
def dot_dict(key, data, default=_memo):
	value = novalue = object()
	if '.' in key:
		splat = key.split('.')
		value = data[splat.pop(0)]
		while splat:
			value = value[splat.pop(0)]

	elif key in data:
		value = data[key]
	if value is novalue:
		if default is not _memo:
			return default
		else:
			raise KeyError(key)
	return value


_memo = object()
def dot_dict(key, data, default=_memo):
	value = novalue = object()
	if '.' in key:
		splat = key.split('.')
		value = data[splat.pop(0)]
		while splat:
			value = value[splat.pop(0)]

	elif key in data:
		value = data[key]
	if value is novalue:
		if default is not _memo:
			return default
		else:
			raise KeyError(key)
	return value


_memo = object()
def dot_dict(key, data, default=_memo):
	value = novalue = object()
	if '.' in key:
		splat = key.split('.')
		value = data[splat.pop(0)]
		while splat:
			value = value[splat.pop(0)]

	elif key in data:
		value = data[key]
	if value is novalue:
		if default is not _memo:
			return default
		else:
			raise KeyError(key)
	return value


_memo = object()
def dot_dict(key, data, default=_memo):
	value = novalue = object()
	if '.' in key:
		splat = key.split('.')
		value = data[splat.pop(0)]
		while splat:
			value = value[splat.pop(0)]

	elif key in data:
		value = data[key]
	if value is novalue:
		if default is not _memo:
			return default
		else:
			raise KeyError(key)
	return value


#"""
#list_callable() can be quite useful for populating ``__all``, so that we
#don't have to make sure that we remember to include all new none-private functions.
#See how much time we save here? Make sure you use that time for something valuable!
#"""
#try:
#	__all__ = sorted([x[0] for x in list_callable(__file__)])
#except exception as err:
#	print('Swallowed error: ' + err) # fails in houdini

if __name__=='__main__':
	compare_dicts({'a': 1, 'b': {'foo': 'bar'}}, {'a': 2, 'b': {'foo': 'barf'}}, prefix='dict')

