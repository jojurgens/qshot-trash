
import os, sys, time, socket
from qshot.qt import QtCore, QtGui, Qt
import qshot
from _qshot_core import _SPLASHCREEN_FILENAME
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

try:
	import qshot_deploy
except:
	qshot_deploy = None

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
				super(Splash, self).showMessage(message,
								                QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft,
								                QtCore.Qt.white)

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
			painter.setRenderHint(painter.Antialiasing)
			pen = QtGui.QPen(QtGui.QColor(255,255,255))
			painter.setPen(pen)
			font = QtGui.QFont('Arial')
			font.setBold(True)
			font.setPixelSize(11)
			painter.setFont(font)

			r = self.rect()
			x,y,w,h = r.x(), r.y(), self.width(), self.height()
			painter.drawText(x + w - 80, y + h -15,  75, 15,
			                 Qt.AlignRight | Qt.AlignBottom, qshot.__detailed_version__)
##			painter.drawText(x + w - 150, y + 5,  145, 15,
##						     Qt.AlignRight | Qt.AlignTop,
##						     "2.5.3 Beta 2")

			import database_config
			if database_config.mysql_test_database:
				painter.drawText(x + w - 80, y + h -15,  75, 15,
					             Qt.AlignLeft | Qt.AlignTop,
					             'test db')
			y += -30

			path = __file__.replace('\\','/')
			dev = ''
			if 'qshot/qshot/' in path:
				pass
			else:
				from qshot import Path
				dev = Path(qshot.ROOT).up(1).name.replace('qshot-','')
				painter.drawText(x + w - 80, y + h,  75, 15,
					             Qt.AlignRight | Qt.AlignTop,
					             dev)

			painter.end()

		def hideEvent(self, event):
			super(Splash, self).hideEvent(event)
			self.__class__.VISIBLE = False

	_splash_pix = None
	RANDOM_SPLASH = False
	if RANDOM_SPLASH:
		import qshot, socket

		try:
			from qshot import Path
			#splashes = Path(qshot.ROOT_PACKAGE+'/splashscreens/test').files('*.jpg')
			splashes = Path(r'C:\qvisten_pipeline\qshot\qshot\splashscreens\\new').files('*.jpg')
			from random import randint
			_splash_pix = QtGui.QPixmap(splashes[randint(0,len(splashes)-1)])
		except:
			pass

	if not _splash_pix:
		f = _SPLASHCREEN_FILENAME

		if qshot_deploy:
			splashdir = qshot_deploy.SPLASHSCREENS + '/'
		else:
			splashdir = r'C:/qvisten_pipeline/qshot/qshot/splashscreens/'

		if os.path.exists(splashdir+filename):
			splash_pix = QtGui.QPixmap(splashdir+filename)
		else:
			splash_pix = QtGui.QPixmap(r"C:/qvisten_pipeline/qshot/2splashscreens/"+filename)

		if os.path.exists(splashdir+f):
			_splash_pix = QtGui.QPixmap(splashdir+f)
		elif os.path.exists(splashdir+f):
			_splash_pix = QtGui.QPixmap(splashdir+f)
		else:
			_splash_pix = QtGui.QPixmap()

	SPLASH = Splash(_splash_pix)
	#SPLASH.setMask(_splash_pix.mask())
	SPLASH.show()
	app.processEvents()

	app.SPLASH_SCREEN_FUCK = True