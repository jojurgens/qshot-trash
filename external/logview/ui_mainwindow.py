# -*- coding: utf-8 -*-

# Form implementation generated from reading ui file 'mainwindow.ui'
#
# Created: Sun Feb  6 14:39:53 2011
#      by: PyQt4 UI code generator 4.7.4
#
# WARNING! All changes made in this file will be lost!
import sys
from _qt import QtCore, QtGui
PCEF = False
PYQODE = not PCEF

class Ui_MainWindow(object):
	def setupUi(self, MainWindow):
		MainWindow.setObjectName("MainWindow")
		MainWindow.resize(800, 545)
		self.centralwidget = QtGui.QWidget(MainWindow)
		self.centralwidget.setObjectName("centralwidget")
		self.verticalLayout_3 = QtGui.QVBoxLayout(self.centralwidget)
		self.verticalLayout_3.setObjectName("verticalLayout_3")
		self.cSplit = Splitter(self.centralwidget)
		self.cSplit.setOrientation(QtCore.Qt.Horizontal)
		self.cSplit.setObjectName("cSplit")
		self.layoutWidget = QtGui.QWidget(self.cSplit)
		self.layoutWidget.setObjectName("layoutWidget")
		self.verticalLayout = QtGui.QVBoxLayout(self.layoutWidget)
		self.verticalLayout.setContentsMargins(0, 0, 0, 0)
		self.verticalLayout.setObjectName("verticalLayout")
		self.tbtree = QtGui.QWidget(self.layoutWidget)
		self.tbtree.setObjectName("tbtree")
		self.horizontalLayout = QtGui.QHBoxLayout(self.tbtree)
		self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
		self.horizontalLayout.setObjectName("horizontalLayout")
		self.toolButton = QtGui.QToolButton(self.tbtree)
		self.toolButton.setObjectName("toolButton")
		self.horizontalLayout.addWidget(self.toolButton)
		self.toolButton_2 = QtGui.QToolButton(self.tbtree)
		self.toolButton_2.setObjectName("toolButton_2")
		self.horizontalLayout.addWidget(self.toolButton_2)
		spacerItem = QtGui.QSpacerItem(40, 20, QtGui.QSizePolicy.Expanding, QtGui.QSizePolicy.Minimum)
		self.horizontalLayout.addItem(spacerItem)
		self.verticalLayout.addWidget(self.tbtree)
		self.tree = LoggerTree(self.layoutWidget)
		self.tree.setObjectName("tree")
		self.verticalLayout.addWidget(self.tree)
		self.verticalLayout.setStretch(1, 1)
		self.mSplit = Splitter(self.cSplit)
		self.mSplit.setOrientation(QtCore.Qt.Vertical)
		self.mSplit.setObjectName("mSplit")
		self.layoutWidget1 = QtGui.QWidget(self.mSplit)
		self.layoutWidget1.setObjectName("layoutWidget1")
		self.verticalLayout_2 = QtGui.QVBoxLayout(self.layoutWidget1)
		self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
		self.verticalLayout_2.setObjectName("verticalLayout_2")
		self.tbmaster = QtGui.QWidget(self.layoutWidget1)
		self.tbmaster.setEnabled(True)
		self.tbmaster.setObjectName("tbmaster")
		self.gridLayout = QtGui.QGridLayout(self.tbmaster)
		self.gridLayout.setContentsMargins(0, 0, 0, 0)
		self.gridLayout.setObjectName("gridLayout")
		self.wantDebug = QtGui.QCheckBox(self.tbmaster)
		self.wantDebug.setChecked(True)
		self.wantDebug.setObjectName("wantDebug")
		self.gridLayout.addWidget(self.wantDebug, 0, 0, 1, 1)
		self.wantInfo = QtGui.QCheckBox(self.tbmaster)
		self.wantInfo.setChecked(True)
		self.wantInfo.setObjectName("wantInfo")
		self.gridLayout.addWidget(self.wantInfo, 1, 0, 1, 1)
		self.clearAll = QtGui.QToolButton(self.tbmaster)
		self.clearAll.setEnabled(False)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.clearAll.sizePolicy().hasHeightForWidth())
		self.clearAll.setSizePolicy(sizePolicy)
		self.clearAll.setObjectName("clearAll")
		self.gridLayout.addWidget(self.clearAll, 0, 3, 1, 1)
		self.colprefs = QtGui.QToolButton(self.tbmaster)
		self.colprefs.setObjectName("colprefs")
		self.gridLayout.addWidget(self.colprefs, 1, 3, 1, 1)
		self.wantCritical = QtGui.QCheckBox(self.tbmaster)
		self.wantCritical.setChecked(True)
		self.wantCritical.setObjectName("wantCritical")
		self.gridLayout.addWidget(self.wantCritical, 0, 2, 1, 1)
		self.wantAll = QtGui.QCheckBox(self.tbmaster)
		self.wantAll.setChecked(True)
		self.wantAll.setObjectName("wantAll")
		self.gridLayout.addWidget(self.wantAll, 1, 2, 1, 1)
		self.wantError = QtGui.QCheckBox(self.tbmaster)
		self.wantError.setChecked(True)
		self.wantError.setObjectName("wantError")
		self.gridLayout.addWidget(self.wantError, 1, 1, 1, 1)
		self.wantWarning = QtGui.QCheckBox(self.tbmaster)
		self.wantWarning.setChecked(True)
		self.wantWarning.setObjectName("wantWarning")
		self.gridLayout.addWidget(self.wantWarning, 0, 1, 1, 1)
		self.search = QtGui.QToolButton(self.tbmaster)
		self.search.setEnabled(False)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.search.sizePolicy().hasHeightForWidth())
		self.search.setSizePolicy(sizePolicy)
		self.search.setObjectName("search")
		self.gridLayout.addWidget(self.search, 4, 3, 1, 1)
		self.match = QtGui.QLineEdit(self.tbmaster)
		sizePolicy = QtGui.QSizePolicy(QtGui.QSizePolicy.Preferred, QtGui.QSizePolicy.Fixed)
		sizePolicy.setHorizontalStretch(0)
		sizePolicy.setVerticalStretch(0)
		sizePolicy.setHeightForWidth(self.match.sizePolicy().hasHeightForWidth())
		self.match.setSizePolicy(sizePolicy)
		self.match.setObjectName("match")
		self.gridLayout.addWidget(self.match, 4, 1, 1, 1)
		self.matchlabel = QtGui.QLabel(self.tbmaster)
		self.matchlabel.setObjectName("matchlabel")
		self.gridLayout.addWidget(self.matchlabel, 4, 0, 1, 1)
		self.useRegexp = QtGui.QCheckBox(self.tbmaster)
		self.useRegexp.setObjectName("useRegexp")
		self.gridLayout.addWidget(self.useRegexp, 4, 2, 1, 1)
		self.line = QtGui.QFrame(self.tbmaster)
		self.line.setFrameShape(QtGui.QFrame.HLine)
		self.line.setFrameShadow(QtGui.QFrame.Sunken)
		self.line.setObjectName("line")
		self.gridLayout.addWidget(self.line, 3, 0, 1, 4)
		self.verticalLayout_2.addWidget(self.tbmaster)
		self.logRecordTable = LogRecordTable(self.layoutWidget1)
		self.logRecordTable.setContextMenuPolicy(QtCore.Qt.DefaultContextMenu)
		self.logRecordTable.setSelectionBehavior(QtGui.QAbstractItemView.SelectRows)
		self.logRecordTable.setObjectName("logRecordTable")
		self.verticalLayout_2.addWidget(self.logRecordTable)
		self.verticalLayout_2.setStretch(1, 1)

		self.propertyTable = PropertyTable(self.mSplit)
		self.propertyTable.setSelectionMode(QtGui.QAbstractItemView.NoSelection)
		self.propertyTable.setObjectName("detail")

		# jj fix: use tabwidget and add pcef editor
		bottomTabs = QtGui.QTabWidget(self.mSplit)

		if PCEF:
			self.editorPanel = self.setupPcef()
			bottomTabs.addTab(self.editorPanel, 'Code')
		elif PYQODE:
			self.editorPanel = EditorPanel(self)
			bottomTabs.addTab(self.editorPanel, 'Code')
		else:
			self.editor = QtGui.QPlainTextEdit()
			bottomTabs.addTab(self.editorPanel, 'Code')
		bottomTabs.addTab(self.propertyTable, 'Details')


		self.verticalLayout_3.addWidget(self.cSplit)
		MainWindow.setCentralWidget(self.centralwidget)
		self.menubar = QtGui.QMenuBar(MainWindow)
		self.menubar.setGeometry(QtCore.QRect(0, 0, 800, 25))
		self.menubar.setObjectName("menubar")
		self.menu_Help = QtGui.QMenu(self.menubar)
		self.menu_Help.setObjectName("menu_Help")
		MainWindow.setMenuBar(self.menubar)
		self.statusbar = QtGui.QStatusBar(MainWindow)
		self.statusbar.setObjectName("statusbar")
		MainWindow.setStatusBar(self.statusbar)
		self.action_About = QtGui.QAction(MainWindow)
		self.action_About.setObjectName("action_About")
		self.menu_Help.addAction(self.action_About)
		self.menubar.addAction(self.menu_Help.menuAction())
		self.matchlabel.setBuddy(self.match)

		self.retranslateUi(MainWindow)
		QtCore.QMetaObject.connectSlotsByName(MainWindow)
		MainWindow.setTabOrder(self.toolButton, self.toolButton_2)
		MainWindow.setTabOrder(self.toolButton_2, self.tree)
		MainWindow.setTabOrder(self.tree, self.wantDebug)
		MainWindow.setTabOrder(self.wantDebug, self.wantWarning)
		MainWindow.setTabOrder(self.wantWarning, self.wantCritical)
		MainWindow.setTabOrder(self.wantCritical, self.wantInfo)
		MainWindow.setTabOrder(self.wantInfo, self.wantError)
		MainWindow.setTabOrder(self.wantError, self.wantAll)
		MainWindow.setTabOrder(self.wantAll, self.clearAll)
		MainWindow.setTabOrder(self.clearAll, self.colprefs)
		MainWindow.setTabOrder(self.colprefs, self.match)
		MainWindow.setTabOrder(self.match, self.useRegexp)
		MainWindow.setTabOrder(self.useRegexp, self.search)
		MainWindow.setTabOrder(self.search, self.logRecordTable)
		MainWindow.setTabOrder(self.logRecordTable, self.propertyTable)

	def setupPcef(self):
		import os
		sys.path.append(os.path.dirname(os.path.dirname(__file__))+'/pcef')
		from pcef.core import QGenericCodeEdit
		from pcef.core import QGenericCodeEdit
		self.editor = QGenericCodeEdit()
		self.pathLineEdit = QtGui.QLineEdit(self)
		self.openDirButton = QtGui.QPushButton('Open Parent Folder')

		layout1 = QtGui.QHBoxLayout()
		layout1.addWidget(self.pathLineEdit)
		layout1.addWidget(self.openDirButton)

		editorWidget = QtGui.QWidget(self)

		layout = QtGui.QVBoxLayout(self)
		layout.addLayout(layout1)
		layout.addWidget(self.editor)
		editorWidget.setLayout(layout)
		return editorWidget

