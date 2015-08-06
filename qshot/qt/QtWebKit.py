import os,sys
from qshot.qt._qt_version import QT_VERSION

if QT_VERSION.lower() == 'pyside':
	from PySide.QtWebKit import *
	PYSIDE = True
else:
	if QT_VERSION=='PyQt5':
		from PyQt5.QtWebKit import *
		from PyQt5.QtWebKitWidgets import QWebView
	else:
		from PyQt4.QtWebKit import *
	PYSIDE = False