# -*- coding: utf-8-*-

from __future__ import print_function

import sys as _sys
import os
import shlex
import lib2to3.refactor
import libmodernize.main

import helpers
helpers.add_to_syspath()

from qshot import Path

# patch problematic function, as suggested by @mfripp
def doober(x):
	return x
lib2to3.refactor._to_system_newlines = doober

LF = '\n'
CRLF = '\r\n'
CR = '\r'

IGNORE = [
	'/Deadline/',
	'external/spyderlib-py26/',
	'external/yaml/',
	'external/sqlalchemy/',
	'/work!/',
	'qsix.py',
	'vlc.py',
	'_all.py',
	'pyside2_patcher.py'
	]

def convert_py23(files, fixers=''):
	import os
	errors = []
	for i, f in enumerate(files):
		if any([x in f.fslash for x in IGNORE]):
			print('%i of %i: %s\nSkipping' % (i+1, len(files), f.bslash))
			continue

		print('-' * 100 + '\n%i of %i: %s' % (i+1, len(files), f.bslash))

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
		if fixers==['libmodernize.fixes.fix_classic_division'] \
		   and ('# division safe' in lines_before or '# division unsafe' in lines_before):
			lines_before
			continue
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
	import qshot
	ROOT = r'C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\qshot-dev'
	files = [f for f in Path(ROOT).walk(pattern=['*.py'], dirs=False)]

	import libfuturize.fixes.fix_raise
	import libmodernize.fixes.fix_dict_six

	FIXERS = [
			#'libfuturize.fixes.fix_raise',
			#'lib2to3.fixes.fix_except',

			#'qfixers.fix_long',
			#'qfixers.fix_unicode',
			#'qfixers.fix_basestring',

			#'qfixers.fix_map',
			#'qfixers.fix_range',
			#'qfixers.fix_reload',

			# DANGER ZONE:
			#'libmodernize.fixes.fix_import'
			#'qfixers.fix_classic_division'
			'libmodernize.fixes.fix_dict_six'


	]
	# C:\Python27\Lib\site-packages\libfuturize\fixes\fix_order___future__imports.py
	convert_py23(files, FIXERS)

# stupid: x in dict, sorted, list,extend(dict.values)
# MyClass.values()
# join
# list + dict.keys()
# list.extend(dict.keys())
