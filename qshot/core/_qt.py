"""
Set the default Qt version. This will be switched automatically to PySide
inside Maya/Nuke when Qt is imported. To force using PySide with standalone
Python, change this here
"""
import sys, time, os
ROOTDIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

_executable = sys.executable.lower()
QT_VERSION = 'PyQt5' if 'qt5' in _executable else 'PyQt4'

if _executable.endswith('rv.exe'): # os.name!
	import qshot_rv.rv_gui # ...rv\plugins\Python\qshot_rv\rv_qshot.py
	QT_VERSION = qshot_rv.rv_gui.QT_VERSION

elif any([x in _executable for x in ('maya2017', 'maya2018', 'nuke11')]):
	QT_VERSION = 'PySide2'

elif any([x in _executable for x in ('MAYA SCHMAYA', 'hiero', 'nuke')]):
	QT_VERSION = 'PySide'

_PYQT    = QT_VERSION.startswith('PyQt')
_PYQT4   = QT_VERSION=='PyQt4'
_PYQT5   = QT_VERSION=='PyQt5'
_PYSIDE  = QT_VERSION.startswith('PySide')
_PYSIDE1 = QT_VERSION=='PySide'
_PYSIDE2 = QT_VERSION=='PySide2'
_QT5 = _PYQT5 or _PYSIDE2

MAYA = 'maya' in _executable
del(_executable)



def _init_qt(get_qt_modules=False):
	"""
	Quick and dirty way of importing the correct version of Qt. This is
	currently only used by show_spalshscreen(), so that we can show it as
	quickly as possible after startup, without having to load all of qshot.qt.
	Probably redundant
	"""
	tm = time.time()
	if QT_VERSION=='PyQt4':
		try:
			import sip
			sip.setapi(u'QDate', 2)
			sip.setapi(u'QDateTime', 2)
			sip.setapi(u'QString', 2)
			sip.setapi(u'QTextStream', 2)
			sip.setapi(u'QTime', 2)
			sip.setapi(u'QUrl', 2)
			sip.setapi(u'QVariant', 2)
		except:
			# Let's just asume this has already been done; it will fail soon enough otherwise
			pass
		from PyQt4 import QtCore, QtGui
		QtWidgets = QtGui
	elif QT_VERSION=='PyQt5':
		from PyQt5 import QtCore, QtGui, QtWidgets
	elif QT_VERSION=='PySide2':
		from PySide2 import QtCore, QtWidgets, QtGui
	else:
		from PySide import QtCore, QtGui
		QtWidgets = QtGui
	Qt = QtCore.Qt

	qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
	if get_qt_modules:
		return QtCore, QtGui, Qt, qapp
	return qapp


class _SplashScreenDummy:
	VISIBLE = False
	def showMessage(self, *x, **xx): pass
	def show(self, *x, **xx): pass
	def hide(self, *x, **xx): pass

SPLASHSCREEN = _SplashScreenDummy()

def show_splashscreen(filename='qshot_3.0.jpg'):
	with open(ROOTDIR+'/version.txt', 'r') as f:
		_text = f.read().split('\n')
		version	 = _text[0]
		detailed_version  = _text[1]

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
					             detailed_version)
				y += 17
			else:
				painter.drawText(x + w - 80, y + h -15,  75, 15,
					             Qt.AlignRight | Qt.AlignBottom, detailed_version)
				y -= 30

			import database_config
			if database_config.mysql_test_database:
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
	if filename=='qshot_2.6.6.jpg' \
	   and QtGui.QDesktopWidget().screenGeometry().width() < 2000:
		splash_pix = splash_pix.scaled(600, 700,
		                               Qt.KeepAspectRatio, Qt.SmoothTransformation)
	if filename=='qshot_2.6.8.jpg' \
	   and QtGui.QDesktopWidget().screenGeometry().width() < 2000:
		splash_pix = splash_pix.scaled(550, 668,
		                               Qt.KeepAspectRatio, Qt.SmoothTransformation)
	SPLASH = Splash(splash_pix)
	SPLASH.show()

	if 'python' in sys.executable:
		qapp = QtGui.QApplication.instance() or QtGui.QApplication([])
		qapp.processEvents()
		qapp.SPLASH_SCREEN_FUCK = True

	global SPLASHSCREEN
	SPLASHSCREEN = SPLASH
	return SPLASH

def _show_splashscreen(filename='qshot3.0.jpg'):
	QtCore, QtGui, Qt, qapp = _init_qt(True)
	SPLASH = None
	if '\\' in filename	or '/' in filename:
		splash_pix_path = filename
	else:
		splash_pix_path = r'%s\splashscreens\%s' % (ROOTDIR, filename)
	#print os.path.exists(splash_pix_path), splash_pix_path

	splash_pix = QtGui.QPixmap(splash_pix_path)
	SPLASH = QtGui.QSplashScreen(splash_pix)
	SPLASH.show()

	QtGui.QApplication.processEvents()
	return qapp, SPLASH

def _showSplashScreenMessage(msg, really_show=False):
	if SPLASHSCREEN:
		SPLASHSCREEN.showMessage(msg, really_show)


_BACKGROUND_IMPORTS = False
def background_import():
	"""
	Connect to the database and import Qshot and Qload in a QThread,
	for slightly faster loading in Maya"""
	from qshot.qt import QtGui,Qt,QtCore
	class BackgroundImportThread(QtCore.QThread):
		def run(self):
			self.tm_total = time.time()
			self.tm = time.time()
			import qshot
			self._print_time(qshot)
			import qshot.api
			self._print_time(qshot.api)
			import qshot.application
			self._print_time(qshot.application)
			import qshot.gui.main
			self._print_time(qshot.gui.main)
			import qshot.apps.published.published_window as pub
			self._print_time(pub)

			qshot.api.execute('SHOW PROCESSLIST')
			print ('Qshot background import - API CONNECT: {0:<5} {1:<5}'
			       .format(str(round(time.time()-self.tm,3)).rjust(5),
			               '(%s)'%round(time.time()-self.tm_total,3)))

			print ('Qshot background import - TOTAL TIME: {1:<5}'
			       .format(str(round(time.time()-self.tm,3)).rjust(5),
			               '(%s)'%round(time.time()-self.tm_total,3)))

		def _print_time(self, x):
			print 'Qshot background import: {0:<5} {1:<5} {2}'.format(str(round(time.time()-self.tm,3)).rjust(5),
			                                         '(%s)'%round(time.time()-self.tm_total,3),
			                                         x)
			#time.sleep(5)
			self.tm = time.time()

	global _BACKGROUND_IMPORTS
	if not _BACKGROUND_IMPORTS:
		thread = BackgroundImportThread()
		thread.start()
		_BACKGROUND_IMPORTS = True
		return thread




if __name__=='__main__':
	from qshot.qt import QtGui,Qt,QtCore
	qapp = QtGui.QApplication([])
	#widget = QtGui.QWidget()
	#widget.show()
	print 123
	thread = background_import()
	thread2 = background_import()
	print 234
	qapp.exec_()
