import os, sys
import _qshot_bootstrap as qs

# os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = r'...miniconda\Library\plugins\platforms'
# Deleted various debugging functionality, mainly borrowed from Tank.
# Last seen in 413207b51c5aec2ee6a601cfe9856425fe766317

if qs.QT_VERSION == 'PyQt4':
	from PyQt4.QtCore import *

if qs.QT_VERSION == 'PyQt5':
	from PyQt5.QtCore import *

if qs.QT_VERSION == 'PySide':
	from PySide.QtCore import *

if qs.QT_VERSION == 'PySide2':
	from PySide2.QtCore import *

if qs.QT_VERSION.startswith('PyQt'):
	Signal = pyqtSignal
	Slot = pyqtSlot
	Property = pyqtProperty

if qs._PYSIDE:
	pyqtSignal = Signal
	pyqtSlot = Slot
	pyqtProperty = Property
	QDate.toPyDate = QDate.toPython
del qs

