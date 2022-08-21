from __future__ import print_function
import os, sys
from copy import deepcopy
import UserList
import pprint

THUMBNAILS = True

here = os.path.dirname(__file__)

from qshot.qt import QtCore, QtGui
Qt = QtCore.Qt
_QBrush = QtGui.QBrush
_QColor = QtGui.QColor
#_QVariant = QtCore.QVariant
_QFont = QtGui.QFont
_QModelIndex = QtCore.QModelIndex
_QSize = QtCore.QSize
##_QVariant_0 = _QVariant(0)
##_QVariant_1 = _QVariant(1)


qtColors = {
    'darkBlue': QtCore.Qt.darkBlue,
    'darkCyan': QtCore.Qt.darkCyan,
    'darkGray': QtCore.Qt.darkGray,
    'darkGreen': QtCore.Qt.darkGreen,
    'darkMagenta': QtCore.Qt.darkMagenta,
    'darkRed': QtCore.Qt.darkRed,
    'darkYellow': QtCore.Qt.darkYellow,
    'gray': QtCore.Qt.gray,
    'green': QtCore.Qt.green,
    'lightGray': QtCore.Qt.lightGray,
    'magenta': QtCore.Qt.magenta,
    'red': QtCore.Qt.red,
    'transparent': QtCore.Qt.transparent,
    'white': QtCore.Qt.white,
    'yellow': QtCore.Qt.yellow,
}
'''Dict of default Qt colors.'''

colors = {
    'dark_treeRow_dark': _QBrush(_QColor(56,56,56)),
    'dark_treeRow_light':_QBrush(_QColor(42,42,42))
}


### This is only needed for Python v2 but is harmless for Python v3.
##try:
##	import sip
##	sip.setapi('QVariant', 2)
##except:
##	pass


from . import window2 as qtlib_window

def refresh():
	pass


MAYA = 'maya' in sys.executable
TEXTKEY = 'value'

dictKeys = {
    'rowNum': 'rownum',
    'colNum': 'colnum',
    'groupKey': 'key'
}
GROUP_KEY = 'key' # decrepate
COLNUM = 'colnum' # ?
ROWNUM = 'rownum' # ?
RAISE_ON = { # to defaults
             'missing_column': True
}

DEV = ('jo' in os.environ['USERNAME'] or 'jo' in os.environ['USERNAME'])

def dark_scheme():
	if 'maya' in sys.executable.lower():
		dark = True
	else:
		try:
			dark = QtGui.QApplication.instance().dark # this doesmnt work, damnit!
		except:
			dark = False
	return dark


class ColumnError(Exception):
	pass
class DataError(Exception):
	pass
class ModelError(Exception):
	pass
class ViewError(Exception):
	pass
class GuiError(Exception):
	pass


def log(level, *text):
	for tex in text:
		print(tex, end=' ')
	print()
