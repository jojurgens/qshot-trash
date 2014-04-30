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
	# PYSIDE
	from PySide.QtGui import *

	def _setMargin(self, value):
		'''Replaces the setMargin(n) method on QVBoxLayout with setContentsMargins(0,0,0,0)

		setMargin is obsolete in Qt 4.3, but still available in PyQt4
		'''
		self.setContentsMargins(value,value,value,value)

	QVBoxLayout.setMargin = _setMargin
	QHBoxLayout.setMargin = _setMargin
	PYSIDE = True

else:
	# PYQT
	import qshot.qt._set_pyqt_api2
	from PyQt4.QtGui import *
	PYSIDE = False

if _is_maya_nuke_hiero:
	QApplication.dark = True