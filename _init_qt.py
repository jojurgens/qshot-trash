"""
Do main Qt imports and api version setting as early as possible, so that
splashscreen is shown before the rest of Qshot is imported. Importing
``qshot.core`` takes about 0.5 seconds when pyc files don't exist yet - and
since we're really into premature optimization, that's way too long to wait
for the splashscreen)

This script chooses which version of Qt to use. The default is PyQt4, but this is switched automatically to
	PySide in Rv, and PySide2 inside Maya, Nuke, Houdini etc. To force a different Qt version with
	 standalone Python, set ``OVERRIDE_QT_VERSION`` to 'PySo
"""
import os, sys, time
OVERRIDE_QT_VERSION = ''

def set_qt_globals():
	"""
	Chooses which version of Qt to use. The default is PyQt4, but this is
	switched automatically to PySide when running in Rv, and PySide2 ins Maya,
	Nuke, Houdini etc. To force a different Qt version with standalone Python,
	set ``OVERRIDE_QT_VERSION`` to 'PySide', 'PySide2' or 'PyQt5'
	"""
	import sys, time, os
	ROOTDIR = os.path.dirname(__file__)

	_executable = sys.executable.lower()

	if OVERRIDE_QT_VERSION:
		QT_VERSION = OVERRIDE_QT_VERSION
	else:
		QT_VERSION = os.getenv('QSHOT_QT_VERSION', 'PyQt4')

		if _executable.endswith('rv.exe'): # os.name!
			import qshot_rv.rv_gui # ...rv\plugins\Python\qshot_rv\rv_qshot.py
			QT_VERSION = qshot_rv.rv_gui.QT_VERSION

		elif any([x in _executable for x in ('maya2017', 'maya2018', 'nuke11', 'houdini')]):
			QT_VERSION = 'PySide2'

		elif any([x in _executable for x in ('MAYA SCHMAYA', 'hiero', 'nuke')]):
			QT_VERSION = 'PySide'

	_PYQT    = QT_VERSION.startswith('PyQt')
	_PYQT4   = QT_VERSION=='PyQt4'
	_PYQT5   = QT_VERSION=='PyQt5'
	_PYSIDE1 = QT_VERSION=='PySide'
	_PYSIDE2 = QT_VERSION=='PySide2'
	_PYSIDE  = _PYSIDE1 or _PYSIDE2
	_QT5     = _PYQT5 or _PYSIDE2
	_AVOID_QT5_ERRORS = _PYQT5 or _PYSIDE2
	# QWebEngineView currently doesnt work in PySide2 (dont't know about Maya).
	# We will set _QWEBVIEW to None if importing fails
	_QWEBVIEW = True

	if QT_VERSION =='PySide2':
		# Strange PySide2 behaviour - it must be imported before (most) other modules
		from PySide2 import QtCore, QtWidgets, QtGui
	return (QT_VERSION,
	        ROOTDIR,
	        _PYQT,
	        _PYQT4,
	        _PYQT5,
	        _PYSIDE1,
	        _PYSIDE2,
	        _PYSIDE,
	        _QT5,
	        _AVOID_QT5_ERRORS,
	        _QWEBVIEW)

(QT_VERSION, ROOTDIR, _PYQT, _PYQT4, _PYQT5, _PYSIDE1, _PYSIDE2, _PYSIDE,
 _QT5, _AVOID_QT5_ERRORS, _QWEBVIEW) = set_qt_globals()

