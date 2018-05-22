# -*- coding: utf-8 -*-
# Copyright © 2011 by Vinay Sajip. All rights reserved. See accompanying LICENSE.txt for details.
from _qt import QtCore, QtGui
import logging

logger = logging.getLogger(__name__)

class _BaseTable(QtGui.QTableView):
	def __init__(self, parent):
		super(_BaseTable, self).__init__(parent)
		self._context_items = []
		self.setupUi(self)
		self.setToolTip(self.__class__.__name__)

	def setupUi(self, w):
		pass

	@property
	def context_actions(self):
		return self._context_items

		##"""
		##decrepated by jj
		##actions = list(self.context_actions)
		##if actions:
		##    menu = QtGui.QMenu(self)
		##    for action_or_menu in actions:
		##        if isinstance(action_or_menu, QtGui.QAction):
		##            menu.addAction(action_or_menu)
		##        else:
		##            menu.addMenu(action_or_menu)
		##    menu.exec_(event.globalPos())
		##"""


class LogRecordTable(_BaseTable):
	set_filters = QtCore.pyqtSignal(bool, str, str)
	wheelScrolled = QtCore.Signal()
##	edit_ignorelist = QtCore.pyqtSignal()

	def setupUi(self, w):
		super(LogRecordTable, self).setupUi(w)
		self.action_cols = QtGui.QAction("&Columns", self)
		self._context_items.append(self.action_cols)
		self.setToolTip('LogRecordTable - LogRecordModel>FilterRecordModel')

	def wheelEvent(self, event):
		super(LogRecordTable, self).wheelEvent(event)
		self.wheelScrolled.emit()

	def contextMenuEvent(self, event):
		currentIndex = self.selectionModel().currentIndex()
		data = currentIndex.data()
		col_num = currentIndex.column()

		filterModel = currentIndex.model()
		sourceModel = filterModel.sourceModel()
		column = sourceModel._columns[col_num]
		# jj

##		menu = QtGui.QMenu(self)
##
##		action = QtGui.QAction(self)
##		action.setText("Ignore %i %s value: '%s'" % (col_num, column.title, data))
##		action.triggered.connect(
##			lambda x: self.set_filters.emit(True, column.name, data))
##		menu.addAction(action)
##
##
##		action = QtGui.QAction(self)
##		action.setText("Edit Ignored Items")
##		action.triggered.connect(self.edit_ignorelist)
##		menu.addAction(action)
##		menu.exec_(event.globalPos())


class PropertyTable(_BaseTable): # uses PropertySheetModel
	def setupUi(self, w):
		self.horizontalHeader().setStretchLastSection(True)
		self.setToolTip('PropertyTable')


class LoggerTree(QtGui.QTreeView):
	def contextMenuEvent(self, event):
		self.setToolTip('LoggerTree/LogListModel')


class FiltersDialog(QtGui.QMainWindow):
	save = QtCore.pyqtSignal(str)
	def __init__(self, parent, text):
		QtGui.QDialog.__init__(self, parent)
		self.centralWidget = QtGui.QWidget()
		self.setCentralWidget(self.centralWidget)

		self.layout = QtGui.QVBoxLayout(self.centralWidget)

		self.textBox = QtGui.QTextBrowser()
		self.textBox.setText(text)
		self.textBox.setStyleSheet('font: 9pt "courier";')
		self.layout.addWidget(self.textBox)

		self.saveButton = QtGui.QPushButton('Save')
		self.layout.addWidget(self.saveButton)
		self.saveButton.clicked.connect(self.on_save)

		self.setWindowTitle('Filters')
		self.setMinimumSize(300, 500)
		#self.setMaximumWidth(200)

		action_quit = QtGui.QAction(self.centralWidget)
		action_quit.setShortcut('esc')
		action_quit.triggered.connect(self.close)
		self.centralWidget.addAction(action_quit)

		self.show()

	def on_save(self, *x):
		self.save.emit(self.textBox.text())
		self.close()