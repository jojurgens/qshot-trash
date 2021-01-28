"""
Do main Qt imports and api version setting as early as possible, so that
splashscreen is shown before the rest of Qshot is imported. Importing
``qshot.core`` takes about 0.5 seconds when pyc files don't exist yet - and
since we're really into premature optimization, that's way too long to wait
for the splashscreen)

This script chooses which version of Qt to use. The default is PyQt4, but
this is switched automatically to PySide in Rv, and PySide2 inside Maya,
Nuke, Houdini etc. To force a different Qt version with standalone Python,
set QSHOT_QT_VERSION environment variable.
"""
from __future__ import print_function
import os, sys, time

try:
	import qshot_deploy
except ImportError as err:
	qshot_deploy = None

_PRINT_TIMING = True

_ataTurkSplash = ('yaprak.morali', 'are.austnes', 'jo.jurgens')
_haventSelectedTillitsvalgtYet = [                                                                                                                                                                                                                                                                                
	'borja.veganzones', 
	'David.Beer',
	'frode.mohrsen',
	'Henrik.Dyrkorn',
	'Henrik.Linnes',
	'Juilja.Scura',
	'Julian.Santiago',
	'Kristian.Karijord',
	'Lars-Petter',
	'Mads.Ringdal',
	'martin.aaberge',
	'morten.overlie',
	'randi.vedeld',
	'raymond.kreppene',
	'steven',
	'William.Avgerinos']

if any([x.lower() in os.getenv('USERNAME').lower() for x in _haventSelectedTillitsvalgtYet]):
	_SPLASHSCREEN_PATH = 'qshot_beta.png'
elif os.getenv('USERNAME').lower() in _ataTurkSplash:
	_SPLASHSCREEN_PATH = 'qshot_2.3.5a.jpg'
else:
	_SPLASHSCREEN_PATH = 'qshot_2.6.7.jpg'

def set_qt_globals(qt_version= os.getenv('QSHOT_QT_VERSION', 'PyQt4')):
	"""
	Chooses which version of Qt to use. The default is PyQt4, but this is
	switched automatically to PySide when running in Rv, and PySide2 in Maya,
	Nuke, Houdini etc.
	"""
	import sys, time, os

	if any([x in sys.executable.lower() for x in ('maya', 'nuke', 'houdini', 'rv')]):
		qt_version = 'PySide2'

	if qt_version=='PyQt4':
		try:
			import PyQt4
		except ImportError:
			# Fallback to PySide if PyQt4 not available
			try:
				import PySide
				qt_version = 'PySide'
			except ImportError:
				qt_version = 'PySide2'

	pyqt    = qt_version.startswith('PyQt')
	pyqt4   = qt_version=='PyQt4'
	pyqt5   = qt_version=='PyQt5'
	pyside1 = qt_version=='PySide'
	pyside2 = qt_version=='PySide2'
	pyside  = pyside1 or pyside2
	qt5     = pyqt5 or pyside2

	if qt_version =='PySide2':
		# Strange PySide2 behaviour - it must be imported before (most) other modules
		# Not sure if this is still an issue (2018-11-08)
		from PySide2 import QtCore, QtWidgets, QtGui

	return (qt_version,
            pyqt,
            pyqt4,
            pyqt5,
            pyside1,
            pyside2,
            pyside, qt5)

def startup(applyStyle='', getQtModules=False):
	"""
	Quick and dirty way of importing the correct version of Qt. This is
	currently only used by show_splashscreen(), so that we can show it as
	quickly as possible after startup, without having to load all of qshot.qt.
	Probably redundant
	"""
	import _qshot_bootstrap
	QT_VERSION = _qshot_bootstrap.QT_VERSION

	# # SYS.ARGV DISABLED! @93483027u
	## parsed_args = _qshot_bootstrap.parse_args()
	# Need to figure out way of dealing with unknown args. Using parser.parse_known_args()
	# fails when flag starts with -h
	##if applyStyle=='':
	##	applyStyle = _qshot_bootstrap.parse_args()['style']

	tm = time.time()

	if QT_VERSION=='PyQt4':
		try:
			import PyQt4
		except ImportError:
			QT_VERSION = _qshot_bootstrap.QT_VERSION = 'PySide2'
	if QT_VERSION=='PyQt4':
		try:
			import sip
			for thing in ('QDate', 'QDateTime', 'QString', 'QTextStream',
		                  'QTime', 'QUrl', 'QVariant'):
				sip.setapi(thing, 2)
		except:
			# Let's just assume this has already been done - Qt will fail soon enough otherwise
			pass
		from PyQt4 import QtCore, QtGui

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

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])

	if applyStyle:
		tm = time.time()
		import qshot.qt.style
		qshot.qt.style.applyStyle(applyStyle, QT_VERSION)
		if _PRINT_TIMING:
			print('IMPORT QSHOT.QT {0:.2f}'.format(time.time()-tm))

	if getQtModules:
		return QtCore, QtGui, QtCore.Qt, qapp

	return qapp

# -----------------------------------------------------------------------------

class _SplashScreenDummy:
	VISIBLE = False
	def showMessage(self, *x, **xx): pass
	def show(self, *x, **xx): pass
	def hide(self, *x, **xx): pass
	def deleteLater(self): pass


SPLASHSCREEN = _SplashScreenDummy()

def show_qshot_splashscreen(filename=_SPLASHSCREEN_PATH, qshot_version='', applyStyle='qshot'):
	tm = time.time()
	from _qshot_bootstrap import QT_VERSION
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
			if qshot_deploy and qshot_deploy.QSHOT3_MASTER not in path:
				dev_version = os.path.split(os.path.dirname(__file__))[-1]
				if TEXT_TOP:
					painter.drawText(x + w - 80, y,  75, 15,
                                     Qt.AlignRight | Qt.AlignTop,
                                     dev_version)
				else:
					painter.drawText(x + w - 80, y+h,  75, 15,
                                     Qt.AlignRight | Qt.AlignBottom,
                                     dev_version)
			painter.end()

		def showEvent(self, event):
			super(Splash, self).showEvent(event)
			self.__class__.VISIBLE = True

		def hideEvent(self, event):
			super(Splash, self).hideEvent(event)
			self.__class__.VISIBLE = False

	if qshot_deploy:
		splashdir = qshot_deploy.SPLASHSCREENS + '/'
	else:
		splashdir = os.path.dirname(__file__) + '/splashscreens/'
	if os.path.exists(splashdir+filename):
		splash_pix = QtGui.QPixmap(splashdir+filename)
	else:
		splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\\"+filename)

	# Resize the image if needed
	screen = QtGui.QDesktopWidget().screenGeometry()
	if QtGui.QDesktopWidget().screenGeometry().width() < 2000:
		splash_pix = splash_pix.scaled(500, 600,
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
	from _qshot_bootstrap import _PYSIDE2
	SPLASH = None
	if '\\' in filename	or '/' in filename:
		splash_pix_path = filename
	else:
		splash_pix_path = r'%s\splashscreens\%s' % (os.path.dirname(__file__), filename)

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

##if QT_VERSION=='PySide2':
##	os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = r'C:\Python27-PySide2-Jupyter\Library\plugins\platforms'
