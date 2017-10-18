# -*- coding: utf-8-*-

from __future__ import print_function
import sys as _sys

print('a',2)
print(('a','b'))

PYTHON2 = _sys.version_info[0] == 2
PYTHON3 = not PYTHON2

# Sorted will fail if mixing string and numbers in Python 3

if PYTHON3:
	string = str
	long_ = int
	int_long = int
	str_int = (str, int)
	numeric_types = (int, float)
else:
	string = basestring
	long_ = long
	int_long = (int, long)
	str_int = (basestring, int, long)
	numeric_types = (int, long, float)
##
####print('-'*100)
####assert isinstance(unicode('a'), string)
####assert isinstance('a', string)
####assert isinstance(long(1), intlong)

##if PYTHON2:
##    # Python 2
##    TEXT_TYPES = (str, unicode)
##    INT_TYPES =PYTHON3.int_long
##else:
##    # Python 3
##    TEXT_TYPES = (str,)
##    INT_TYPES = (int,)
##NUMERIC_TYPES = tuple(list(INT_TYPES) + [float, complex])

def ininstance(value, types):
	if types==int:
		return isinstance(value,PYTHON3.int_long)
	if types==str:
		return isinstance(value, PYTHON3.string)
	return isinstance(value, types)

def text(text):
	return unicode(text)

a = {'a':1, 'b': 2}
a
"""
a = {'a':1, 'b': 2}
for k,v in a.items():
	v

When converting a project to python 3 using 2to3, you can disable this by excluding the dict fixer for more concise output:

$ 2to3 -x dict *
Watch out for iteritems(), iterkeys() https://docs.python.org/2/library/2to3.html#2to3fixer-dict and fix by hand.

"""
def get_oycs():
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

_CONVERT_PY23 = [
    r'c:\qvisten_pipeline\qshot-dev\_qshot_bootstrap.py'
]
_CONVERT_PROTECTED = [__file__,
                      r'c:\qvisten_pipeline\qshot-dev\qshot\api\_all.py']

def convert_py23():
	import os
	for f in _CONVERT_PY23:
		if f.lower() not in _CONVERT_PROTECTED:
			os.system(r'"C:\Pythons\Python3\Scripts\2to3.exe" %s -w' % f)

if __name__=='__main__':
	convert_py23()


##import qshot
##from qshot import Path
##import qshot.api
##
### py3 PROTECT
### c:\qvisten_pipeline\qshot-dev\qshot\lib\dicts.py
### c:\qvisten_pipeline\qshot-dev\qshot\config2\color.py
### c:\qvisten_pipeline\qshot-dev\qshot\icons2.py
### c:\qvisten_pipeline\qshot-dev\qconfig\environment\__init__.py
###c:\qvisten_pipeline\qshot-dev\qconfig\__init__.py
##
##"""
##c:\qvisten_pipeline\qshot-dev\qshot\gui\toolbar3.py
##if hasattr(widget, 'setFocusPolicy') and not isinstance(widget, QtGui.QLineEdit):
##
##self.appx.set_widget_stylesheet
##app,__getatrr dont look up in gui. to much magic
##
##"""
##
##project = qshot.api.find('Project', code='kutoppen')
##print (sys.excecutable)
##sys
### change these for qshot to import
####C:\qvisten_pipeline\qshot-dev\_qshot_bootstrap.py
####C:\qvisten_pipeline\qshot-dev\qshot\__init__.py
####C:\qvisten_pipeline\qshot-dev\qshot\_timing.py
####C:\qvisten_pipeline\qshot-dev\qshot\application.py
####C:\qvisten_pipeline\qshot-dev\qshot\core\__init__.py
####C:\qvisten_pipeline\qshot-dev\qshot\core\application.py
####C:\qvisten_pipeline\qshot-dev\qshot\lib\dicts.py
####C:\qvisten_pipeline\qshot-dev\qshot\lib\helpers.py
####C:\qvisten_pipeline\qshot-dev\qshot\lib\qpath\__init__.py
####C:\qvisten_pipeline\qshot-dev\qshot\lib\qpath\qpath.py
####C:\qvisten_pipeline\qshot-dev\qshot\loggers.py
####C:\qvisten_pipeline\qshot-dev\qshot\qt\QtCore.py
####C:\qvisten_pipeline\qshot-dev\qshot\qt\QtGui.py
####C:\qvisten_pipeline\qshot-dev\qshot\qt\__init__.py
####C:\qvisten_pipeline\qshot-dev\qshot\qt\tank\debug.py
####C:\qvisten_pipeline\qshot-dev\qshot\startup.py
##
##import os
##for f in Path(r'c:\qvisten_pipeline\qshot-dev\qshot').walk('*.py'):
##	os.system(r'"C:\Pythons\Python3\Scripts\2to3.exe" %s -w' % f)
##
##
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