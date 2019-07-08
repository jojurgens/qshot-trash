import os,sys
import _qshot_bootstrap
from _qshot_bootstrap import QT_VERSION
_ENABLE_QTWEBKIT = True

if QT_VERSION.lower() == 'pyside':
	from PySide.QtWebKit import *
	import PySide.QtWebKit as PyQt_or_PySide
elif QT_VERSION.lower() == 'pyside2':
	try:
		from PySide2.QtWebEngineWidgets import QWebEngineView as QWebView
		import PySide2.QtWebEngineWidgets as PyQt_or_PySide
	except ImportError:
		# Anaconda
		# Silly hack - just avoid sadness when importing classes that inherit QWebView
		# Of course any use of QWebView methods will produce errors
		from PySide2.QtWidgets import QWidget as _QWidget
		class QWebView(_QWidget):
			def setHtml(self, *x):
				print('QWebView fuckBoing')
		_ENABLE_QTWEBKIT = False
else:
	if QT_VERSION=='PyQt5':
		from PyQt5.QtWebKit import *
		from PyQt5.QtWebKitWidgets import QWebView
		import PyQt5.QtWebKit as PyQt_or_PySide
	else:
		try:
			from PyQt4.QtWebKit import *
			import PyQt4.QtWebKit as PyQt_or_PySide
		except ImportError:
			from PyQt4.QtGui import QWidget as QWebView
			_ENABLE_QTWEBKIT = False

if _ENABLE_QTWEBKIT:
	__file_original__ = PyQt_or_PySide.__file__
	del(PyQt_or_PySide)
else:
	__file_original__ = ''