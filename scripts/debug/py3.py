# -*- coding: utf-8-*-

from __future__ import print_function
import sys as _sys
import os

##f = r'c:\qvisten_pipeline\qshot-dev\qshot'
##print(r'"C:\Pythons\Python3\Scripts\2to3.exe" %s -w' % f)
##os.system(r'"C:\Pythons\Python3\Scripts\2to3.exe" %s -w' % f)


from qshot import Path

def get_pycs():
	from qshot import Path, PACKAGE_ROOT
	pycs = Path(PACKAGE_ROOT).walk(pattern='*.pyc', dirs=False)
	files = []
	for f in pycs:
		files.append(f.replace('.pyc','.py').str)

FILES = r"""
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\examples\swagger\app.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\external\colour.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\external\rollbar\cli.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\external\rollbar\__init__.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\packages\qsnap\_debug.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\py3.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\api\sequence.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\apps\export_versions_to_mov\cmd_update_qshot.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\config\tasks\step_status_config.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\config\tasks\__init__.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\programs\qube\arnold_info.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\programs\qube\scripts\set_rendertask_status_test.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\programs\qube\scripts\the_new_julija.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\projects\kardemommeby\fix slate events fail fuck.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\projects\knerten5\import_cameradata_csv.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\projects\wiseguys\export_dailies.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\qt\style\apply_style.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\qt\tank\tk_framework_qtwidgets\view\grouped_list_view\grouped_list_view.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\qt scope thread query test.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\sm\dragonframe\shoot_callback.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\sql\_maintenance\maintenance.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\sql\_maintenance\maintenance_eventlog.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\zmq_client.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\qshot\zmq_server.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\scripts\debug\kill_pyc.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\scripts\debug\strip_comments.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\scripts\kill_database_connections.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\scripts\maintenance\_init.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\scripts\write_qshot_projects.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\tests\test_qpath.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\tests\test_qpath2.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\tests\test_qpath_both.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\tests\_trash\qthread_scoped_query_crashtest - Copy.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\tests\_trash\version_scan_folders.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\work\deprecated\msproject\ms_project_sync\app_base.py
C:\qvisten_pipeline\qshot_deploy-dev\qshot-dev\_qshot_projects.py
""".strip().split('\n')

_CONVERT_PROTECTED = [__file__,
                      r'c:\qvisten_pipe2line\qshot-dev\qshot\api\_all.py']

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

def convert_py23(files):
	import os
	for f in files:
		if f.lower() not in _CONVERT_PROTECTED:
			# C:\Python27\Lib\site-packages\libfuturize\main.py

			# "Each FIX specifies a transformation; default: all.\nEither use '-f
			# division -f metaclass' etc. or use the fully-qualified module name: '-f
			# lib2to3.fixes.fix_types -f libfuturize.fixes.fix_unicode_keep_u'
			fixes = ''.join([ ' -f %s '%x for x in (#'libfuturize.fixes.fix_raise',
			                                        #'lib2to3.fixes.fix_except',
			                                        #'lib2to3.fixes.fix_raise',
			                                        'libfuturize.fixes.fix_print_with_import',
			                                        #'libfuturize.fixes.fix_basestring')]
			                                        )])
##			#os.system(r'"C:\Python27\Scripts\futurize.exe"'
			command = (' --no-diffs'
			          ' --nobackups'
			          ' {fixes} -w "{f}"').format(**locals())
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


				#text = fo.read()
				#if CRLF in text:
				#	oldbreak = CRLF
				#elif LF in text:
				#	oldbreak = LF
				#elif CR in text:
				#	oldbreak = CR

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
				fo.write(text.replace(FUCK2, FUCK1))


if __name__=='__main__':
	convert_py23(FILES)


if 0:
	text = """
	import qshot
	qshot.balle
	qshot_bolla_kuken
	from qshot import balle
	qshot/balle
	'qshot'
	"""

	def replace_qshot(text):
		replacements = {
			'qshot':'qshot3',
			'_qshot_bootstrap': '_qshot3_bootstrap',
			'_init_qt': '_init_qt3',
			'qconfig':'qconfig3'
		}

		def replace(match):
			return replacements[match.group(0)]

		# notice that the 'this' in 'thistle' is not matched
		replaced =  re.sub('|'.join(r'\b%s\b' % re.escape(s) for s in replacements),
			               replace, text)
		return replaced

	def write(path, text):
		pass


	old_newlines = f.newlines

	def main(SOURCEDIR, DESTDIR):
		dirs = [
			Path(SOURCEDIR, 'qconfig'),
			Path(SOURCEDIR, 'qshot'),
			Path(SOURCEDIR, 'external/logview'),
			Path(SOURCEDIR, 'scripts'),
			Path(SOURCEDIR, 'tests')
		]

		for sourcedir in dirs:
			for f in sourcedir.walk():
				if f.ext not in ('.py', '.pyw'):
					continue
				if 'trash' in f:
					continue

				basepath = f.fslash.split(SOURCEDIR+'/')[1]
				dest_base = basepath.replace('qshot/', 'qshot3/')\
					                .replace('qconfig/', 'qconfig3/')
				dest = Path(DESTDIR, dest_base)

				with open(f, 'rU') as ff:
					text = ff.read()
					newlines = ff.newlines
				if text:
					text2 = replace_qshot(text)
					dest.write(text2, linesep=newlines)
				else:
					dest.write('')
				print(dest)

		model = Path(DESTDIR, "qshot3/sql/model.py")
		model.write(model.read().replace('qshot3   ', 'qshot    '))

	if __name__=='__main__':
		main(r'C:/qvisten_pipeline/qshot-dev',
			 r'C:/qvisten_pipeline/qshot3')