from __future__ import print_function
# Yet another version. This takes curentdir as init argument, and remebers it
# Todo:
#    Native browser
#    Multi selection
#    Maybe have list of remembered paths, and remebered folders on folder button
#    Global and locally remembered curdir

import os, sys

from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as _qth
import qshot.qt.widgets.lineEdit as _lineEdit
import qshot.icons2 as _qicons
from qshot import Path as _Path


class PathWidget(QtGui.QWidget):
	selectionChanged = QtCore.Signal(list)

	colors = {
	    'default':   'white',
	    'override':  'yellow',
	    'error':     '#FF9797'}

	def __init__(self,
	             parent = None,
	             name = '',
	             fileMode = 'DirectoryOnly',
	             currentDir = 'C:/', # linux
	             editable = True,
	             #alwaysShow = True,
	             doc = '',
	             showLabel = True,
	             showResetButton=False,
	             value = None,
	             useExisting = False,
	             lineEdit = '', **kwargs):
		'''
		Build horizontalLayout containing a text field for paths etc, and
		buttons to create and open folders (when applicable).
		'''
		super(PathWidget, self).__init__(parent)

		self.defaultValue = 'sdsdd'
		self.fileMode = fileMode
		self._icon_folder_open = _qicons.folder_open.getQIcon()
		self._icon_clear       = _qicons.actions.clear_small.getQIcon()
		self._currentDir       = currentDir

		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.mainLayout.setSpacing(6)
		self.setLayout(self.mainLayout)

		self._add_label(name)
		self._add_lineEdit(name, editable)
		self._add_resetButton(editable, showResetButton)
		self._add_browseFolderButton()

		self.mainLayout.addWidget(self.lineEdit)
		self.mainLayout.addWidget(self.buttonOpen)
		self.mainLayout.addWidget(self.resetButton)

		if doc:
			_tip(self.label, doc)
			_tip(self.lineEdit, doc)

		if value:
			self.lineEdit.setText(value)

	def __getitem__(self, key):
		return self.__dict__[key]

	def _add_lineEdit(self, name, editable):
		self.lineEdit_horLayout = QtGui.QHBoxLayout()
		self.mainLayout.addLayout(self.lineEdit_horLayout)
		self.lineEdit_horLayout.setSpacing(0)

		self.lineEdit = _lineEdit.DragDrop_LineEdit(self)
		#self.lineEdit._parenObject = self

		def afterDrop(lineEdit, dropped):
			self.selectionChanged.emit([dropped])
		self.lineEdit.afterDrop = afterDrop

		#self.lineEdit_horLayout.addWidget(self.lineEdit)
		self.lineEdit.setReadOnly((True, False)[editable])

		QtCore.QObject.connect(self.lineEdit, QtCore.SIGNAL('editingFinished()'),
		                       self.onEditingFinished)
		QtCore.QObject.connect(self.lineEdit, QtCore.SIGNAL('textChanged(QString)'),
		                       self.onTextChanged)
		return self.lineEdit

	def _add_resetButton(self, editable, showResetButton):
		self.resetButton = QtGui.QPushButton(self)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Minimum)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.resetButton.sizePolicy().hasHeightForWidth())
		self.resetButton.setSizePolicy(sizePolicy)
		self.resetButton.setMaximumSize(QtCore.QSize(14, 16777215))
		self.resetButton.setFlat(True)
		#self.lineEdit_horLayout.addWidget(self.resetButton)

		# resetButton
		if editable:
			# Only show reset icon when field is editable.
			self.resetButton.setIcon(self._icon_clear)
			_tip(self.resetButton, 'Reset to default')
		self.resetButton.clicked.connect(self.onReset)

		if not showResetButton:
			self.resetButton.hide()
		return self.resetButton

	def _add_label(self, name):
		self.label = QtGui.QLabel(self)
		self.label.setMinimumSize(QtCore.QSize(69, 0))
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setText(name)
		#self.mainLayout.addWidget(self.label)
		return self.label

	def _add_browseFolderButton(self):
		self.buttonOpen = QtGui.QPushButton(self)
		#self.mainLayout.addWidget(self.buttonOpen)
		self.buttonOpen.setMinimumSize(QtCore.QSize(16, 0))
		self.buttonOpen.setMaximumSize(QtCore.QSize(16, 16777215))
		##			_tip(self.buttonOpen, 'Select folder. Not implemented yet')
		self.buttonOpen.setFlat(True)
		self.buttonOpen.setIcon(self._icon_folder_open)
		if 'directory' in self.fileMode.lower():
			_tip(self.buttonOpen, 'Browse for folder')
		else:
			_tip(self.buttonOpen, 'Browse for files') # if multiselect

		self.buttonOpen.clicked.connect(lambda *x: self.selectItem())

	def _handleErrors(self, err, level):
		if level=='warn':
			print(self.name, err)
		elif level=='strict':
			print(self.name, err)
			raise err


	"""
	def setTextColor(self, color=None, errors='ignore', error=False, override=False, default=None):
		'''Set text color. Call with ``setColor(False)`` to restore default.'''
		return
		if error:
			color = self.colors['error']
		elif override:
			color = self.colors['override']
		elif default:
			color = self.colors['default']

		try:
			_qth.setTextColor(self.lineEdit, color)
		except Exception as err:
			self._handleErrors(err, errors)
	"""
	def setTextColor(self, color=None, errors='ignore', error=False, override=False, default=None):
		pass

	def onTextChanged(self):
		pass
		#self.setTextColor(self.colors['override'])
		#self.setTextColor(override=True)
		#self.lineEdit.emit(QtCore.SIGNAL("lineEdit_textChanged(QString)"), text)

	def onEditingFinished(self):
		pass
		##self.setTextColor(self.colors['override'])

	def onReset(self):
		self.lineEdit.setText(self.defaultValue)
		self.setTextColor(self.colors['default'])
		if hasattr(self, 'func_onReset') and callable(self.func_onReset):
			self.func_onReset(self.name, self.lineEdit.text(), self.lineEdit)