##	def setupPyqode(self):
##		import os
##		sys.path.append(os.path.dirname(os.path.dirname(__file__))+'\\pyqode.qt')
##		sys.path.append(os.path.dirname(os.path.dirname(__file__))+'\\pyqode.core')
##
##		from pyqode.core import api
##		from pyqode.core import modes
##		from pyqode.core import panels
##		from pyqode.qt import QtWidgets
##
##		api.CodeEdit._DEFAULT_FONT = 'Courier'
##		self.editorWidget = editor = api.CodeEdit()
##		editor.use_spaces_instead_of_tabs = False
##
##		# start the backend as soon as possible
##		editor.backend.start('server.py')
##
##		# append some modes and panels
##		editor.modes.append(modes.CodeCompletionMode())
##		editor.modes.append(modes.CaretLineHighlighterMode())
##		editor.modes.append(modes.IndenterMode())
##
##		syntax = editor.modes.append(modes.PygmentsSyntaxHighlighter(editor.document()))
##		syntax.fold_detector = api.IndentFoldDetector()
##
##		editor.panels.append(panels.SearchAndReplacePanel(),
##			                 api.Panel.Position.BOTTOM)
##
##		editor.panels.append(panels.LineNumberPanel())
##		editor.panels.append(panels.FoldingPanel())
##
##		#from pcef.core import QGenericCodeEdit
##		self.pathLineEdit = QtGui.QLineEdit(self)
##		self.openDirButton = QtGui.QPushButton('Open Parent Folder')
##
##		toolbarLayout = QtGui.QHBoxLayout()
##		toolbarLayout.addWidget(self.pathLineEdit)
##		toolbarLayout.addWidget(self.openDirButton)
##
##		self.editorPanel = QtGui.QWidget(self)
##
##		layout = QtGui.QVBoxLayout(self.editorPanel)
##		layout.addWidget(self.editorPanel)
##		layout.addLayout(toolbarLayout)
##		#self.editorPanel.setLayout(layout)
##
##		#editorWidget.setLayout(layout)


	def retranslateUi(self, MainWindow):
		MainWindow.setWindowTitle(QtGui.QApplication.translate("MainWindow", "Python Log Viewer", None, QtGui.QApplication.UnicodeUTF8))
		self.toolButton.setText(QtGui.QApplication.translate("MainWindow", "...", None, QtGui.QApplication.UnicodeUTF8))
		self.toolButton_2.setText(QtGui.QApplication.translate("MainWindow", "...", None, QtGui.QApplication.UnicodeUTF8))
		self.wantDebug.setText(QtGui.QApplication.translate("MainWindow", "&DEBUG", None, QtGui.QApplication.UnicodeUTF8))
		self.wantInfo.setText(QtGui.QApplication.translate("MainWindow", "&INFO", None, QtGui.QApplication.UnicodeUTF8))
		self.clearAll.setToolTip(QtGui.QApplication.translate("MainWindow", "Clear all records", None, QtGui.QApplication.UnicodeUTF8))
		self.clearAll.setText(QtGui.QApplication.translate("MainWindow", "&Clear", None, QtGui.QApplication.UnicodeUTF8))
		self.colprefs.setText(QtGui.QApplication.translate("MainWindow", "C&olumns ...", None, QtGui.QApplication.UnicodeUTF8))
		self.wantCritical.setText(QtGui.QApplication.translate("MainWindow", "C&RITICAL", None, QtGui.QApplication.UnicodeUTF8))
		self.wantAll.setText(QtGui.QApplication.translate("MainWindow", "&All", None, QtGui.QApplication.UnicodeUTF8))
		self.wantError.setText(QtGui.QApplication.translate("MainWindow", "&ERROR", None, QtGui.QApplication.UnicodeUTF8))
		self.wantWarning.setText(QtGui.QApplication.translate("MainWindow", "&WARNING", None, QtGui.QApplication.UnicodeUTF8))
		self.search.setText(QtGui.QApplication.translate("MainWindow", "&Search", None, QtGui.QApplication.UnicodeUTF8))
		self.matchlabel.setText(QtGui.QApplication.translate("MainWindow", "&Match in message:", None, QtGui.QApplication.UnicodeUTF8))
		self.useRegexp.setText(QtGui.QApplication.translate("MainWindow", "Regex", None, QtGui.QApplication.UnicodeUTF8))
		self.menu_Help.setTitle(QtGui.QApplication.translate("MainWindow", "&Help", None, QtGui.QApplication.UnicodeUTF8))
		self.action_About.setText(QtGui.QApplication.translate("MainWindow", "&About", None, QtGui.QApplication.UnicodeUTF8))

from splitters import Splitter
from tables import PropertyTable, LogRecordTable, LoggerTree


class EditorPanel(QtGui.QWidget):
	def __init__(self, parent):
		super(EditorPanel, self).__init__(parent)
		self.editor = self.setupEditor()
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
		import os
		sys.path.append(os.path.dirname(os.path.dirname(__file__))+'\\pyqode.qt')
		sys.path.append(os.path.dirname(os.path.dirname(__file__))+'\\pyqode.core')

		from pyqode.core import api
		from pyqode.core import modes
		from pyqode.core import panels
		from pyqode.qt import QtWidgets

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



if __name__=='__main__':
	import sys
	app = QtGui.QApplication(sys.argv)
	#app.setStyle("Plastique")
	MainWindow = QtGui.QMainWindow()
	ui = Ui_MainWindow()
	ui.setupUi(MainWindow)
	MainWindow.show()
	sys.exit(app.exec_())