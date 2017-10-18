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