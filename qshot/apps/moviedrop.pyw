import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import qshot
from qshot.qt import QtGui, QtCore, Qt

if __name__=='__main__':
	qapp = QtGui.QApplication([])

	class Splash(QtGui.QSplashScreen):
		def showMessage(self, message):
			super(Splash, self).showMessage(message, QtCore.Qt.AlignBottom|QtCore.Qt.AlignLeft, QtCore.Qt.blue)
	_splash_pix = QtGui.QPixmap(r"C:\qvisten_pipeline\qshot\splashscreens\moviedrop.jpg")

	SPLASH = Splash(_splash_pix)#, QtCore.Qt.WindowStaysOnTopHint)
	SPLASH.show()

	qshot.NO_SPLASHSCREEN = True

	import qshot.qt.darkscheme as scheme
	import qshot.apps.moviedrop.moviedrop as mdrp

	gui = mdrp.MovieDrop()
	def prant(x):
		print 'SNABEL', x
	gui.snabel.connect(prant)
	scheme.applyScheme(gui)
	gui.show()
	SPLASH.hide()
	gui.scan([u'O:/AK 381 gb/AK Herman Final 183g/G/HH_Production/footage/q015.0/comp/q015.0_s007_elephant_image_sequence/q015.0_s007_elephant.25106.jpg',
	          r'C:\QVISTEN\solan2\footage\q002.0\shots\q002.0_s001.0'])
	gui.scan([r'N:\knutsen\footage\q002.0\shots\q002.0_s001.0\output_render\main-v003'])
	sys.exit(qapp.exec_())