def _init_qt(get_qt_modules=False):
	"""
	Quick and dirty way of importing the correct version of Qt. This is
	currently only used by show_splashscreen(), so that we can show it as
	quickly as possible after startup, without having to load all of qshot.qt.
	Probably redundant
	"""
	if not applyStyle:
		import _qshot_bootstrap
		applyStyle = _qshot_bootstrap.parse_args()['style']

	global QT_VERSION
	tm = time.time()
	global QT_VERSION
	if QT_VERSION=='PyQt4':
		try:
			import PyQt4
			try:
				import sip
				for thing in ('QDate', 'QDateTime', 'QString', 'QTextStream',
					          'QTime', 'QUrl', 'QVariant'):
					sip.setapi(thing, 2)
			except:
				# Let's just asume this has already been done - Qt will fail soon enough otherwise
				pass
		except:
			try:
				import PyQt5
				QT_VERSION = 'PyQt5'
			except:
				try:
					import PySide2
					QT_VERSION = 'PySide2'
				except:
					import PySide
					QT_VERSION = 'PySide'

	tm = time.time()
	if QT_VERSION=='PyQt4':
		try:
			from PyQt4 import QtCore, QtGui
			QtWidgets = QtGui
		except ImportError:
			# Ach, it failed. Let's just assume the current Python installation
			# has PyQt5 available
			global _PYQT
			global _PYQT4
			global _PYQT5
			global _PYSIDE
			global _PYSIDE1
			global _PYSIDE2
			global _QT5
			QT_VERSION = 'PyQt5'
			_PYQT    = QT_VERSION.startswith('PyQt')
			_PYQT4   = QT_VERSION=='PyQt4'
			_PYQT5   = QT_VERSION=='PyQt5'
			_PYSIDE  = QT_VERSION.startswith('PySide')
			_PYSIDE1 = QT_VERSION=='PySide'
			_PYSIDE2 = QT_VERSION=='PySide2'
			_QT5     = _PYQT5 or _PYSIDE2
			return _init_qt(get_qt_modules)

	elif QT_VERSION=='PyQt5':
		# The following is probably redundant - we need this to make things work
		# with Anaconda's PyQt5 build, but we'll probaly only bother useing
		# PyQt5 with Python3, since the Python2 version is very unstable.
		# Besides, it's just a cjeap hack for whee I happened to have Python2/Qt5
		# installed at some point, but leaving it here in case we need it again.
		os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = r'C:\qvisten_pipeline\miniconda_27-64_qt5\Library\plugins\platforms'
		from PyQt5 import QtCore, QtGui, QtWidgets
		for x in ('QApplication', 'QSplashScreen', 'QDesktopWidget'):
			setattr(QtGui, x, getattr(QtWidgets, x))

	elif QT_VERSION=='PySide2':
		from PySide2 import QtCore, QtWidgets, QtGui

	else:
		from PySide import QtCore, QtGui
		QtWidgets = QtGui

	if QT_VERSION in ('PyQt5', 'PySide2'):
		for x in ('QApplication', 'QSplashScreen', 'QDesktopWidget'):
			setattr(QtGui, x, getattr(QtWidgets, x))

	Qt = QtCore.Qt

	qapp = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
	if get_qt_modules:
		return QtCore, QtGui, Qt, qapp
	return qapp

# -----------------------------------------------------------------------------

class _SplashScreenDummy:
	VISIBLE = False
	def showMessage(self, *x, **xx): pass
	def show(self, *x, **xx): pass
	def hide(self, *x, **xx): pass

SPLASHSCREEN = _SplashScreenDummy()
_SPLASHSCREEN_PATH = 'qshot_3.0_beta41.jpg'

def show_qshot_splashscreen(filename=_SPLASHSCREEN_PATH, qshot_version=''):
	VERSION_COLOR = (44,44,44)
	QtCore, QtGui, Qt, qapp = _init_qt(get_qt_modules=True)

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
				from qshot import Path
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
		splash_pix = splash_pix.scaled(700, 700,
		                               Qt.KeepAspectRatio, Qt.SmoothTransformation)
	SPLASH = Splash(splash_pix)
	SPLASH.show()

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
	#print os.path.exists(splash_pix_path), splash_pix_path
	if _PYSIDE2:
		from PySide2 import QtGui, QtWidgets
		QtCore, QtGui, Qt, qapp = _init_qt(True)

		splash_pix = QtGui.QPixmap(splash_pix_path)
		SPLASH = QtWidgets.QSplashScreen(splash_pix)
		SPLASH.show()

		QtGui.QApplication.processEvents()
		return qapp, SPLASH
	else:
		QtCore, QtGui, Qt, qapp = _init_qt(True)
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
