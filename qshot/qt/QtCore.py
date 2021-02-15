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


import os as _os
if _os.path.exists(_os.path.expandvars('%userprofile%/_qshot/enable_settings_hack.txt')):
	import cPickle as _cpickle
	class QSettings(object):
		def __init__(self, group, name):
			from qshot import Path
			self.picklefile = Path('%%userprofile%%/_qshot/qshot_settings/%s/%s-qsettings.pickle'
								 % (group, name)).expandvars()
			if self.picklefile.exists():
				with open(self.picklefile, 'r') as f:
					try:
						self.settings = _cpickle.load(f)
					except:
						self.settings = {}
			else:
				self.picklefile.parent.mkdir()
				self.clear()

		def clear(self):
			self.picklefile.remove()
			self.settings = {}

		def allKeys(self):
			return self.settings.keys()

		def value(self, key, default=None):
			return self.settings.get(key, default)

		def setValue(self, key, value):
			self.settings[key] = value
			self.save()

		def save(self):
			with open(self.picklefile, 'w') as f:
				_cpickle.dump(self.settings, f)

