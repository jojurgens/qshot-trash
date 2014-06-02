import os, sys

from qshot.qt import QtCore, QtGui
import qshot.qt.qthelpers as qth
import qshot.qt.widgets.lineEdit as lineEdit
import qshot.qt.icons as qicons



class PathWidget(QtGui.QWidget):
	colors = {
	    'default':  'maya' in sys.executable.lower() and 'white' or 'black',
	    'override': 'maya' in sys.executable.lower() and 'yellow' or 'blue',
	    'error':    'maya' in sys.executable.lower() and '#FF9797' or 'red'}

	def __init__(self,
	             parent = None,
	             name = '',
	             #icon_reset = '',
	             #icon_openButton = '',
##	             func_onTextChanged = None,
##	             func_onEditingFinished = None,
##	             func_onReset = None,
	             isDir = True,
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
		self.mainLayout = QtGui.QHBoxLayout(self)
		self.setContentsMargins(0,0,0,0)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.mainLayout.setSpacing(6)

		self.setLayout(self.mainLayout)
##		_log(2, 'PathWidget %s' % key)
##		self.isSeparator = False
##		self.name = key
		self.name = name or id(self)
		#self.func_onEditingFinished = func_onEditingFinished
		#self.func_onTextChanged = func_onTextChanged
		#self.func_onReset = func_onReset
		self.defaultValue = 'sdsdd'

		self._icon_folder_open = qicons.folder_open.getQIcon()
		self._icon_clear       = qicons.actions.clear_small.getQIcon()

		#self
##		if useExisting and lineEdit:
##			self.lineEdit = lineEdit
##			return

##		if self.name=='-':
##			# add separator
##			self.line = QtGui.QFrame(parent.ROOT)
##			self.line.setFrameShape(QtGui.QFrame.HLine)
##			self.line.setFrameShadow(QtGui.QFrame.Sunken)
##			parentLayout.addWidget(self.line)
##			#parent.pathSeparators.append(self.line)
##			self.isSeparator = True
##			return

		#self.mainLayout = QtGui.QHBoxLayout()
		#if parentLayout:
		#	parentLayout.addLayout(self.mainLayout)

		self._create_label(name)

		#if name and showLabel:
		#	self._create_label(name)
		self._create_lineEdit(name, editable)
		self._create_resetButton(editable, showResetButton)
		self._create_browseFolderButton(isDir)

		self.mainLayout.addWidget(self.lineEdit)
		self.mainLayout.addWidget(self.buttonOpen)
		self.mainLayout.addWidget(self.resetButton)

		if doc:
			_tip(self.label, doc)
			_tip(self.lineEdit, doc)

		if value:
			self.lineEdit.setText(value)
		1

	def __getitem__(self, key):
		return self.__dict__[key]


	def _create_lineEdit(self, name, editable):
		self.lineEdit_horLayout = QtGui.QHBoxLayout()
		self.mainLayout.addLayout(self.lineEdit_horLayout)
		self.lineEdit_horLayout.setSpacing(0)

		self.lineEdit = lineEdit.DragDrop_LineEdit(self)
		#self.lineEdit._parenObject = self

		#self.lineEdit_horLayout.addWidget(self.lineEdit)
		self.lineEdit.setReadOnly((True, False)[editable])

		QtCore.QObject.connect(self.lineEdit, QtCore.SIGNAL('editingFinished()'),
		                       self.onEditingFinished)
		QtCore.QObject.connect(self.lineEdit, QtCore.SIGNAL('textChanged(QString)'),
		                       self.onTextChanged)
		return self.lineEdit


	def _create_resetButton(self, editable, showResetButton):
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
			# only show reset button when field is editable.
			# don't show any icon for those that arent't
			self.resetButton.setIcon(self._icon_clear)
			_tip(self.resetButton, 'Reset to default')

		QtCore.QObject.connect(self.resetButton, QtCore.SIGNAL('clicked()'),
		                       self.onReset)

		if not showResetButton:
			self.resetButton.hide()
		return self.resetButton


	def _create_label(self, name):
		self.label = QtGui.QLabel(self)
		self.label.setMinimumSize(QtCore.QSize(69, 0))
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setText(name)
		#self.mainLayout.addWidget(self.label)
		return self.label


	def _create_browseFolderButton(self, isDir):
		self.buttonOpen = QtGui.QPushButton(self)
		#self.mainLayout.addWidget(self.buttonOpen)
		self.buttonOpen.setMinimumSize(QtCore.QSize(16, 0))
		self.buttonOpen.setMaximumSize(QtCore.QSize(16, 16777215))
		##			_tip(self.buttonOpen, 'Select folder. Not implemented yet')
		self.buttonOpen.setFlat(True)
		if isDir:
			self.buttonOpen.setIcon(self._icon_folder_open)
			_tip(self.buttonOpen, 'Browse for folder')

			QtCore.QObject.connect(self.buttonOpen, QtCore.SIGNAL('clicked()'),
			                       self.selectFolder)
		return self.buttonOpen


	def _handleErrors(self, err, level):
		if level=='warn':
			print self.name, err
		elif level=='strict':
			print self.name, err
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
			qth.setTextColor(self.lineEdit, color)
		except Exception as err:
			self._handleErrors(err, errors)
	"""

	def setTextColor(self, *args, **kwargs):
		pass


	def onTextChanged(self):
		self.setTextColor(self.colors['override'])
		#if callable(self.func_onTextChanged):
		#	self.func_onTextChanged(self.name, self.lineEdit.text(), self.lineEdit)
		#self.setTextColor(override=True)
		#self.lineEdit.emit(QtCore.SIGNAL("lineEdit_textChanged(QString)"), text)

	def onEditingFinished(self):
		self.setTextColor(self.colors['override'])
		#if hasattr(self, 'func_onEditingFinished') and  callable(self.func_onEditingFinished):
		#	self.func_onEditingFinished(self.name, self.lineEdit.text(), self.lineEdit)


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
		return unicode(self.lineEdit.text())


##	def hide(self):
##		for wdg in ['buttonOpen', 'resetButton', 'label', 'lineEdit']:
##			self.__dict__[wdg].hide()


##	def show(self):
##		for wdg in ['buttonOpen', 'resetButton', 'label', 'lineEdit']:
##			self.__dict__[wdg].show()


	def setText(self, text, blockSignals=True, errors='warn', defaultValue=True, maintainCursor=False):
		'''Sets the lineEdit text. This is usually done when filling the default
		value, so we don't want to fire the ``onTextChanged``/ signal, which will set
		the text color to the override color. If ``blockSignals`` is False, the
		signal is fired.'''
		try:
			if blockSignals:
				signalsBlocked = self.lineEdit.signalsBlocked()
				self.lineEdit.blockSignals(True)
			pos = self.lineEdit.cursorPosition()

			##		if not self.lineEdit.hasFocus():
##			# update the text with results from Paths class, except in
##			# the one currently being edited
##			self.lineEdit.setText(str(pth))
##		else:
##			# Get cursor position before inserting the text. The Path class may have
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
		except Exception as err:
			self._handleErrors(err, errors)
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

	def selectFolder(self, native=True, startdir='gui'):
		curdir = os.path.abspath('.')
		if startdir:
			if startdir == 'gui':
				startdir = self.lineEdit.text()
			if os.path.exists(startdir):
				os.chdir(str(startdir))
		# how to fix native dialog:
		# filename = QtGui.QFileDialog.getOpenFileName(self.widget, 'Select Image', 'S:/');
		if native:
			directory = QtGui.QFileDialog.getExistingDirectory()
		else:
			fd = QtGui.QFileDialog(self.window, 'Select/Create Main Project Folder',
			                       "")#my computer - '::{20D04FE0-3AEA-1069-A2D8-08002B30309D}'
			fd.setFileMode(QtGui.QFileDialog.DirectoryOnly)
			#fd.setOption(QtGui.QFileDialog.DontUseNativeDialog, False)
			if fd.exec_() == 1:
				directory = str(fd.selectedFiles().first())
		os.chdir(curdir)
		#if callable(func_se
		#self.set_project_root(path=directory)
		self.setText(directory, blockSignals=False, defaultValue=False)
		return directory

	def startfile(self):
		_log(1, 'PathWidget %s startfile' % self.name)
		p = Path(str(self.lineEdit.text()))
		p.mkdir()
		p.startfile()


	def setStyleSheet(self, *args, **kwargs):
		self.lineEdit.setStyleSheet(*args, **kwargs)


def _tip(widget, text):
	#text = text or 'Reset to default'
	widget.setToolTip(text)
	widget.setStatusTip(text)


if __name__=='__main__':
	from qshot.qgrid._dependencies.window2 import launch, qApplication
	#app = QtGui.QApplication([])
	#widget = QtGui.QWidget()
	launch(PathWidget)