##		self.lineEdit.emit(
##		    QtCore.SIGNAL("pathField_textReset(QString)"), self.defaultValue)
		self.lineEdit.emit(
		    QtCore.SIGNAL("pathField_textReset(QString, QString, QObject)"),
		                             self.name, self.defaultValue, self.lineEdit)
	def text(self):
		return self.lineEdit.text()

	def setText(self, text, blockSignals=True, errors='warn', defaultValue=True,
	            maintainCursor=False):
		'''Sets the lineEdit text. This is usually done when filling the default
		value, so we don't want to fire the ``onTextChanged``/ signal, which will set
		the text color to the override color. If ``blockSignals`` is False, the
		signal is fired.'''
		if 1:
			if blockSignals:
				signalsBlocked = self.lineEdit.signalsBlocked()
				self.lineEdit.blockSignals(True)
			pos = self.lineEdit.cursorPosition()

			##		if not self.lineEdit.hasFocus():
##			# update the text with results from Paths class, except in
##			# the one currently being edited
##			self.lineEdit.setText(str(pth))
##		else:
##			# Get cursor position before inserting the text. The _Path class may have
##			# made adjustments to the input, such as replacing spaces with
##			# underscores, so we update it while the user is still typing
##			pos = self.lineEdit.cursorPosition()
##			self.lineEdit.setText(pth)
##			self.lineEdit.setCursorPosition(pos)

			if not self.lineEdit.hasFocus() or not maintainCursor:
				self.lineEdit.setText(text)
			else:
				# Get cursor position before inserting the text, in case the user is
				# is still typing and the Controller has made adjustments to the
				# input, such as replacing spaces with underscores.
				pos = self.lineEdit.cursorPosition()
				self.lineEdit.setText(pth)
				self.lineEdit.setCursorPosition(pos)

			if defaultValue:
				# Whenever this method is called, we're setting the field's text
				# programatically, so store the text that is being set. This lets us
				# know if the text field's current value has been entered manually (for
				# color overrides etc(. Probably better way to do this.
				self.defaultValue = text

			if self.lineEdit.hasFocus():
				# Reset cursor position after inserting the text. The controller may
				# have made adjustements to the existing text as it is still being
				# typed (replacing spaces with underscores, for example)
				self.lineEdit.setCursorPosition(pos)
