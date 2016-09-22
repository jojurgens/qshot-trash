import os,sys
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------
import qshot
from qshot.qt import QtGui
from qshot.qt.tank.thumbnail_widget import main



if __name__=='__main__':
	#rollbar = qshot.attach_rollbar()
	#print rollbar
	qapp = QtGui.QApplication([])
	widget = main(None)
	#widget.layout().addWidget(QtGui.QLabel('Try to make your selection as sq'))
	widget.show()
	qapp.exec_()