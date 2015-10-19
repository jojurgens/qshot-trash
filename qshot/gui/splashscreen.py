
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
				super(Splash, self).showMessage(message, 
								                QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, 
								                QtCore.Qt.gray)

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
			pen = QtGui.QPen(QtGui.QColor(239,228,200))
			painter.setPen(pen)
			font = QtGui.QFont('Arial')
			font.setBold(True)
			font.setPixelSize(11)
			painter.setFont(font)

			r = self.rect()
			x,y,w,h = r.x(), r.y(), self.width(), self.height()
			#painter.drawText(x + w - 80, y + h -15,  75, 15,
		#                 Qt.AlignRight | Qt.AlignTop, qshot.__detailed_version__)
			painter.drawText(x + w - 80, y + 5,  75, 15,
						     Qt.AlignRight | Qt.AlignTop,
						     qshot.__detailed_version__.replace('_',' '))
			y += 17
			
			import database_config
			if database_config.mysql_test_database:
				painter.drawText(x + w - 80, y,  75, 15,
					             Qt.AlignRight | Qt.AlignTop,
					             'test db')
				y += 17

			path = __file__.replace('\\','/')
			dev = ''
			if 'qshot/qshot/' in path:
				pass
			else:
				from qshot import Path
				dev = Path(qshot.rootdir).up(1).name.replace('qshot-','')
				painter.drawText(x + w - 80, y,  75, 15,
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
			splashes = Path(qshot.ROOT_PACKAGE+'/splashscreens/test').files('*.jpg')
			from random import randint
			_splash_pix = QtGui.QPixmap(splashes[randint(0,len(splashes)-1)])
		except:
			pass

	if not _splash_pix:
		f = 'qshot_carl.jpg'
##		if qshot.LOCATION == 'grini' \
##		   or socket.gethostname().lower() in ('sm01','sm05','sm06','sm04','smunit11','stasjon76','stasjon70','stasjon56'):
##			f = 'wagner.jpg'
		if os.path.exists(r"C:\qvisten_pipeline\qshot-dev\splashscreens\\"+f):
			_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\splashscreens\\"+f)
		elif os.path.exists(r"C:\qvisten_pipeline\qshot\splashscreens\\"+f):
			_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\\"+f)
		else:
			_splash_pix = QtGui.QPixmap()

	#_splash_mask = QtGui.QPixmap(qshot.rootdir_qshot_releases + '/splash/mask.png')

	SPLASH = Splash(_splash_pix)
	#SPLASH.setMask(_splash_pix.mask())
	SPLASH.show()
	app.processEvents()

	app.SPLASH_SCREEN_FUCK = True