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

"""Filesystem loader that walks a tree for items"""

import os
import sys

from loader import LoaderThread, QtGui, QtCore
import constants

import P4

p4 = P4.P4()
p4.connect()
p4.exception_level = 1


class PerforceLoader(LoaderThread):
	"""Thread to populate the initial file list"""
	def __init__(self, root, clientroot, mask, func, parent=None):
		super(PerforceLoader, self).__init__(func, parent)

		self._root = root
		self._client = clientroot
		self._mask = mask

	def __len__(self):
		"""Returns how much of the long name to trim"""
		return len(self._client) + 1

	def run(self):
		slash = '\\' if sys.platform == 'win32' else '/'
		unslash = '/' if sys.platform == 'win32' else '\\'
		files = iter(p4.run_files('%s/...%s' % (self._root, self._mask)))
		for filedef in files:
			file_ = filedef['depotFile']
			filepath = str(file_).replace(self._root, self._client)
			filepath = filepath.replace(unslash, slash)
			item = QtGui.QStandardItem(os.path.split(file_)[1])
			item.setData(os.path.split(file_)[1].lower(), constants.FILTER_ROLE)
			item.setData(filepath, constants.LONG_NAME_ROLE)
			item.setData(self._func, constants.COMMAND_ROLE)

			self._model.appendRow(item)