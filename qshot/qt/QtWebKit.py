# pyright: reportGeneralTypeIssues=false, reportMissingImports=false

from _init_qt import _PYSIDE1, _PYSIDE2, _PYQT5
_ENABLE_QTWEBKIT = True


if _PYSIDE1:
	from PySide.QtWebKit import *
	import PySide.QtWebKit as PyQt_or_PySide

elif _PYSIDE2:
	# Different versions of PySide2 have different names for the web modules,
	# just to make everyone's life even MORE miserable than it already is. (March 16, 2020)
	try:
		import PySide2.QtWebKit as PyQt_or_PySide
		from PySide2.QtWebKit import *
		from PySide2.QtWebKitWidgets import QWebView
		from PySide2.QtWebKitWidgets import QWebSettings
	except ImportError:
		try:
			import PyQt5.QtWebEngineWidgets as PyQt_or_PySide
			from PyQt5.QtWebEngineWidgets import *
			from PyQt5.QtWebKit import QWebEngineView as QWebView
			from PyQt5.QtWebKit import QWebEngineSettings as QWebSettings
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
elif _PYQT5:
	try:
		from PyQt5.QtWebKit import *
		from PyQt5.QtWebKitWidgets import QWebView
		import PyQt5.QtWebKit as PyQt_or_PySide
	except:
		from PyQt5.QtWidgets import QWidget as QWebView
		_ENABLE_QTWEBKIT = False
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