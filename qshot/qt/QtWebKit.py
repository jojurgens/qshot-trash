import os,sys
from qshot import QT_VERSION

if QT_VERSION.lower() == 'pyside':
	from PySide.QtWebKit import *
	import PySide.QtWebKit as PyQt_or_PySide
	PYSIDE = True
elif QT_VERSION.lower() == 'pyside2':
	try:
		from PySide2.QtWebKit import *
		from PySide2.QtWebKitWidgets import QWebView
		import PySide2.QtWebKit as PyQt_or_PySide
	except ImportError:
		PyQt_or_PySide = None
		import PySide2.QtWidgets as PyQt_or_PySide
	PYSIDE = True
else:
	if QT_VERSION=='PyQt5':
		from PyQt5.QtWebKit import *
		from PyQt5.QtWebKitWidgets import QWebView
		import PyQt5.QtWebKit as PyQt_or_PySide
	else:
		from PyQt4.QtWebKit import *
		import PyQt4.QtWebKit as PyQt_or_PySide
	PYSIDE = False

__file_original__ = PyQt_or_PySide.__file__
del(PyQt_or_PySide)