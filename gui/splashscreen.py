import os, sys, time
from qshot.qt import QtCore, QtGui
import qshot
import qshot.loggers as loggers
_LOGNAME = loggers.get_logname(__file__)

# todo __main__ hack here to avoid Sphinx, or make this a function

print 'SPLASH', sys.executable
SPLASH = None
if any([x.lower() in sys.executable.lower() for x in ('maya','nuke','hiero', 'rv')]):
	class Splash(object):
		def showMessage(self, message, *x, **xx):
			pass#prinxt message
		def hide(self):
			pass
	SPLASH = Splash()
##	class Splash(QtGui.QLabel):
##		def showMessage(self, message):
##			pass
##
##	def mayaWindow():
##		import maya.OpenMayaUI as mui
##		import sip
##		mainWindow = mui.MQtUtil.mainWindow()
##		return sip.wrapinstance(long(mainWindow), QtCore.QObject)
##
##	width = 520
##	height = 371
##	x = (resolution.width() / 2) - (width / 2)
##	y = ((resolution.height() / 2) - (height / 2))
##
##	SPLASH = Splash(mayaWindow())
##	SPLASH.setGeometry(x, y, width, height)
##	SPLASH.setPixmap(QtGui.QPixmap(r"S:\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\splash\qshot_splash_01.png"))
##
##	SPLASH.show()

else:
	app = QtGui.QApplication([])

	class Splash(QtGui.QSplashScreen):
		__info = loggers.register_logger(_LOGNAME+'.Splash').info
		def __init__(self, parent):
			super(Splash, self).__init__(parent)
			self.__info('CLEAR_LOGVIEW!')
			self.time_passed = None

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

	_splash_pix = QtGui.QPixmap(qshot.rootdir_qshot_releases + '/splash/qshot_2.0.png')

	SPLASH = Splash(_splash_pix)
	SPLASH.setMask(_splash_pix.mask())
	SPLASH.show()
	app.processEvents()

	app.SPLASH_SCREEN_FUCK = True