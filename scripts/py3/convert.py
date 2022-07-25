# -*- coding: utf-8-*-

from __future__ import print_function
import sys as _sys
import os

import init
init.add_to_syspath()

from qshot import Path

_CONVERT_PROTECTED = [__file__,
					  r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\qsix.py',
                      r'c:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev\qshot\api\_all.py']

# to access function to patch
import lib2to3.refactor
# actual main
import libmodernize.main
# convert str to list of args, not mandatory
import shlex
# patch problematic function, as suggested by @mfripp
def doober(x):
	return x
lib2to3.refactor._to_system_newlines = doober
#args = shlex.split("-w -n src")  # prepare args
#libmodernize.main.main(args)  # pass args to main, equivalent of running cmdline tool
import lib2to3.fixes
import libfuturize.fixes.fix_print_with_import
from future.utils import raise_
LF = '\n'
CRLF = '\r\n'
CR = '\r'

IGNORE = [
	'/Deadline/',
	'external/spyderlib-py26/',
	'external/yaml/',
	'external/yaml/',
	'external/sqlalchemy/',
	'/work!/',
	]

def convert_py23(files, fixers=''):
	import os
	errors = []
	for i, f in enumerate(files):
		if any([x in f.fslash for x in IGNORE]):
			print('%i of %i: %s\nSkipping' % (i+1, len(files), f.bslash))
			continue

		print('-' * 100 + '\n%i of %i: %s' % (i+1, len(files), f.bslash))
		if f.bslash.lower() not in _CONVERT_PROTECTED:
			if isinstance(fixers, basestring):
				fixers = [fixers]
			fixers_str = ''.join([ ' -f %s '%x for x in fixers])
			command = (' --no-diffs'
					   ' --nobackups'
					   ' {fixers_str} -w "{f}"').format(**locals())
			args = shlex.split(command)
			print(command)
			print(args)

			with open(f, 'U') as fo:
				line = fo.read()
				lines_before = fo.newlines
				if line.endswith(CRLF):
					newlines1 = CRLF # fo.newlines
				elif line.endswith(CR):
					newlines1 = CR # fo.newlines
				elif line.endswith(LF):
					newlines1 = CRLF # fo.newlines

			try:
				libmodernize.main.main(args)
			except Exception as err:
				libmodernize.main.main(args)
				errors.append((f, repr(err)))
				continue

			fixlines = False
			with open(f, 'U') as fo:
				line = fo.read()
				lines_after = fo.newlines
				if line.endswith(CRLF):
					newlines2 = CRLF
				elif line.endswith(CR):
					newlines2 = CR # fo.newlines
				elif line.endswith(LF):
					newlines2 = CRLF # fo.newlines

		if lines_before != lines_after:
			with open(f, 'r') as fo:
				text = fo.read()
			with open(f, 'wb') as fo:
				if lines_before==('\n', '\r\n'):
					lines_before = '\r'
				if lines_before is None:
					lines_before = lines_after
				fo.write(text.replace(lines_after, lines_before))

		if errors:
			print('Finished with errors')
			for f, err in errors:
				print('\n%s\n%s' % (f, err))


if __name__=='__main__':
	ROOT = r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev' # qshot.PACKAGE_ROOT
	files = [f for f in Path(ROOT).walk(pattern=['*.py'], dirs=False)]
	import libfuturize.fixes.fix_raise
	import lib2to3.fixes

	FIXERS = [
			#'libfuturize.fixes.fix_raise',
			#'lib2to3.fixes.fix_except',


			'qfixers.fix_long',
			'qfixers.fix_unicode',
			'qfixers.fix_basestring'

			#                                        #'lib2to3.fixes.fix_raise',
			#                                        'libfuturize.fixes.fix_print_with_import',
			#                                        #'libfuturize.fixes.fix_basestring')]
			#                                        )])

	]
	convert_py23(files, FIXERS)