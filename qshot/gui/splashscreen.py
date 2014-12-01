import os, sys, time, socket
from qshot.qt import QtCore, QtGui, Qt
import qshot
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)


# todo __main__ hack here to avoid Sphinx, or make this a function

SPLASH = None
NO_SPLASHSCREEN = any([x.lower() in sys.executable.lower() for x in ('maya','nuke','hiero', 'rv')])

if NO_SPLASHSCREEN or not hasattr(QtGui, 'SHOW_SPLASHSCREEN'):
	class Splash(object):
		VISIBLE = False
		def showMessage(self, message, *x, **xx):
			pass#prinxt message
		def hide(self):
			pass
	SPLASH = Splash()


else:
	app = QtGui.QApplication([])

	class Splash(QtGui.QSplashScreen):
		__info = loggers.register_logger(_LOGNAME+'.Splash').info
		VISIBLE = True
		def __init__(self, parent):
			super(Splash, self).__init__(parent)
			self.__info('CLEAR_LOGVIEW!')
			self.time_passed = None
			#self.setAttribute(QtCore.Qt.WA_TranslucentBackground)

		def showMessage(self, message, really_show=False):

			if really_show:
				super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.gray)

			# add time passed since LAST record was added
			tm = time.time()
			time_passed = ''
			if self.time_passed:
				time_passed = '%s' % str(round(tm-self.time_passed, 4))
			else:
				time_passed = '0'
			self.time_passed = tm

			self.__info(message+' - '+time_passed)

		def paintEvent(self, event):
			super(Splash, self).paintEvent(event)
			painter = QtGui.QPainter(self)
			painter.setRenderHint( painter.Antialiasing )
			pen = QtGui.QPen(QtGui.QColor(252,252,252))
			painter.setPen(pen)

			font = QtGui.QFont('Arial')

			painter.setFont(font)

			r = self.rect()
			x,y,w,h = r.x(), r.y(), self.width(), self.height()
			painter.drawText(x + w - 50, y + h -15,  45, 15,
		                     Qt.AlignRight | Qt.AlignTop, qshot.__version_string__)
			painter.end()

		def hideEvent(self, event):
			super(Splash, self).hideEvent(event)
			self.__class__.VISIBLE = False

	RANDOM_SPLASH = False
	if RANDOM_SPLASH:
		try:
			from qshot import Path
			splashes = Path(qshot.ROOT_PACKAGE+'/splashscreens/test').files('*.jpg')
			from random import randint
			_splash_pix = QtGui.QPixmap(splashes[randint(0,len(splashes)-1)])
		except:
			if os.path.exists(r"C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_2.3.4.jpg"):
				_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_2.3.4.jpg")
			elif os.path.exists(r"C:\qvisten_pipeline\qshot\splashscreens\qshot_2.3.4.jpg"):
				_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\qshot_2.3.4.jpg")
	else:
		if os.path.exists(r"C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_2.3.4.jpg"):
			_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_2.3.4.jpg")
		elif os.path.exists(r"C:\qvisten_pipeline\qshot\splashscreens\qshot_2.3.4.jpg"):
			_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\qshot_2.3.4.jpg")
		else:
			_splash_pix = ''

	#_splash_mask = QtGui.QPixmap(qshot.rootdir_qshot_releases + '/splash/mask.png')

	SPLASH = Splash(_splash_pix)
	#SPLASH.setMask(_splash_pix.mask())
	SPLASH.show()
	app.processEvents()

	app.SPLASH_SCREEN_FUCK = True