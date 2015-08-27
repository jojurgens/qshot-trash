
import os, sys, time, socket
from qshot.qt import QtCore, QtGui, Qt
import qshot
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

SPLASHES = {
	    'wolf': {
	        'path': r"C:\qvisten_pipeline\qshot\splashscreens\qshot_2.4-wolf.jpg",
	        'versionColor': (222,222,222),
	        'titleOffsetX': 12,
	        'titleOffsetY': 1,
            'messageAlign': QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft,
            'messageColor': (166,166,166),
            'fontSize':     11
	    },
	    'plunkert': {
	        'path': r"C:\qvisten_pipeline\qshot-dev\splashscreens\uncles\spur.typepad.com dave plunkert.jpg",
	        'versionColor': (222,222,222),
	        'titleOffsetX': 90,
	        'titleOffsetY': 0,
            'messageAlign': QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft,
            'messageColor': (166,166,166),
            'fontSize':     11
	    },
	    'pig': {
	        'path': r"C:\qvisten_pipeline\qshot_beta\splashscreens\qshot_2.4.jpg",
	        'versionColor': (22,22,22),
	        'titleOffsetX': 20,
	        'titleOffsetY': 20,
            'messageAlign': QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft,
            'messageColor': (166,166,166),
            'fontSize':     12
	    },

	    '24': {
	        'path': r"C:\qvisten_pipeline\qshot_beta\splashscreens\qshot_2.4.jpg",
	        'versionColor': (250,250,1),
            'drawLogo': False,
	        'titleOffsetX': 20,
	        'titleOffsetY': 20,
            'messageAlign': QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft,
            'messageColor': (250,250,1),
            'fontSize':     11
	    }
	}
X = SPLASHES['24']

# todo __main__ hack here to avoid Sphinx, or make this a function

SPLASH = None
#NO_SPLASHSCREEN = any([x.lower() in sys.executable.lower() for x in ('maya','nuke','hiero', 'rv')])
NO_SPLASHSCREEN = getattr(qshot, 'NO_SPLASHSCREEN', False)

if NO_SPLASHSCREEN:# or 'python' not in qshot.EXECUTABLE:
	class Splash(object):
		VISIBLE = False
		def __init__(self, *x):
			self.time_passed = None
		def showMessage(self, message, really_show=False):
			return
##			# add time passed since LAST record was added
##			tm = time.time()
##			time_passed = ''
##			if self.time_passed:
##				time_passed = '%s' % str(round(tm-self.time_passed, 4))
##			else:
##				time_passed = '0'
##			self.time_passed = tm
##			print('   '+message+' - '+time_passed)
		def hide(self):
			pass
	SPLASH = Splash()


else:
	if 'python' in qshot.EXECUTABLE:
		app = QtGui.QApplication.instance() or QtGui.QApplication([])
	VERSION_COLOR = (44,44,44)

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
<<<<<<< HEAD
				super(Splash, self).showMessage(message, X['messageAlign'],
				                                QtGui.QColor(*X['messageColor']))
=======
				super(Splash, self).showMessage(message, 
								                QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, 
								                QtCore.Qt.gray)
>>>>>>> 2_3_3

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
<<<<<<< HEAD
			pen = QtGui.QPen(QtGui.QColor(*X['versionColor']))
=======
			pen = QtGui.QPen(QtGui.QColor(239,228,200))
>>>>>>> 2_3_3
			painter.setPen(pen)
			font = QtGui.QFont()#'Arial')
			font.setPixelSize(X['fontSize'])
			painter.setFont(font)

			r = self.rect()
			x,y,w,h = r.x(), r.y(), self.width(), self.height()
<<<<<<< HEAD

			# paint qshot version
			painter.drawText(x + w - 70, y + h -15,  65, 15,
		                     Qt.AlignRight | Qt.AlignTop, qshot.__detailed_version__)
			#painter.end()
			if X.get('drawLogo') is not False:
				font = QtGui.QFont('Verdana')
				font.setPixelSize(20)
				font.setBold(True)
				painter.setFont(font)
				painter.drawText(x + X['titleOffsetX'], y + X['titleOffsetY'],  222, 222,
					             Qt.AlignLeft | Qt.AlignTop, 'Qshot')
=======
			#painter.drawText(x + w - 80, y + h -15,  75, 15,
		    #                 Qt.AlignRight | Qt.AlignTop, qshot.__detailed_version__)
			painter.drawText(x + w - 80, y + 5,  75, 15,
		                     Qt.AlignRight | Qt.AlignTop,
						     qshot.__detailed_version__.replace('_',' '))
>>>>>>> 2_3_3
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
<<<<<<< HEAD
		_splash_pix = QtGui.QPixmap(X['path'])
##		f = 'qshot_2.4.jpg'
##		if os.path.exists(r"C:\qvisten_pipeline\qshot-dev\splashscreens\\"+f):
##			_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\splashscreens\\"+f)
##		elif os.path.exists(r"C:\qvisten_pipeline\qshot\splashscreens\\"+f):
##			_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\\"+f)
##		else:
##			_splash_pix = QtGui.QPixmap()
=======
		f = 'qshot_2.5.jpg'
##		if qshot.LOCATION == 'grini' \
##		   or socket.gethostname().lower() in ('sm01','sm05','sm06','sm04','smunit11','stasjon76','stasjon70','stasjon56'):
##			f = 'wagner.jpg'
		if os.path.exists(r"C:\qvisten_pipeline\qshot-dev\splashscreens\\"+f):
			_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot-dev\splashscreens\\"+f)
		elif os.path.exists(r"C:\qvisten_pipeline\qshot\splashscreens\\"+f):
			_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\\"+f)
		else:
			_splash_pix = QtGui.QPixmap()
>>>>>>> 2_3_3

	#_splash_mask = QtGui.QPixmap(qshot.rootdir_qshot_releases + '/splash/mask.png')

	SPLASH = Splash(_splash_pix)
	#SPLASH.setMask(_splash_pix.mask())
	SPLASH.show()
	if 'python' in qshot.EXECUTABLE:
		app.processEvents()
		app.SPLASH_SCREEN_FUCK = True
