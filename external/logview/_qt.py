##### -*- coding: utf-8 -*-
##### Copyright © 2011 by Vinay Sajip. All rights reserved. See accompanying LICENSE.txt for details.
####import sip
####sip.setapi('QString', 2)
####sip.setapi('QVariant', 2)
####from PyQt4 import QtCore, QtGui
##try:
##	from PySide import QtCore, QtGui
##	Qt = QtCore.Qt
##	QtCore.pyqtSignal = QtCore.Signal
##	QtCore.pyqtSlot   = QtCore.Slot
##	QtCore.QString    = unicode
##	QtCore.pyqtProperty = QtCore.Property
##except:
##	from qshot.qt import QtCore, QtGui, Qt
##
###from qshot.qt import *
##QT_VERSION_STR = 'QtCore.QT_VERSION_STR'
##PYQT_VERSION_STR = 'QtCore.PYQT_VERSION_STR'
##WRAPPER = 'PySide'#('PyQt','PySide')[QtCore.PYSIDE]
####Qt = QtCore.Qt
try:
	from qshot.qt import QtCore, QtGui
except:
	import sys, os
	sys.path.insert(1, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
	from qshot.qt import QtCore, QtGui
Qt = QtCore.Qt
QtCore.pyqtSignal = QtCore.Signal
QtCore.pyqtSlot   = QtCore.Slot
QtCore.QString    = unicode
QtCore.pyqtProperty = QtCore.Property