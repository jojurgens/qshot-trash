"""
Do main Qt imports and api version setting as early as possible, so that
splashscreen is shown before the rest of Qshot is imported. Importing
``qshot.core`` takes about 0.5 seconds when pyc files don't exist yet - and
since we're really into premature optimization, that's way too long to wait
for the splashscreen)

This script chooses which version of Qt to use. The default is PyQt4, but
this is switched automatically to PySide in Rv, and PySide2 inside Maya,
Nuke, Houdini etc. To force a different Qt version with standalone Python,
set use a QSHOT_QT_VERSION environment variable.
"""
from __future__ import print_function
# setx QT_QPA_PLATFORM_PLUGIN_PATH   C:\Python27\Lib\site-packages\PySide2\plugins\platforms
# conda install -c conda-forge pyside2
#

import os, sys, time
DEFAULT_QT_VERSION = 'PyQt4'
_PRINT_TIMING = True

def set_qt_globals():
	"""
	Chooses which version of Qt to use. The default is PyQt4, but this is
	switched automatically to PySide when running in Rv, and PySide2 ins Maya,
	Nuke, Houdini etc. To force a different Qt version with standalone Python,
	set ``DEFAULT_QT_VERSION`` to 'PySide', 'PySide2' or 'PyQt5'
	"""
	import sys, time, os
	rootdir = os.path.dirname(__file__)
	_executable = sys.executable.lower()

	if os.getenv('FORCE_PYQT4'): # LogView needs this
		qt_version = 'PyQt4'
	else:
		qt_version = os.getenv('QSHOT_QT_VERSION', DEFAULT_QT_VERSION)

		if _executable.endswith('rv.exe'): # os.name!
			import qshot_rv.rv_gui # ...rv\plugins\Python\qshot_rv\rv_qshot.py
			qt_version = qshot_rv.rv_gui.QT_VERSION

		elif any([x in _executable for x in ('maya2017', 'maya2018', 'nuke11', 'houdini')]):
			qt_version = 'PySide2'

		elif any([x in _executable for x in ('MAYA SCHMAYA', 'hiero', 'nuke')]):
			qt_version = 'PySide'

	pyqt    = qt_version.startswith('PyQt')
	pyqt4   = qt_version=='PyQt4'
	pyqt5   = qt_version=='PyQt5'
	pyside1 = qt_version=='PySide'
	pyside2 = qt_version=='PySide2'
	pyside  = pyside1 or pyside2
	qt5     = pyqt5 or pyside2
	avoid_qt5_errors = pyqt5 or pyside2
	# QWebEngineView currently doesnt work in PySide2 (dont't know about Maya).
	# We will set _QWEBVIEW to None if importing fails
	qwebview = True

	if qt_version =='PySide2':
		# Strange PySide2 behaviour - it must be imported before (most) other modules
		# Not sure if this is still an issue (2018-11-08)
		from PySide2 import QtCore, QtWidgets, QtGui

	return (qt_version,
            rootdir,
            pyqt,
            pyqt4,
            pyqt5,
            pyside1,
            pyside2,
            pyside,
            qt5,
            avoid_qt5_errors,
            qwebview)

(QT_VERSION, ROOTDIR, _PYQT, _PYQT4, _PYQT5, _PYSIDE1, _PYSIDE2, _PYSIDE,
 _QT5, _AVOID_QT5_ERRORS, _QWEBVIEW) = set_qt_globals()


