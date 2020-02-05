import os, sys, time
import logging

import logview3
from qshot.qt import QtGui, QtGui, QtCore

# PySide2 support not implemented yet
##os.environ['FORCE_PYQT4'] = 'PyQt4'
logging.getLogger('pyqode').setLevel(666)

def main(exec_=True):
	qapp = QtGui.QApplication([])
	window = logview3.MainWindow()
	window.resize(900, 600)
	if QtGui.DARKSCHEME:
		import qshot.qt.style as style
		extraStyle = """
	        QWidget{
	            background-color: rgb(60, 60, 60);}
	        QPlainTextEdit{
	            background-color: rgb(60, 60, 60);
	            color:rgb(100, 100, 100);}"""
		style.applyStyle('qshot', appendCss=extraStyle)

	window.show()

	import qshot.qt.qthelpers as qth
	qth.addWidgetToolTips(window)

	if exec_:
		qapp.exec_()

if __name__=='__main__':
	main()