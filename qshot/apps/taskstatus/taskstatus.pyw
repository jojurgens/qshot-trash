# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp,time
if __name__=='__main__':
	x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot':
		x = os.path.dirname(x)
	startup = imp.load_module('startup', *imp.find_module('startup', [x]))
	startup.startup()
	del(imp, startup)
# ------------------------------------------------------------------------------


from qshot.qt import QtGui, QtCore, Qt, set_windows_app_id
from qshot import Path

_splashscreen = None
if __name__=='__main__':
	qapp = QtGui.QApplication([])
	try:
		_splash_pix = QtGui.QPixmap(Path(__file__).parent.parent / 'task_status.png')
		_splashscreen = QtGui.QSplashScreen(_splash_pix)
		_splashscreen.showMessage('Task Status', QtCore.Qt.AlignTop|QtCore.Qt.AlignRight,
		                          QtCore.Qt.black)
		_splashscreen.show()
	except:
		pass


import qshot.apps.taskstatus.gui as gui
import qshot.qt.darkscheme as scheme

if __name__=='__main__':
	def on_selection_changed(*x):
		print 'SELECTION CHANGED', x
	window = gui.main()
	scheme.applyScheme(window)
	window.show()
	window._windowShown.connect(lambda: _splashscreen.hide())
	qapp.exec_()
