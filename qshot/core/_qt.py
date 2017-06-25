"""
Set the default Qt version. This will be switched automatically to PySide
inside Maya/Nuke when Qt is imported. To force using PySide with standalone
Python, change this here
"""
import sys, time, os
ROOTDIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

_executable = sys.executable.lower()
QT_VERSION = 'PyQt5' if ('python27x64' in _executable
                         or 'pyqt5' in _executable) else 'PyQt4'
if 'miniconda2-qt4' in _executable:
	QT_VERSION = 'PyQt4'

if _executable.endswith('rv.exe'): # os.name!
	import qshot_rv.rv_gui # ...rv\plugins\Python\qshot_rv\rv_qshot.py
	QT_VERSION = qshot_rv.rv_gui.QT_VERSION

elif any([x in _executable for x in ('maya2017', 'maya2018', 'nuke11')]):
	QT_VERSION = 'PySide2'

elif any([x in _executable for x in ('MAYA SCHMAYA', 'hiero', 'nuke')]):
	QT_VERSION = 'PySide'

MAYA = 'maya' in _executable
del(_executable)
