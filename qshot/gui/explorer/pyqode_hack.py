import sys
import qshot
from qshot.qt import QtGui, QtCore, QtGui

sys.path.insert(1, r'S:\pipeline\qscripts\vendor3\python\pyqode\pyqode.core')
sys.path.insert(2, r'S:\pipeline\qscripts\vendor3\python\pyqode\pyqode.qt')
from pyqode.core import api
from pyqode.core import modes
from pyqode.core import panels
from pyqode.qt import QtWidgets
sys.path.pop(-1)
sys.path.pop(-1)

import os, sys

class EditorPanel(QtGui.QWidget):
	def __init__(self, parent):
		super(EditorPanel, self).__init__(parent)
		self.editor = self.setupEditor()
		self.startupHack()
		self.pathLineEdit = QtGui.QLineEdit(self)
		self.openDirButton = QtGui.QPushButton('Open Parent Folder')

		toolbarLayout = QtGui.QHBoxLayout()
		toolbarLayout.addWidget(self.pathLineEdit)
		toolbarLayout.addWidget(self.openDirButton)

		mainLayout = QtGui.QVBoxLayout(self)
		self.setLayout(mainLayout)
		mainLayout.addLayout(toolbarLayout)
		mainLayout.addWidget(self.editor)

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
		emptyFile = Path(__file__).parent / 'temp.py'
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

		from pyqode.core import api
		helper = api.TextHelper(editor)
		helper.goto_line(lineno, move=True)

		if hasattr(self, 'pathLineEdit'):
			self.pathLineEdit.setText(os.path.normpath(filepath))

##def createEditor(parent):
##	editor = EditorPanel(parent)
##	import qshot.qt.style as style
##	css = """
##        QWidget{
##            background-color: rgb(60, 60, 60);}
##        QPlainTextEdit{
##            background-color: rgb(60, 60, 60);
##            color:rgb(100, 100, 100);}"""
##	#style.applyQshotStyle(editor, **kwargs)('qshot', appendCss=extraStyle)
##	editor.setStyleSheet(css)
##	return editor
