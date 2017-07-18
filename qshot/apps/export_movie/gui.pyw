import os, sys, time
from socket import gethostname

import gui
import qshot
from qshot.qt import QtCore, QtGui

class SwallowStdOut:
	def write(self, string):
		pass
	def close(self):
		pass
	def flush(self):
		pass



if __name__=='__main__':
	import _qshot_core
	import qshot
	class BoffaBoffa(_qshot_core.Application):
		__id__ = ('qScripts','asdfasdf%s' % qshot.__version__)
	APPX = BoffaBoffa()

	SPLASH = None
##	if not any([x.lower() in sys.executable.lower() for x in ('maya','nuke','hiero')]):
##		qapp = QtGui.QApplication([])
##
##		_splash_pix = QtGui.QPixmap(os.path.dirname(__file__) + '/splash.png')
##
##		SPLASH = QtGui.QSplashScreen(_splash_pix)
##		SPLASH.setMask(_splash_pix.mask())
##		SPLASH.show()
##		qapp.pro2cessEvents()
##
##		qapp.SPLASH_SCREEN_FUCK = True


	try:
		logdir = os.path.join(qshot.__file__.lower().split('qscripts_')[0],  'logs')
		if not os.path.exists(logdir):
			os.mkdir(logdir)

		fname =  '%s/moviedrop_%s_%s_%s_%s.txt' %\
			(logdir, qshot.__version__, gethostname(),
			 os.environ.get('USER', os.environ.get('USERNAME')),
			 time.strftime("%Y-%m-%d %I-%M%p"))

		sys.stdout = SwallowStdOut()
		sys.stderr = open(fname, 'a')
	except:
		pass

	gui.main(SPLASH, APPX=APPX)
	#gui.motif()