def startup(applyStyle='', getQtModules=False):
	"""
	Quick and dirty way of importing the correct version of Qt. This is
	currently only used by show_splashscreen(), so that we can show it as
	quickly as possible after startup, without having to load all of qshot.qt.
	Probably redundant
	"""
	if applyStyle=='':
		import _qshot_bootstrap
		applyStyle = _qshot_bootstrap.parse_args()['style']

	global QT_VERSION
	tm = time.time()

	if QT_VERSION=='PyQt4':
		import PyQt4
		try:
			import sip
			for thing in ('QDate', 'QDateTime', 'QString', 'QTextStream',
		                  'QTime', 'QUrl', 'QVariant'):
				sip.setapi(thing, 2)
		except:
			# Let's just asume this has already been done - Qt will fail soon enough otherwise
			pass
		from PyQt4 import QtCore, QtGui
		##except:
		##	# Failed to import PyQt4. Make one more attempt with PySide2.
		##	# This isn;t really working
		##	QT_VERSION = 'PySide2'
		##	try:
		##		from PySide2 import QtCore, QtWidgets, QtGui
		##		global _PYQT, _PYQT4, _PYQT5, _PYSIDE, _PYSIDE1, _PYSIDE2, _QT5
		##		_PYQT    = False
		##		_PYQT4   = False
		##		_PYQT5   = False
		##		_PYSIDE  = True
		##		_PYSIDE1 = False
		##		_PYSIDE2 = True
		##		_QT5     = True
		##	except:
		##		raise ImportError('Failed to import Qt binding')

	elif QT_VERSION=='PyQt5':
		from PyQt5 import QtCore, QtGui, QtWidgets

	elif QT_VERSION=='PySide2':
		from PySide2 import QtCore, QtWidgets, QtGui

	else:
		from PySide import QtCore, QtGui
		QtWidgets = QtGui

	if QT_VERSION in ('PyQt5', 'PySide2'):
		for x in ('QApplication', 'QSplashScreen', 'QDesktopWidget'):
			setattr(QtGui, x, getattr(QtWidgets, x))

	Qt = QtCore.Qt

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

	if applyStyle:
		tm = time.time()
		import qshot.qt.style
		qshot.qt.style.applyStyle(applyStyle, QT_VERSION)
		if _PRINT_TIMING:
			print('IMPORT QSHOT.QT {0:.2f}'.format(time.time()-tm))

	if getQtModules:
		return QtCore, QtGui, Qt, qapp

	return qapp

# -----------------------------------------------------------------------------

class _SplashScreenDummy:
	VISIBLE = False
	def showMessage(self, *x, **xx): pass
	def show(self, *x, **xx): pass
	def hide(self, *x, **xx): pass

SPLASHSCREEN = _SplashScreenDummy()
_SPLASHSCREEN_PATH = 'qshot_3.0_beta48.jpg'

