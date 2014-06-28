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

"""Item Loader"""

try:
	import sip
	from PyQt4 import QtGui, QtCore
	IS_PYQT = True
except ImportError:
	from PySide import QtGui, QtCore
	IS_PYQT = False


class LoaderThread(QtCore.QThread):
	def __init__(self, func, parent=None):
		super(LoaderThread, self).__init__(parent)

		self._model = None
		self._func = func

	def setModel(self, model):
		self._model = model

	def __len__(self):
		"""Returns how much of the long name to trim"""
		return 0

	def run(self):
		return True