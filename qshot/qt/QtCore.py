import os, sys
import _qshot_bootstrap as qs
#os.environ.pop('QT_QPA_PLATFORM_PLUGIN_PATH','')

if qs.QT_VERSION == 'PyQt4':
	from PyQt4.QtCore import *

if qs.QT_VERSION == 'PyQt5':
	from PyQt5.QtCore import *
	# Assuming the PyQt5 build in use is the Anaconda version:
	##os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = r'C:\qvisten_pipeline\miniconda_27-64_qt5\Library\plugins\platforms'
	##os.environ.pop('QT_QPA_PLATFORM_PLUGIN_PATH','')

if qs.QT_VERSION == 'PySide':
	from PySide.QtCore import *

if qs.QT_VERSION == 'PySide2':
	from PySide2.QtCore import *

if qs.QT_VERSION.startswith('PyQt'):
	Signal = pyqtSignal
	Slot = pyqtSlot
	Property = pyqtProperty

if qs._QT5:## and 'python' in sys.executable.lower():
	QTAWESOME = [] # temp hack
	##from tank.debug import monitor_qobject_lifetime
	##class QObject(QObject):
	##	def __init__(self, parent=None):
	##		if parent=='orphan qobject':
	##			parent = None
	##		elif self.__class__.__name__ == 'IconicFont':
	##			QTAWESOME.append(self)
	##		elif parent is None:
	##			print 'ORPHAN QOBJECT'
    ##
	##		super(QObject, self).__init__(parent)
	##		monitor_qobject_lifetime(self)

if qs._PYSIDE:
	pyqtSignal = Signal
	pyqtSlot = Slot
	pyqtProperty = Property
	QDate.toPyDate = QDate.toPython
del qs

#from _QtWrapper.QtCore import *

##
#if qs.QT_VERSION.startswith('PySide'):
#	#PYSIDE     = True
#	pyqtSignal = Signal
#	#pyqtSlQtot   = Slot
#	#QString    = unicode
#	#pyqtProperty = Property
#	#PYSIDE  = True
#

##	import PySide.QtCore as PyQt_or_PySide
##else:
##	if qs.QT_VERSION=='PyQt5':
##		from PyQt5.QtCore import *
##
##		class QObject(QObject):
##			@classmethod
##			def connect(*x):
##				x
##		def SIGNAL(*x):
##			x
##		import PyQt5.QtCore as PyQt_or_PySide
##
##	else:
##		from PyQt4.QtCore import *
##		import PyQt4.QtCore as PyQt_or_PySide
##
##	PYSIDE  = False
##	QString = unicode
##	Signal  = pyqtSignal
##	Slot    = pyqtSlot
##	Property = pyqtProperty
##
##__file_original__ = PyQt_or_PySide.__file__
##del(PyQt_or_PySide)