def show_qshot_splashscreen(filename=_SPLASHSCREEN_PATH, qshot_version='', applyStyle='qshot'):
	tm = time.time()
	VERSION_COLOR = (44,44,44)
	# Do the very first initial import of Qt modules.
	# We DO NOT use qshot.qt, in order to reduce the time spent before the
	# splashscreen shows (premature optimization is our specialty!)
	QtCore, QtGui, Qt, qapp = startup(applyStyle=False, getQtModules=True)

	X = {'versionColor': (66,66,66),
         'drawLogo': False,
         'titleOffsetX': 20,
         'titleOffsetY': 20,
         'messageAlign': QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft,
         'messageColor': (180,180,180),
         'fontSize':     11
         }

	class Splash(QtGui.QSplashScreen):
		VISIBLE = None
		def __init__(self, parent, filename=filename):
			assert parent is not None
			super(Splash, self).__init__(parent)
			self.time_passed = None

		def showMessage(self, message, really_show=False):
			if really_show and self.VISIBLE:
				super(Splash, self).showMessage(message, X['messageAlign'],
                                                QtGui.QColor(*X['messageColor']))

		def paintEvent(self, event):
			super(Splash, self).paintEvent(event)
			painter = QtGui.QPainter(self)
			painter.setRenderHint(painter.Antialiasing)
			pen = QtGui.QPen(QtGui.QColor(222,222,222))
			painter.setPen(pen)
			font = QtGui.QFont()#'Arial')
			font.setPixelSize(X['fontSize'])
			painter.setFont(font)

			r = self.rect()
			x,y,w,h = r.x(), r.y(), self.width(), self.height()

			TEXT_TOP = False
			# paint qshot version
			if TEXT_TOP:
				painter.drawText(x + w - 80, y + 5,  75, 15,
                                 Qt.AlignRight | Qt.AlignTop,
                                 qshot_version)
				y += 17
			else:
				painter.drawText(x + w - 80, y + h -15,  75, 15,
                                 Qt.AlignRight | Qt.AlignBottom,
                                 qshot_version)
				y -= 30

			try:
				if DatabaseConfig()._TEST_DB:
					if TEXT_TOP:
						painter.drawText(x + w - 80, y,  75, 15,
                                         Qt.AlignRight | Qt.AlignTop,
                                         'test db')
						y += 17
					else:
						painter.drawText(x + w - 80, y+h,  75, 15,
                                         Qt.AlignRight | Qt.AlignBottom,
                                         'test db')
						y -= 17
			except:
				pass

			path = __file__.replace('\\','/')
			dev = ''
			if 'qshot/qshot/' in path:
				pass
			else:
				if not os.path.dirname(__file__).endswith('qshot'):
					dev = os.path.dirname(__file__).split('-')[-1].split('_')[-1]
				if TEXT_TOP:
					painter.drawText(x + w - 80, y,  75, 15,
                                     Qt.AlignRight | Qt.AlignTop,
                                     dev)
				else:
					painter.drawText(x + w - 80, y+h,  75, 15,
                                     Qt.AlignRight | Qt.AlignBottom,
                                     dev)
			painter.end()

		def showEvent(self, event):
			super(Splash, self).showEvent(event)
			self.__class__.VISIBLE = True

		def hideEvent(self, event):
			super(Splash, self).hideEvent(event)
			self.__class__.VISIBLE = False

	splashdir = ROOTDIR + '/splashscreens/'
	if os.path.exists(splashdir+filename):
		splash_pix = QtGui.QPixmap(splashdir+filename)
	else:
		splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\\"+filename)

	# Resize the image if needed
	screen = QtGui.QDesktopWidget().screenGeometry()
	if QtGui.QDesktopWidget().screenGeometry().width() < 2000:
		splash_pix = splash_pix.scaled(600, 600,
                                       Qt.KeepAspectRatio, Qt.SmoothTransformation)
	SPLASH = Splash(splash_pix)
	SPLASH.show()

	if _PRINT_TIMING:
		print('Showed splashscreen in {0:.2f}'.format(time.time()-tm))

	if applyStyle:
		tm = time.time()
		import qshot.qt.style
		qshot.qt.style.applyStyle(applyStyle, QT_VERSION)
		if _PRINT_TIMING:
			print('IMPORT QSHOT.QT {0:.2f}'.format(time.time()-tm))

	if 'python' in sys.executable:
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
		qapp.processEvents()

	global SPLASHSCREEN
	SPLASHSCREEN = SPLASH
	return qapp, SPLASH

def _show_splashscreen(filename=_SPLASHSCREEN_PATH):
	SPLASH = None
	if '\\' in filename	or '/' in filename:
		splash_pix_path = filename
	else:
		splash_pix_path = r'%s\splashscreens\%s' % (ROOTDIR, filename)

	if _PYSIDE2:
		from PySide2 import QtGui, QtWidgets
		QtCore, QtGui, Qt, qapp = startup(getQtModules=True)

		splash_pix = QtGui.QPixmap(splash_pix_path)
		SPLASH = QtWidgets.QSplashScreen(splash_pix)
		SPLASH.show()

		QtGui.QApplication.processEvents()
		return qapp, SPLASH
	else:
		QtCore, QtGui, Qt, qapp = startup(getQtModules=True)
		splash_pix = QtGui.QPixmap(splash_pix_path)
		SPLASH = QtGui.QSplashScreen(splash_pix)
		SPLASH.show()

		QtGui.QApplication.processEvents()
		return qapp, SPLASH

def splashScreenPixmap():
	from  qshot.qt import QtGui
	splashdir = ROOTDIR + '/splashscreens/'
	if os.path.exists(splashdir+_SPLASHSCREEN_PATH):
		pix = QtGui.QPixmap(splashdir+_SPLASHSCREEN_PATH)
	else:
		pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\icons\icons\qvisten\rails_unicorn.png")
	return pix

def _showSplashScreenMessage(msg, really_show=False):
	if SPLASHSCREEN:
		SPLASHSCREEN.showMessage(msg, really_show)

if QT_VERSION=='PySide2':
	os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = r'C:\Python27\Lib\site-packages\PySide2\plugins\platforms'
