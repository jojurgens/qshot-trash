import os, sys, time
import logging

import logview3
from qshot.qt import QtGui, QtGui, QtCore

def main(exec_=True):
	qapp = QtGui.QApplication([])
	window = logview3.MainWindow()
	window.resize(900, 600)
	if logview3.SHOTGUN_STYLE:
		import qshot
		from qshot import Path
		toolkit_std_dark = Path(qshot.ROOT+r"\qt\tank\toolkit_std_dark.css").read()
		qapp.setStyleSheet(toolkit_std_dark)
	elif logview3.DARK_STYLE:
		import qshot.qt.style as style
		extraStyle = """
	        QWidget{
	            background-color: rgb(60, 60, 60);}
	        QPlainTextEdit{
	            background-color: rgb(60, 60, 60);
	            color:rgb(100, 100, 100);}"""
		style.applyStyle('qshot', appendCss=extraStyle)

	window.show()
	if exec_:
		qapp.exec_()
	else:
		return window

if __name__=='__main__':
	main()