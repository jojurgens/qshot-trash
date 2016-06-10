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
import time
"""
try:
	import sip
	sip.setapi('QString', 2)
	sip.setapi('QVariant', 2)
	from PyQt4 import QtGui, QtCore
	IS_PYQT = True
except ImportError:
	from PySide import QtGui, QtCore
	IS_PYQT = False
"""

from omnibar import Omnibar
from loader import LoaderThread, QtGui, QtCore
from qshot.qt import QtGui, QtCore
import constants

class DataLoader(LoaderThread):
	"""Thread to populate the initial file list"""
	def __init__(self, root='', mask=None, func=None, parent=None):
		super(DataLoader, self).__init__(func, parent)
		self._root = root
		self._mask = mask

	def __len__(self):
		"""Returns how much of the long name to trim"""
		return len(self._root)

	def run(self):
		tm = time.time()
		from qshot.sql.helpers import execute
		assets = execute(("SELECT id, code, name, project_type, agency, client, "
		                  "year, technique, status FROM Project"))
		for ass in assets:
			subject = (ass['name'] or ass['code'])
			item = QtGui.QStandardItem(subject)
			content = str(ass['year']) or ''
			item.setData(subject.lower(), constants.FILTER_ROLE)
			item.setData('{project_type}/{technique} - {year}'.format(**ass),
			             constants.LONG_NAME_ROLE)
			#item.setData('%i <b>%s</b>: %s' % (ass['id'], content, ass['technique']),
			#             constants.LONG_NAME_ROLE)
			#item.setData(self._func, constants.COMMAND_ROLE)

			self._model.appendRow(item)
		print 'got %i in %s' % (len(assets), time.time()-tm)



def main():
	loader = DataLoader()
	qapp = QtGui.QApplication(sys.argv)
	omnibar = Omnibar(None, loader)

	omnibar.setMaximumSize(QtCore.QSize(300,20))
	omnibar.setMinimumSize(QtCore.QSize(300,20))
	omnibar._view.setMinimumWidth(250)
	omnibar._view.setMaximumHeight(600)
	omnibar.show()

	sys.exit(qapp.exec_())


if __name__ == '__main__':
	main()