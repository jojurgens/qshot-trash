import os, sys
import _qshot_bootstrap as qs

# os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = r'...miniconda\Library\plugins\platforms'
# Deleted various debugging functionality, mainly borrowed from Tank.
# Last seen in 413207b51c5aec2ee6a601cfe9856425fe766317

if qs._PYQT4:
	from PyQt4.QtCore import *

if qs._PYQT5:
	from PyQt5.QtCore import *

if qs._PYSIDE1:
	from PySide.QtCore import *

if qs._PYSIDE2:
	from PySide2.QtCore import *

if qs._PYQT:
	Signal = pyqtSignal
	Slot = pyqtSlot
	Property = pyqtProperty
else:
	pyqtSignal = Signal
	pyqtSlot = Slot
	pyqtProperty = Property
	QDate.toPyDate = QDate.toPython

del qs

