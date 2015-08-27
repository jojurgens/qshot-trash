# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot.qt import QtGui
import thumbnail_widget

if __name__=='__main__':
	app = QtGui.QApplication([])
	widget = thumbnail_widget.main(None)
	#widget.layout().addWidget(QtGui.QLabel('Try to make your selection as sq'))
	widget.show()
	app.exec_()