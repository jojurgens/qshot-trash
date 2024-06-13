# -*- coding: utf-8-*-

from __future__ import print_function

import sys as _sys
import os
import shlex
import lib2to3.refactor
import libmodernize.main

import helpers
from qshot.lib.qdebug.qsix import basestring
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
	'xgen_manager'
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
		lines_before = []
		with open(f, 'U') as fo:
			line = fo.read()
			lines_before = fo.newlines or []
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
				if lines_after==('\n', '\r\n'):
					lines_after = '\r'
				if lines_before is None:
					lines_before = lines_after
				fo.write(text.replace(lines_after or '', lines_before or ''))

		if errors:
			print('Finished with errors')
			for f, err in errors:
				print('\n%s\n%s' % (f, err))
"""
1 < None
sorte (1,2,3, None)

# py3
[x for x in iter({'a': 1, 'b': 2})]
['a', 'b']
[x for x in iter({'a': 1, 'b': 2}.items())]
[('a', 1), ('b', 2)]

# py2
[x for x in {'a': 1, 'b': 2}.iteritems()]
[('a', 1), ('b', 2)]

"""
if __name__=='__main__':
	import qshot
	ROOT = r'C:\qvisten_pipeline\qcache'
	files = [f for f in Path(ROOT).walk(pattern=['*.py'], dirs=False)]
	#libmodernize.fixes.fix_import
	# fixme: getcwd vs getcwdu?
	from six import iteritems

	FIXERS = [

##			'qfixers.fix_long',
##			'qfixers.fix_unicode',
##			'qfixers.fix_basestring',
##			'qfixers.fix_reload',

##			'libfuturize.fixes.fix_raise',
##			'lib2to3.fixes.fix_except',
##			'lib2to3.fixes.fix_has_key',
##			'qfixers.fix_map',
##			'qfixers.fix_range',
##			'qfixers.fix_xrange',

##			'libmodernize.fixes.fix_next',
##			'libmodernize.fixes.fix_metaclass',
##			'libmodernize.fixes.fix_itertools_imports_six',
##			'libmodernize.fixes.fix_itertools_six',
##
            #
			#'qfixers.fix_raw_input',
##			'libmodernize.fixes.fix_dict_six'

			# DANGER ZONE:
			#'qfixers.fix_import',
##			'libmodernize.fixes.fix_import'
##			'qfixers.fix_classic_division',
##			'libmodernize.fixes.fix_classic_division',

##
##			'lib2to3.fixes.fix_numliterals',
##
##
##			'lib2to3.fixes.fix_apply',
##			#'lib2to3.fixes.fix_except',
##			'lib2to3.fixes.fix_exec',
##			'lib2to3.fixes.fix_execfile',
##			'lib2to3.fixes.fix_exitfunc',
##			'lib2to3.fixes.fix_funcattrs',
##
##			'lib2to3.fixes.fix_idioms',
######			#'lib2to3.fixes.fix_long',
##			'lib2to3.fixes.fix_methodattrs',
##			'lib2to3.fixes.fix_ne',
##			'lib2to3.fixes.fix_operator',
			'lib2to3.fixes.fix_paren', # !no
##			'lib2to3.fixes.fix_reduce',
##			'lib2to3.fixes.fix_renames',
##			'lib2to3.fixes.fix_repr',
####			#'lib2to3.fixes.fix_set_literal', #no!
##			'lib2to3.fixes.fix_standarderror',
##			'lib2to3.fixes.fix_sys_exc',
##			'lib2to3.fixes.fix_throw',
##			'lib2to3.fixes.fix_tuple_params',
##			'lib2to3.fixes.fix_types',


##			#'lib2to3.fixes.fix_ws_comma', no!
##			'lib2to3.fixes.fix_xreadlines',
##			#'libmodernize.fixes.fix_basestring',
##			#'libmodernize.fixes.fix_dict_six',
##			'libmodernize.fixes.fix_file',
##			'libmodernize.fixes.fix_filter',
##			#libmodernize.fixes.fix_import',
##			#libmodernize.fixes.fix_imports_six',
##			'libmodernize.fixes.fix_input_six',
##			#libmodernize.fixes.fix_int_long_tuple',
##			#libmodernize.fixes.fix_map',
##			#libmodernize.fixes.fix_print',
##			'libmodernize.fixes.fix_raise',
##			'libmodernize.fixes.fix_raise_six',
##			'libmodernize.fixes.fix_unichr',
##			#'libmodernize.fixes.fix_unicode_type',
####			'libmodernize.fixes.fix_urllib_six',
####			'libmodernize.fixes.fix_xrange_six',
######			'libmodernize.fixes.fix_zip',


	]
	import sys
	sys.exc_info()
	# C:\Python27\Lib\site-packages\libfuturize\fixes\fix_order___future__imports.py
	convert_py23(files, FIXERS)

# stupid: x in dict, sorted, list,extend(dict.values)
# MyClass.values()
# join
# list + dict.keys()
# list.extend(dict.keys())
