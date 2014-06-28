#Copyright (c) 2012 Brett Dixon

#Permission is hereby granted, free of charge, to any person obtaining a copy of
#this software and associated documentation files (the "Software"), to deal in
#the Software without restriction, including without limitation the rights to use,
#copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the
#Software, and to permit persons to whom the Software is furnished to do so,
#subject to the following conditions:

#The above copyright notice and this permission notice shall be included in all
#copies or substantial portions of the Software.

#THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS
#FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
#COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
#IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
#WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

"""Examples with diffrent loaders"""

import os
import sys

try:
	import sip
	sip.setapi('QString', 2)
	sip.setapi('QVariant', 2)
	from PyQt4 import QtGui, QtCore
	IS_PYQT = True
except ImportError:
	from PySide import QtGui, QtCore
	IS_PYQT = False

from omnibar import Omnibar
from file_loader import FileLoader
from p4_loader import PerforceLoader


def func(filepath):
	"""Test function for demo"""
	os.system('"%s"' % filepath)

def debug():
	loader = FileLoader(
		r'C:\tmp',
		'*.tif',
		func,
	)

	p4loader = PerforceLoader(
		'//depot',
		r'c:\tmp',
		'.mb',
		func,
	)
	app = QtGui.QApplication(sys.argv)
	win = QtGui.QMainWindow()
	central = QtGui.QWidget(win)
	layout = QtGui.QVBoxLayout(central)
	win.setCentralWidget(central)
	omnibar = Omnibar(
		loader,
		custom=[('mycmd', 'some description', 'from pprint import pprint;pprint("xxx")')],
		parent=win
	)
	view = QtGui.QListView(win)
	view.setModel(omnibar._proxy)

	layout.addWidget(omnibar)
	layout.addWidget(view)

	win.show()

	sys.exit(app.exec_())

def main():
	loader = FileLoader(
		r'C:\tmp',
		'*.tif',
		func,
	)

	p4loader = PerforceLoader(
		'//depot',
		r'c:\tmp',
		'.mb',
		func,
	)
	app = QtGui.QApplication(sys.argv)
	omnibar = Omnibar(
		loader,
		custom=[('mycmd', 'some description', 'from pprint import pprint;pprint("xxx")')],
	)

	omnibar.show()

	sys.exit(app.exec_())


if __name__ == '__main__':
	main()