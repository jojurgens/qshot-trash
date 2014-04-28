import os, sys
from copy import deepcopy
import UserList
import pprint

missing_celldata_placeholder = ''#'~<!#@#!>~'





THUMBNAILS = True
#row_margin = 1 # decrepate
#row_minimum_height = 18 # + row_margin
thumbnail_sizes = [
		    ( 64,  36),
		    #( 96,  54),
		    (128,  72),
		    (320, 180),
		    #(512, 288),
		    (720, 405)]
#rowHeight_default = 36

#here = os.path.dirname(__file__)

'''
import sip
API_NAMES = ["QDate", "QDateTime", "QString", "QTextStream", "QTime", "QUrl", "QVariant"]
API_VERSION = 2
for name in API_NAMES:
    sip.setapi(name, API_VERSION)
from qshot.qt.QtCore import *
from qshot.qt.QtGui import *
from qshot.qt.QtSvg import *
from qshot.qt.QtCore import pyqtSignal as Signal
from qshot.qt.QtCore import pyqtSlot as Slot
'''

##
##Qt = QtCore.Qt
##QtGui.QBrush = QtGui.QBrush
##QtGui.QColor = QtGui.QColor
##try:
##	_QVariant = QtCore.QVariant
##except:
##	# QVariant doesnt exist in PySide
##	# This is gonna take a while to fix everywhere. Sigh. I hate QVariant
##	# as much as anyone, but why couldnt they keep backwards compatibility.
##	pass

##QtGui.QFont = QtGui.QFont
##QtCore.QModelIndex = QtCore.QModelIndex
##QtCore.QSize = QtCore.QSize
##_QVariant_0 = _QVariant(0)
##_QVariant_1 = _QVariant(1)

from qshot.qt import QtCore, QtGui, Qt
namedColors = {
    'black': QtCore.Qt.black,
    'darkBlue': QtCore.Qt.darkBlue,
    'darkCyan': QtCore.Qt.darkCyan,
    'darkGray': QtCore.Qt.darkGray,
    'darkGreen': QtCore.Qt.darkGreen,
    'darkMagenta': QtCore.Qt.darkMagenta,
    'darkRed': QtCore.Qt.darkRed,
    'darkYellow': QtCore.Qt.darkYellow,
    'gray': QtCore.Qt.gray,
    'blue': QtCore.Qt.blue,
    'cyan': QtCore.Qt.cyan,
    'green': QtCore.Qt.green,
    'lightGray': QtCore.Qt.lightGray,
    'magenta': QtCore.Qt.magenta,
    'red': QtCore.Qt.red,
    'transparent': QtCore.Qt.transparent,
    'white': QtCore.Qt.white,
    'yellow': QtCore.Qt.yellow,
}

'''Dict of default Qt colors.'''
##colors = {
##    'row_dark': [QtGui.QBrush(QtGui.QColor(255,255,255)), QtGui.QBrush(QtGui.QColor(56,56,56))],
##    'row_light':[QtGui.QBrush(QtGui.QColor(240,240,240)), QtGui.QBrush(QtGui.QColor(42,42,42))],
##    'row_hover':[QtGui.QBrush(QtGui.QColor(255,248,232)), QtGui.QBrush(QtGui.QColor(36,50,87))],
##    'row_selected':[QtGui.QBrush(QtGui.QColor(199,217,255)), None],
##    'text_rgb': [(40,40,40), (240,240,240)],
##    'text': [QtGui.QBrush(QtGui.QColor(40,40,40)), QtGui.QBrush(QtGui.QColor(240,240,1))],
##}
##DARK, LIGHT = 60,54
##colors = {
##    'row_dark': [QtGui.QBrush(QtGui.QColor(255,255,255)), QtGui.QBrush(QtGui.QColor(1,LIGHT,LIGHT))],
##    'row_light':[QtGui.QBrush(QtGui.QColor(240,240,240)), QtGui.QBrush(QtGui.QColor(DARK,DARK,222))],
##    'row_hover':[QtGui.QBrush(QtGui.QColor(255,248,232)), QtGui.QBrush(QtGui.QColor(36,50,87))],
##    'row_selected':[QtGui.QBrush(QtGui.QColor(199,217,255)), None],
##    'text_rgb': [(40,40,40), (240,240,240)],
##    'text': [QtGui.QBrush(QtGui.QColor(40,40,40)), QtGui.QBrush(QtGui.QColor(240,240,1))],
##}

# This is only needed for Python v2 but is harmless for Python v3.
try:
	import sip
	sip.setapi('QVariant', 2)
except:
	pass

def refresh():
	pass


MAYA = 'maya' in sys.executable
TEXTKEY = 'value'

##dictKeys = {
##    'rowNum': 'rownum',
##    'colNum': 'colnum',
##    'groupKey': 'key'
##}
GROUP_KEY = 'key' # decrepate
COLNUM = 'colnum' # ?
ROWNUM = 'rownum' # ?
RAISE_ON = { # to defaults
             'missing_column': True
}
_username = os.environ.get('USERNAME', os.environ.get('USER'))
_is_dev = False#_username in ('jo','jo')
_reload_menus = (False, False)[_is_dev]

def dark_scheme():
	import qshot.config
	return qshot.config.SCHEME != 'white'
	executable = sys.executable.lower()
	if 'maya' in executable or 'nuke' in executable:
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


##def log(level, *text):
##	for tex in text:
##		prinxt tex,
##	prinxt

##pth = os.path.dirname(__file__) + '/ui/icons/'
##treeIcons = {
##	'delete-col':   pth + 'webideatree--wysiwyg-tables-delete-col.png',
##	'delete-row':   pth + 'webideatree--wysiwyg-tables-delete-row.png',
##	'hide-col':     pth + 'webideatree--wysiwyg-tables-hide-col.png',
##	'insert-child': pth + 'webideatree--wysiwyg-tables-insert-child.png',
##	'insert-col':   pth + 'webideatree--wysiwyg-tables-insert-col.png',
##	'insert-row':   pth + 'webideatree--wysiwyg-tables-insert-row.png'}
