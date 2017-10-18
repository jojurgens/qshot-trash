# -*- coding: utf-8-*-

from __future__ import print_function
import sys as _sys
import os

##f = r'c:\qvisten_pipeline\qshot-dev\qshot'
##print(r'"C:\Pythons\Python3\Scripts\2to3.exe" %s -w' % f)
##os.system(r'"C:\Pythons\Python3\Scripts\2to3.exe" %s -w' % f)


from qshot import Path

def get_pycs():
	from qshot import Path, ROOT_PACKAGE
	pycs = Path(ROOT_PACKAGE).walk(pattern='*.pyc', dirs=False)
	files = []
	for f in pycs:
		files.append(f.replace('.pyc','.py').str)

_CONVERT_PY23 = [r'C:\qvisten_pipeline\qshot-dev\database_config.py',
        r'C:\qvisten_pipeline\qshot-dev\qconfig\environment\environment.py',
        r'C:\qvisten_pipeline\qshot-dev\qconfig\environment\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qconfig\naming.py',
        r'C:\qvisten_pipeline\qshot-dev\qconfig\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\activity.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\asset.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\cache.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\config2.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\db.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\entitylist.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\entitylist_base.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\find.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\gallery.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\movie.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\note.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\playlist.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\project.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\publish.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\query.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\query_condition.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\query_debug.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\query_helpers.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\requests.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\retire.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\scratch.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\sequence.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\shot.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\shotgroup.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\take.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\task.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\user.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\version.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\_all.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\_base.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\api\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\config\site\default\default_projects.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\config\site\default\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\config\site\qvisten\default_projects.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\config\site\qvisten\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\config\site\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\config\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\configg\step_status_config.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\configg\step_status_config_2017.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\configg\step_status_config_elias.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\configg\step_status_config_knerten4.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\configg\step_status_config_kutoppen.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\configg\step_status_config_ODD.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\configg\step_status_config_olsenbanden_2016.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\configg\step_status_config_test_project.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\configg\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\config_tasks.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\core\application.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\core\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\entities\version\model.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\entities\version\version.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\entities\version\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\entities\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\icons2.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\lib\dicts.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\lib\error_handling.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\lib\helpers.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\lib\qpath\imseq.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\lib\qpath\pathstr.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\lib\qpath\qpath.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\lib\qpath\qpath_junior.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\lib\qpath\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\lib\timedate.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\lib\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\loggers.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\paths.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\programs\dragon\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\programs\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\projectpaths\projectpaths.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\projectpaths\resolve_path.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\projectpaths\util.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\projectpaths\_properties_mixin.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\projectpaths\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\py3.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\reader2.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\reader_new.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\scripts\debug\init.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\base.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\config.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\events.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\events_record.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\helpers.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\model.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\model_sqlite.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\schema.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\session.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\util\introspect.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\util\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\_sqlalchemy_imports.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\sql\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\startup.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\_config\debugging.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\_config\status.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\_config\step.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\_config\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\_timing.py',
        r'C:\qvisten_pipeline\qshot-dev\qshot\__init__.py',
        r'C:\qvisten_pipeline\qshot-dev\tests\_setup_testdata.py',
        r'C:\qvisten_pipeline\qshot-dev\_qshot_bootstrap.py']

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
def convert_py23(files):
	import os
	for f in files:
		if f.lower() not in _CONVERT_PROTECTED:
			# C:\Python27\Lib\site-packages\libfuturize\main.py

			# "Each FIX specifies a transformation; default: all.\nEither use '-f
			# division -f metaclass' etc. or use the fully-qualified module name: '-f
			# lib2to3.fixes.fix_types -f libfuturize.fixes.fix_unicode_keep_u'
			fixes = ''.join([ ' -f %s '%x for x in ('libfuturize.fixes.fix_raise',
			                                        'lib2to3.fixes.fix_except',
			                                        'lib2to3.fixes.fix_raise',
			                                        'libfuturize.fixes.fix_print_with_import',
			                                        'libfuturize.fixes.fix_basestring')])
##			#os.system(r'"C:\Python27\Scripts\futurize.exe"'
			command = (' --no-diffs'
			          ' --nobackups'
			          ' {fixes} -w "{f}"').format(**locals())
			args = shlex.split(command)
			print( command)
			print( args)
			libmodernize.main.main(args)

if __name__=='__main__':
	convert_py23([
	    r'c:\qvisten_pipeline\qshot-dev\qshot\api\activity.py'
	])
##if __name__=='__main__':
##	for f in Path(r'c:\qvisten_pipeline\qshot-dev\qshot').walk('*.pyc'):
##		if f.endswith('.pyc'):
##			f = f[:-1]
##			print('\n'+f)
##			os.system(r'"C:\Pythons\Python3\Scripts\2to3.exe" %s -w' % f)
##	convert_py23(_CONVERT_PY23)


##from PyQt5 import QtGui, QtWidgets
##
##if __name__=='__main__':
##	app = QtWidgets.QApplication([])
##
##
##	def kill_me():
##		raise Exception('oh no')
##
##	button = QtGui.QPushButton('Push Me')
##	button.clicked.connect(kill_me)
##
##
##	button.show()
##	app.exec_()