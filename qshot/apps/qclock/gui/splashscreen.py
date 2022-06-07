# https://stackoverflow.com/questions/22423781/using-a-gif-in-splash-screen-in-pyqt

import sys, time
from PyQt4.QtCore import *
from PyQt4.QtGui import *
from multiprocessing import Pool


class MySplashScreen(QSplashScreen):
	def __init__(self, animation):
		# run event dispatching in another thread
		QSplashScreen.__init__(self)
		self.movie = QMovie(animation)
		self.connect(self.movie, SIGNAL('frameChanged(int)'), SLOT('onNextFrame()'))
		self.movie.start()

	@pyqtSlot()
	def onNextFrame(self):
		pixmap = self.movie.currentPixmap()
		self.setPixmap(pixmap)
		self.setMask(pixmap.mask())

# Put your initialization code here
def longInitialization(arg):
	time.sleep(20)
	return 0

if __name__=="__main__":
	app = QApplication(sys.argv)

	splash = MySplashScreen("C:\qvisten_pipeline\QSHOT_DEPLOY-DEV\shared\splashscreens\qclock_buster.gif")
	splash.show()
	app.processEvents()

	# this event loop is needed for dispatching of Qt events
	initLoop = QEventLoop()
	pool = Pool(processes=1)
	pool.apply_async(longInitialization, [1], callback=lambda exitCode: initLoop.exit(exitCode))
	initLoop.exec_()