"""
Print statements are mostly eaqsy to fix - with a few caveats

Unfortunately, we have all gotten used to writing `print('foo')`, thinking we're
writing nice py3 code. The problem with this is that UNLESS the code contains the line ::

   from __future__ import print_function

...the fixers will think you're trying to print a tuple, and therefore convert ::

   print('foo)

into ::

   print (('foo',))

The functions in this script help us find
 * py files containing `print('xxx')` but with no `print_statement`.
 * py files containing a mix of old an new style prints
 * py files that only have old style prints - these are the easiest to convert
"""
from __future__ import print_function
import os, sys

if __name__=='__main__':
	from helpers import add_to_syspath
	add_to_syspath()

import qshot
from qshot import Path
from fnmatch import fnmatch

ROOT = r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev' # qshot.PACKAGE_ROOT
IGNORE = ['Deadline', 'sqlalchemy', '/trash', '/_trash', 'pymysql', 
		  ' - copy', 'spyderlib-py26', 'rollbar', 
		  'vlc.py', 'qsix.py', '/py3/']


def _ignore_file(f):
	if f.ext2 not in ('py', 'pyw'):
		return True
	if any([x in f for x in IGNORE]):
		#print('ignore', f)
		return True
	return False

def _has_prfunc(text):
	return any([fnmatch(line, '*from __future__ import*print_function*')
				for line in text.split('\n')])

def has_brackets_and_spaces(files):
	"""
	Find files that do not have future import AND contain prints with and without spaces.
	These files need to be fixed manually
	"""
	result = []
	for f in files:
		if _ignore_file(f):
			continue
		
		text = f.read()
		if not _has_prfunc(text):
			both = [False, False]
			for line in f.lines():
				if line.strip().startswith('#'):
					continue
				if not line.strip().startswith('#'):
					if 'print ' in line:
						both[0] = True
					elif 'print(' in line or 'print (' in line:
						both[1] = True
				if both==[True, True]:
					print('has_brackets_and_spaces: ' + f.bslash)
					result.append(f.fslash)
					break
	return result


def no_future(files, fix=False):
	"""
	Find files where prints are correctly formatted BUT the future import
	is missing.

	We cannot run any fixers on these, as they will think every
	print is a tuple and insert extra brackets with a comma everywhere.

	For example:::

	  what = 'world'
	  print('Hello', what)

	is converted to ::

	  print(('Hello', what))

	which prints like this: ::

	  "Hello", "world"


	If ``fix`` is True, we simply add the import future statement here. Note that
	this is a bit hacky, and will need to be checked carefully before
	committing.
	"""
	result = []
	for f in [f for f in files if f.ext2 in ('py', 'pyw')]:
		tokens = f.splitall()
		if any([x in tokens for x in IGNORE]):
			continue
		text = f.read()
		if not _has_prfunc(text):
			for line in f.lines():
				if line.strip().startswith('#'):
					continue
				if 'print(' in line:
					if fix:
						if not add_future(f):
							result.append(f.fslash)
					else:
						print('no_future: ' + f.bslash)
						result.append(f.fslash)
					break
	return result

def add_future(f):
	lines = f.lines()

	if 'coding: utf-8' in lines[0] \
	   and not any([lines[1].startswith(x) for x in ('#', '"""', "'''")]):
		lines.insert(1, 'from __future__ import print_function\n')
		lines.insert(2, '')
		try:
			f.write_lines(lines)
		except Exception as err:
			print(repr(err))
		return True

	if not any([lines[0].startswith(x) for x in ('#', '"""', "'''")]):
		lines.insert(0, 'from __future__ import print_function\n')
		lines.insert(1, '')
		f.write_lines(lines)
		return True
	else:
		print('---------------------------\n' + f.bslash + '\n' + '\n'.join(lines[:4]))



def missing_prfunc_has_spaces(files):
	result = []
	for f in files:
		if f.endswith('.py'):
			tokens = f.splitall()
			if any([x in tokens for x in IGNORE]):
				continue
			text = f.read()
			if not _has_prfunc(text):
				for line in f.lines():
					if not line.strip().startswith('#') and ('print ' in line):# or 'print ' in line):
						print(f.bslash)
						result.append(f.fslash)
						break
	return result




if __name__=='__main__':
	files = [f for f in Path(ROOT).walk(pattern=['*.py'], dirs=False)]
	
	files_brackets_and_spaces = has_brackets_and_spaces(files)
	files2 = [f for f in files if f not in files_brackets_and_spaces]

	files_brackets_missing_future = no_future(files2, fix=True)
	files3 = [f for f in files2 if f not in files_brackets_and_spaces]

	# Find remaining files that ought to safe to fix automatically
	files_w_spaces = missing_prfunc_has_spaces(files3)

	# Run the standard fixer
	from convert import convert_py23
	convert_py23(files_w_spaces, 'libfuturize.fixes.fix_print_with_import')
