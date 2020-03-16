import os,sys
import _qshot_bootstrap
from _qshot_bootstrap import QT_VERSION
_ENABLE_QTWEBKIT = True


if QT_VERSION.lower() == 'pyside':
	from PySide.QtWebKit import *
	import PySide.QtWebKit as PyQt_or_PySide

	
elif QT_VERSION.lower() == 'pyside2':
	# Different versions of PySide2 have different names for the web modules,
	# just to make everyone's life even MORE miserable than it already is. (March 16, 2020)
	try:
		import PySide.QtWebKit as PyQt_or_PySide
		from PySide2.QtWebKit import *
		#from PySide2.QtWebKit import QWebSettings as QWebEngineSettings
		#from PySide2.QtWebKit import QWebView as QWebEngineView
		QWebSettings = None
	except ImportError:
		try:
			import PySide.QtWebEngineWidgets as PyQt_or_PySide
			from PySide2.QtWebEngineWidgets import *
			from PySide2.QtWebKit import QWebEngineView as QWebView
			from PySide2.QtWebKit import QWebEngineSettings as QWebSettings
		except ImportError:
			# Ugly hack - just to avoid errors when importing classes that inherit
			# QWebView/QWebEngineView. Of course any actual attempt to use this widget
			# with QWebView methods will produce errors
			from PySide2.QtWidgets import QTextBrowser as _faen_ta
			class QWebView(_faen_ta):
				pass
				#def setHtml(self, html):
				#	self.setHtml(html)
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