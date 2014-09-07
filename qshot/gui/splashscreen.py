import os, sys, time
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
				super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.white)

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
			pen = QtGui.QPen(QtGui.QColor(240,240,240))
			#pen = QtGui.QPen(QtGui.QColor(40,40,40))
			painter.setPen(pen)

			font = QtGui.QFont('Arial')
			painter.setFont(font)

			r = self.rect()
			x,y,w,h = r.x(), r.y(), self.width(), self.height()
			painter.drawText(x + w - 50, y + h -15,  45, 15,
		                     Qt.AlignRight | Qt.AlignBottom, qshot.__version_string__)
			painter.end()

		def hideEvent(self, event):
			super(Splash, self).hideEvent(event)
			self.__class__.VISIBLE = False


##	if os.path.exists(r"C:\qvisten_pipeline\qshot\splashscreens\qshot_2.2.jpg"):
##		_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\qshot_2.2.jpg")
##	elif os.path.exists(r"C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_2.2.jpg"):
##		_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_2.2.jpg")
##	else:
	_splash_pix = QtGui.QPixmap(r"S:\pipeline\qscripts\qscripts_current\qscripts\packages\qshot\qshot_2_2\splashscreens\qshot_2.2x.jpg")
	if os.path.exists(r"C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_2.3.jpg"):
		_splash_pix = QtGui.QPixmap("C:\qvisten_pipeline\qshot-dev\splashscreens\qshot_2.3.jpg")

	#_splash_mask = QtGui.QPixmap(qshot.rootdir_qshot_releases + '/splash/mask.png')

	SPLASH = Splash(_splash_pix)
	#SPLASH.setMask(_splash_pix.mask())
	SPLASH.show()
	app.processEvents()

	app.SPLASH_SCREEN_FUCK = True