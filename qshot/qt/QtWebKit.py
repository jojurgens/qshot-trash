import os,sys
import _qshot_bootstrap
from _qshot_bootstrap import QT_VERSION
_ENABLE_QTWEBKIT = True

if QT_VERSION.lower() == 'pyside':
	from PySide.QtWebKit import *
	import PySide.QtWebKit as PyQt_or_PySide

elif QT_VERSION.lower() == 'pyside2':
	try:
		from PySide2.QtWebKit import *
		from PySide2.QtWebKitWidgets import QWebView
		import PySide2.QtWebKit as PyQt_or_PySide
	except ImportError:
		# Silly hack - just avoid sadness when importing classes that inherit QWebView
		# Of course any use of QWebView methods will produce errors
		from PySide2.QtWidgets import QWidget as QWebView
		_ENABLE_QTWEBKIT = False
	PYSIDE = True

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
	PYSIDE = False
	
if _ENABLE_QTWEBKIT:	
	__file_original__ = PyQt_or_PySide.__file__
	del(PyQt_or_PySide)
else:
	__file_original__ = ''