##		except Exception as err:
##			self._handleErrors(err, errors)
		if blockSignals:
			self.lineEdit.blockSignals(signalsBlocked)

##	def setText(self, text, defaultValue=True):
##		# not override, don't call onTextChanged
##		if text==self.lineEdit.text():
##			return
##		prinxt 'setText', self.name, text
##		self.lineEdit.blockSignals(True)
##		self.defaultValue = text
##		self.lineEdit.setText(text)
##		self.lineEdit.blockSignals(False)

	def setEnabled(self, trueFalse):
		self.lineEdit.setEnabled(trueFalse)
		self.buttonOpen.setEnabled(trueFalse)
		self.label.setEnabled(trueFalse)
		self.resetButton.setEnabled(trueFalse)

	def selectItem(self, native=True, startdir='gui'):
		if self._currentDir:
			startdir = self._currentDir
		else:
			startdir = os.path.abspath('.')
		if startdir:
			if startdir == 'gui':
				startdir = self.lineEdit.text()
			try:
				if os.path.exists(startdir):
					os.chdir(str(startdir))
			except:
				startdir = os.path.dirname(startdir)
				if startdir and os.path.exists(startdir):
					os.chdir(str(startdir))

		"""
		QFileDialog::AnyFile	    0	The name of a file, whether it exists or not.
		QFileDialog::ExistingFile	1	The name of a single existing file.
		QFileDialog::Directory	    2	The name of a directory. Both files and directories are displayed.
		QFileDialog::ExistingFiles	3	The names of zero or more existing files.
		"""
		fileMode = {'AnyFile': QtGui.QFileDialog.AnyFile,
		            'ExistingFile': QtGui.QFileDialog.ExistingFile,
		            'Directory': QtGui.QFileDialog.Directory,
		            'DirectoryOnly': QtGui.QFileDialog.DirectoryOnly,
		            }[self.fileMode]

		# how to fix native dialog:
		# filename = QtGui.QFileDialog.getOpenFileName(self.widget, 'Select Image', 'S:/');
		if not native:
			fd = QtGui.QFileDialog(self,
			                       'Select Stuff',
			                       "::{20D04FE0-3AEA-1069-A2D8-08002B30309D}")
			#raise NotImplementedError('notnative')
		else:
			fd = QtGui.QFileDialog(self, 'tissen', startdir)
			fd.setFileMode(fileMode)
			fd.setViewMode(QtGui.QFileDialog.Detail)
			fd.setOption(QtGui.QFileDialog.DontUseNativeDialog, False)
			if self.fileMode in ('AnyFile','ExistingFile') or native:
				# stupid Qt will show a NONE native window if we want to see files
				# gotta be a way...
				fd.exec_()
				selected = fd.selectedFiles()
			else:
				selected = fd.getExistingDirectory()
		"""
		QtGui.QFileDialog.getExistingDirectory
		selected = QtGui.QFileDialog.getOpenFileName(self, ("Open File"),
                                                "/home",
                                                ("Images (*.png *.xpm *.jpg)"))
		"""


		if selected:
			if _Path(selected[0]).isdir():
				self._currentDir = selected[0]
			else:
				self._currentDir = _Path(selected[0]).parent

			self.setText(';'.join(selected), blockSignals=True, defaultValue=False)
			self.selectionChanged.emit(selected)
			return selected

	def setStyleSheet(self, *args, **kwargs):
		self.lineEdit.setStyleSheet(*args, **kwargs)

def _tip(widget, text):
	#text = text or 'Reset to default'
	widget.setToolTip(text)
	widget.setStatusTip(text)


if __name__=='__main__':
	qapp = QtGui.QApplication([])
	a = PathWidget(fileMode='ExistingFile')
	def ksks(x):
		print('CHANGED', x)
	a.selectionChanged.connect(ksks)
	a.show()
	#b = PathWidget()
	#b.show()
	qapp.exec_()