from __future__ import print_function, absolute_import


import os
import qshot
from qshot import Path as QPath
from . import QtGui, QtCore, QtGui

try:
	from pyqode.core import api
	from pyqode.core import modes
	from pyqode.core import panels
	from pyqode.qt import QtWidgets
	PYQODE = True
except ImportError:
	print('Importing PyQode failed')
	PYQODE = False


class _EditorPanelBase(QtGui.QWidget):
	def __init__(self, parent):
		super(_EditorPanelBase, self).__init__(parent)
		self.editor = self.setupEditor()
		self.startupHack()
		self.pathLineEdit = QtGui.QLineEdit(self)
		self.openDirButton = QtGui.QPushButton('Open Parent Folder')
		def opDir():
			QPath(self.pathLineEdit.text()).selectfile()
		self.openDirButton.clicked.connect(opDir)

		toolbarLayout = QtGui.QHBoxLayout()
		toolbarLayout.addWidget(self.pathLineEdit)
		toolbarLayout.addWidget(self.openDirButton)

		mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(mainLayout)
		mainLayout.addLayout(toolbarLayout)
		mainLayout.addWidget(self.editor)

	def setupEditor(self):
		return QtGui.QTextBrowser(self)

	def startupHack(self):
		pass

	def openFile(self, filepath, lineno=0):
		with open(filepath, 'r') as f:
			text = f.read()
		self.editor.setPlainText(text)

if not PYQODE:
	CodePanel = _EditorPanelBase
else:
	class CodePanel(_EditorPanelBase):

		def setupEditor(self):
			class CodeEditor(api.CodeEdit):
				_DEFAULT_FONT = 'Courier'
				def _init_settings(self):
					""" Override _init_settings, in order to set _use_spaces_instead_of_tabs to False """
					self._show_whitespaces = False
					self._tab_length = 8
					self._use_spaces_instead_of_tabs = True
					self.setTabStopWidth(self._tab_length *
										 self.fontMetrics().width(" "))
					self._set_whitespaces_flags(self._show_whitespaces)

			editor = CodeEditor(self)
	##		if getattr(QtGui, 'DARKSCHEME', False):
	##			from pyqode.core.modes import PygmentsSH
	##			sh = editor.modes.append(PygmentsSH(editor.document()))
	##			sh.color_scheme = 'monokai'
			editor.use_spaces_instead_of_tabs = False

			# start the backend as soon as possible
			editor.backend.start('server.py')

			# append some modes and panels
			editor.modes.append(modes.CodeCompletionMode())
			editor.modes.append(modes.CaretLineHighlighterMode())
			editor.modes.append(modes.IndenterMode())

			syntax = editor.modes.append(modes.PygmentsSyntaxHighlighter(editor.document()))
			syntax.fold_detector = api.IndentFoldDetector()

			editor.panels.append(panels.SearchAndReplacePanel(),
								 api.Panel.Position.BOTTOM)

			editor.panels.append(panels.LineNumberPanel())
			editor.panels.append(panels.FoldingPanel())

			editor.DICT = editor.__dict__
			return editor

		def startupHack(self):
			# Hack: Open an empty file in the editor, so that Monokai style will show correcty on launch
			from qshot import Path
			emptyFile = Path(__file__).parent / '.temp.py'
			if not emptyFile.exists():
				emptyFile.write('')
			self.openFile(emptyFile)

		def openFile(self, filepath, lineno=0):
			editor = self.editor
			editor.DICT = editor.__dict__
			editor.file.replace_tabs_by_spaces = False
			if editor.file.path != filepath:
				editor.file.open(filepath)
				if qshot._GUI_STYLE=='dark':
					if 'PygmentsSH' not in editor.modes.keys():
						from pyqode.core.modes import PygmentsSH
						sh = editor.modes.append(PygmentsSH(editor.document()))
					else:
						sh = editor.modes.get('PygmentsSH')
					sh.color_scheme = 'monokai'

			helper = api.TextHelper(editor)
			helper.goto_line(lineno, move=True)

			if hasattr(self, 'pathLineEdit'):
				self.pathLineEdit.setText(os.path.normpath(filepath))
