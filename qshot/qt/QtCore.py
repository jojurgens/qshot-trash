import sys, os
_is_maya_nuke_hiero = any([x in sys.executable.lower() \
                          for x in ('maya', 'hiero', 'nuke')])

_maya_version = 6666
if 'Maya2012' in sys.executable:
	_maya_version = 2012
if 'Maya2013' in sys.executable:
	_maya_version = 2013
if 'Maya2014' in sys.executable:
	_maya_version = 2014

if _maya_version > 2013 \
   and (os.getenv('QT_VERSION')=='pyside' or _is_maya_nuke_hiero):
	import PySide
	from PySide.QtCore import *

	# https://github.com/matplotlib/matplotlib/blob/master/lib/matplotlib/backends/qt4_compat.py
	PYSIDE     = True
	pyqtSignal = Signal
	pyqtSlot   = Slot
	QString    = unicode
	pyqtProperty = Property
else:
	import qshot.qt._set_pyqt_api2
	from PyQt4.QtCore import *

	PYSIDE  = False
	QString = unicode
	Signal  = pyqtSignal
	Slot    = pyqtSlot
	Property = pyqtProperty


