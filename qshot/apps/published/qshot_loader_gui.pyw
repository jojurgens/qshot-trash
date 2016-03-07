import os, sys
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
	qshot.NO_SPLASHSCREEN = True
	try:
		_splash_pix = QtGui.QPixmap(qshot.ROOT_PACKAGE +'/splashscreens/qshot_loader.jpg')
		_splashscreen = QtGui.QSplashScreen(_splash_pix)
		_splashscreen.showMessage('Fuck Diddle Diddle', QtCore.Qt.AlignBottom|QtCore.Qt.AlignRight,
	                             QtCore.Qt.white)
		_splashscreen.show()
	except:
		pass

	import published_window
	window = published_window.APP()
	#print 'Showed Publish window in %s seconds' % round(time.time()-_TM, 3)
	sys.exit(qapp.exec_())