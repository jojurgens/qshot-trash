import os, sys
from qshot.qt import QtCore, QtGui
import qthelpers as qth
##def _context_hack_(self, *args, **kwargs):
##	pass
##QtGui.QHBoxLayout.__enter__ = _context_hack_
##QtGui.QHBoxLayout.__exit__ = _context_hack_
ICONS = os.path.dirname(__file__) + '/icons/'

# used by qProject - qsubmit?
class PathWidget(object):
	colors = {
	    'default':  (None, None),
	    'override': ('blue', 'yellow'),
	    'error':    ('red', '#FF9797')}

	def __init__(self,
	             name = '',
	             parent = '',
	             parentLayout = None,
	             parentRoot = None,
	             icon_reset = '',
	             icon_openButton = '',
	             func_onTextChanged = None,
	             func_onEditingFinished = None,
	             func_onReset = None,
	             isDir = True,
	             editable = True,
	             alwaysShow = True,
	             doc = '',
	             showLabel = True,
	             value = None,
	             useExisting = False,
	             lineEdit = '',
	             darkScheme = None):
		'''
		Build horizontalLayout containing a text field for paths etc, and
		buttons to create and open folders (when applicable).
		'''
##		_log(2, 'PathWidget %s' % key)
##		self.isSeparator = False
##		self.name = key
		self.name = name
		self.parentRoot = parentRoot
		self.func_onEditingFinished = func_onEditingFinished
		self.func_onTextChanged = func_onTextChanged
		self.func_onReset = func_onReset
		self.defaultValue = ''

		if 'maya' in sys.executable:
			darkScheme = True
		self.darkScheme = darkScheme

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

		self.horizontalLayout = QtGui.QHBoxLayout()
		parentLayout.addLayout(self.horizontalLayout)
		self.label = QtGui.QLabel(parentRoot)

		if name and showLabel:
			self._create_label(name)
		self._create_lineEdit(parentRoot, name, editable)
		self._create_resetButton(parentRoot, editable)
		self._create_browseFolderButton(parentRoot, isDir)

		if doc:
			_tip(self.label, doc)
			_tip(self.lineEdit, doc)

		if value:
			self.lineEdit.setText(value)

	def __getitem__(self, key):
		return self.__dict__[key]


	def _create_lineEdit(self, parentRoot, name, editable):
		self.lineEdit_horLayout = QtGui.QHBoxLayout()

		self.horizontalLayout.addLayout(self.lineEdit_horLayout)

		self.lineEdit_horLayout.setSpacing(0)
		self.lineEdit = QtGui.QLineEdit(parentRoot)

		self.lineEdit_horLayout.addWidget(self.lineEdit)
		self.lineEdit.setReadOnly((True, False)[editable])

		QtCore.QObject.connect(self.lineEdit, QtCore.SIGNAL('editingFinished()'),
		                       self.onEditingFinished)
		QtCore.QObject.connect(self.lineEdit, QtCore.SIGNAL('textChanged(QString)'),
		                       self.onTextChanged)
		#lambda text, name=self.name, widget=self.lineEdit: \
		#    func_onTextChanged(text, name, widget))


	def _create_resetButton(self, parentRoot, editable):
		self.resetButton = QtGui.QPushButton(parentRoot)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Minimum, QtGui.QSizePolicy.Minimum)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.resetButton.sizePolicy().hasHeightForWidth())
		self.resetButton.setSizePolicy(sizePolicy)
		self.resetButton.setMaximumSize(QtCore.QSize(14, 16777215))
		self.resetButton.setFlat(True)
		self.lineEdit_horLayout.addWidget(self.resetButton)

		# resetButton
		if editable:
			# only show reset button when field is editable.
			# don't show any icon for those that arent't
			icon_reset = QtGui.QIcon()
			icon_reset.addPixmap(QtGui.QPixmap(ICONS+'gray-close-10.png'),
		                    QtGui.QIcon.Normal, QtGui.QIcon.Off)
			self.resetButton.setIcon(icon_reset)
			_tip(self.resetButton, 'Reset to default')

		QtCore.QObject.connect(self.resetButton, QtCore.SIGNAL('clicked()'),
		                       self.onReset)

	def _create_label(self, nam):
		self.label.setMinimumSize(QtCore.QSize(69, 0))
		self.label.setAlignment(QtCore.Qt.AlignRight|QtCore.Qt.AlignTrailing|QtCore.Qt.AlignVCenter)
		self.label.setText(name)
		self.horizontalLayout.addWidget(self.label)

	def _create_browseFolderButton(self, parentRoot, isDir):
		self.buttonOpen = QtGui.QPushButton(parentRoot)
		self.horizontalLayout.addWidget(self.buttonOpen)
		self.buttonOpen.setMinimumSize(QtCore.QSize(16, 0))
		self.buttonOpen.setMaximumSize(QtCore.QSize(16, 16777215))
		##			_tip(self.buttonOpen, 'Select folder. Not implemented yet')
		self.buttonOpen.setFlat(True)
		if isDir:
			icon_openButton = QtGui.QIcon()
			icon_openButton.addPixmap(QtGui.QPixmap(ICONS+'folder_open_16.png'),
		                    QtGui.QIcon.Normal, QtGui.QIcon.Off)

			self.buttonOpen.setIcon(icon_openButton)
			_tip(self.buttonOpen, 'Browse for folder')

			QtCore.QObject.connect(self.buttonOpen, QtCore.SIGNAL('clicked()'),
			                       self.selectFolder)
