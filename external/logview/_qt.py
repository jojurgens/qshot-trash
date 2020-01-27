from qshot.qt import QtCore, QtGui, Qt, QT_VERSION

##if QT_VERSION=='PySide2':
##	raise Exception('PySide2 not supported')
###hack to make pyqode work
##import os
##if QT_VERSION=='PySide2':
##	os.environ.setdefault('QT_API', 'pyside2')
##else:
##	os.environ.setdefault('QT_API', 'pyqt4')