# -*- coding: utf-8-*-

from __future__ import print_function
import sys as _sys
import os

import init
init.add_to_syspath()

from qshot import Path

_CONVERT_PROTECTED = [__file__,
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
# repair
# c:\qvisten_pipeline\qshot-dev\qshot\sql\events.py
import libfuturize.fixes.fix_print_with_import

LF = '\n'
CRLF = '\r\n'
CR = '\r'


def get_pycs():
	"""
	Find all py files that have a corresponding pyc file. This lets us
	limit what iles are converted to exactly the files that are needed to run
	a certain script
	"""
	from qshot import Path, PACKAGE_ROOT
	pycs = Path(PACKAGE_ROOT).walk(pattern='*.pyc', dirs=False)
	files = []
	for f in pycs:
		files.append(f.replace('.pyc','.py').str)
	return files


def convert_py23(files, fixers=''):
	import os
	for f in files:
		if f.lower() not in _CONVERT_PROTECTED:
			# C:\Python27\Lib\site-packages\libfuturize\main.py

			# "Each FIX specifies a transformation; default: all.\nEither use '-f
			# division -f metaclass' etc. or use the fully-qualified module name: '-f
			# lib2to3.fixes.fix_types -f libfuturize.fixes.fix_unicode_keep_u'
			#fixes = ''.join([ ' -f %s '%x for x in (#'libfuturize.fixes.fix_raise',
			#                                        #'lib2to3.fixes.fix_except',
			#                                        #'lib2to3.fixes.fix_raise',
			#                                        'libfuturize.fixes.fix_print_with_import',
			#                                        #'libfuturize.fixes.fix_basestring')]
			#                                        )])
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
				FUCK1 = fo.newlines
				if line.endswith(CRLF):
					newlines1 = CRLF # fo.newlines
				elif line.endswith(CR):
					newlines1 = CR # fo.newlines
				elif line.endswith(LF):
					newlines1 = CRLF # fo.newlines

			libmodernize.main.main(args)

			fixlines = False
			with open(f, 'U') as fo:
				line = fo.read()
				FUCK2 = fo.newlines
				if line.endswith(CRLF):
					newlines2 = CRLF
				elif line.endswith(CR):
					newlines2 = CR # fo.newlines
				elif line.endswith(LF):
					newlines2 = CRLF # fo.newlines

		if FUCK1 != FUCK2:
			with open(f, 'r') as fo:
				text = fo.read()
			with open(f, 'wb') as fo:
				if FUCK1==('\n', '\r\n'):
					FUCK1 = '\r'
				if FUCK1 is None:
					FUCK1 = FUCK2
				fo.write(text.replace(FUCK2, FUCK1))


if __name__=='__main__':
	files = r"""C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\logview\logview\tooltipscratch.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\logview\logview\window.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\logview\logview\_trash\logview-orig.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\qdebug\examples\helpers_simple_traceback.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\qdebug\tests\test_qdebug.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\qpath\qpath\_scandir\scandir.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\qpath\tests\test_qshot_qpath.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\qtemplates\docs\source\build.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\qtemplates\docs\source\generate_modules_gpl.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\qtemplates\qtemplates\resolve.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\qtemplates\qtemplates\resolve_project.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\qtemplates\qtemplates\version.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\qtemplates\qtemplates\_test_resolve.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\qtemplates\tests\test_resolve.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\qpy.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\qstart_command.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\scripts\copy_usersetup_to_qube_userprofile.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\scripts\git_check_status.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\studio\environment\config\debug.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\studio\environment\config\packages.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\studio\environment\mayapaths.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\studio\environment\pythonpath.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\studio\environment\temp_env.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\studio\environment\_logging.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\studio\qscripts_config.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\studio\render_settings\render_settings.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\studio\save_env.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\tests\test_qscripts_usersetup.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\tests\test_save_load_env.py
C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\packages\studio\update_seqs.py""".split('\n')
	convert_py23(files, 'libfuturize.fixes.fix_print_with_import')