##				_connect(self.buttonOpen
##			                           self.startfile)

##		if self.name in ('name', 'layer', 'range'):
##			# temp hack: we need to find the verticalLayout inside the groupBox
##			self.verticalLayout.addLayout(self.horizontalLayout)
##		else:

	def setText(self, text, defaultValue=True, blockSignals=True):
##		if self.isSeparator:
##			return
		# not override, don't call onTextChanged
		if text==self.lineEdit.text():
			return
		if blockSignals:
			signalsBlocked = self.lineEdit.signalsBlocked()
			self.lineEdit.blockSignals(True)
		if defaultValue:
			self.defaultValue = text
		self.lineEdit.setText(text)
		if blockSignals:
			self.lineEdit.blockSignals(signalsBlocked)


	def setTextColor(self, color):
		'''Set text color. Call with ``setColor(False)`` to restore default.'''
##		if self.isSeparator:
##			return
		qth.setTextColor(self.lineEdit, color)

	def onTextChanged(self):
		self.setTextColor(self.colors['override'][self.darkScheme])
		if callable(self.func_onTextChanged):
			self.func_onTextChanged(self.name, self.lineEdit.text(), self.lineEdit)

	def onEditingFinished(self):
		self.setTextColor(self.colors['override'][self.darkScheme])
		if callable(self.func_onEditingFinished):
			self.func_onEditingFinished(self.name, self.lineEdit.text(),
			                            self.lineEdit, CUSTOM_VALUE=True)

	def onReset(self):
		self.lineEdit.setText(self.defaultValue)
		self.setTextColor(self.colors['default'][self.darkScheme])
		if callable(self.func_onReset):
			self.func_onReset(self.name, self.lineEdit.text(),
			                  self.lineEdit, CUSTOM_VALUE=False)

	def text(self):
		return unicode(self.lineEdit.text())

	def hide(self):
		for wdg in ['buttonOpen', 'resetButton', 'label', 'lineEdit']:
			self.__dict__[wdg].hide()


	def show(self):
		for wdg in ['buttonOpen', 'resetButton', 'label', 'lineEdit']:
			self.__dict__[wdg].show()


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
		self.setText(directory, defaultValue=False, blockSignals=True)
		self.onEditingFinished()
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