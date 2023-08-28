# pyright: reportGeneralTypeIssues=false, reportMissingImports=false, reportUndefinedVariable=false

import _init_qt
from qshot.qsix import unicode, basestring

# os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = r'...miniconda\Library\plugins\platforms'
# Deleted various debugging functionality, mainly borrowed from Tank.
# Last seen in 413207b51c5aec2ee6a601cfe9856425fe766317

if _init_qt._PYQT4:
	from PyQt4.QtCore import *

elif _init_qt._PYQT5:
	from PyQt5.QtCore import *

##elif _init_qt._PYQT6:
##	from qtpy.QtCore import *
##	from PyQt6.QtCore import pyqtSignal, pyqtSlot, pyqtProperty

elif _init_qt._PYSIDE2:
	from PySide2.QtCore import *

##elif _init_qt._PYSIDE6:
##	from qtpy.QtCore import *

if _init_qt._PYQT:
	Signal = pyqtSignal
	Slot = pyqtSlot
	Property = pyqtProperty
else:
	pyqtSignal = Signal
	pyqtSlot = Slot
	pyqtProperty = Property
	QDate.toPyDate = QDate.toPython

class QMimeData(QMimeData):

	def _data_py23(self, key):
		return self.data(key).data().decode('utf-8')

	def _setData_py23(self, key, value):
		if not isinstance(value, basestring):
			value = unicode(value)
		self.setData(key, value.encode('utf-8'))


##from qshot import loggers as _loggers
##_LOG = _loggers.getLogger('qshot.qt.Signal')
##class Signal(Signal):
##	def emit(self, args):
##    	argstrs = []
##    	for arg in argstrs:
##        	try:
##            	argstrs.append(unicode(args)[:50])
##        	except:
##            	argstrs.append('<...>')
##    	_LOG.debug('emit %s' % '\n'.join(argstrs))
##    	print('emit %s' % '\n'.join(argstrs))
##    	super(Signal, self).emit(*args)
