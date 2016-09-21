#!/usr/bin/python
# -*- coding: utf-8-*-

import sys, random
import qshot.config as CONFIG
from qshot.qt.QtGui import *
from qshot.qt.QtCore import *
from qshot.qt import QtCore, QtGui
from qshot.lib.dicts import odict
from qshot.lib.debug import ANIMALS
import qshot.loggers
NAG = qshot.loggers.annoying_logging['qt.widgets.CheckBoxCombo']

class ComboModel(QStandardItemModel):
	def __init__(self, *args):
		super(ComboModel, self).__init__(*args)
		self.childItems = []

	def columnCount(self, parent=QtCore.QModelIndex()):
		return 1

	def rowCount(self, parent=QtCore.QModelIndex()):
		return len(self.childItems)

class fck(QtGui.QStyledItemDelegate):
	def paint(self, painter, option, index):
		option.state &= ~QtGui.QStyle.State_HasFocus # fuck you, qt
		super(fck, self).paint(painter, option, index)

class ComboView(QtGui.QListView):
	tabKeyPressed = QtCore.pyqtSignal(object)
	enterKeyPressed = QtCore.pyqtSignal(object)
	hideView = QtCore.pyqtSignal()

	__debug = qshot.loggers.register_logger('qtlib.widgets.ComboView').debug \
		    if NAG else lambda *x: x

	def __init__(self, parent):
		super(ComboView, self).__init__(parent)
		self.setFocusPolicy(Qt.NoFocus)
		self.setMouseTracking(True)
		self.setStyleSheet("""QListView::item:hover {
		                          background: rgb(57, 102, 157)
		                         }""")
		self.setItemDelegate(fck(self))

	def event(self, event):
		if (event.type()==QEvent.KeyPress) and (event.key()==Qt.Key_Tab):
			self.__debug('emit tabKeyPressed')
			self.tabKeyPressed.emit(event)
			return True
		if (event.type()==QEvent.KeyPress) \
		   and event.matches(QKeySequence.InsertParagraphSeparator):
			self.__debug('emit enterKeyPressed')
			self.enterKeyPressed.emit(event)
			return False
		#return MAYA_EVENT_HACK(self, event)
		return QtGui.QListView.event(self, event)

	def mouseReleaseEvent(self, event):
		'''Figure out if user clicked a checkBox or the text area, based on mouse position.'''
		pos =  event.pos()
		self.__debug(str(pos))
		self.CLICKED_CHECKBOX = pos.x() < 17
		return super(ComboView, self).mouseReleaseEvent(event)

	def hideEvent(self, event):
		self.__debug('')
		super(ComboView, self).hideEvent(event)
		self.hideView.emit()


class CheckBoxCombo(QComboBox):
	# changed signal is emitted by onClicked and onEditTextChanged
	# This happens while combo view is still visible or while editing the text
	checkStateChanged = QtCore.pyqtSignal(list)
	finishedEditing = QtCore.pyqtSignal(list)
	#tabKeyPressed = QtCore.pyqtSignal(object)
	enterKeyPressed = QtCore.pyqtSignal(object)

	__debug = qshot.loggers.register_logger('qt.widgets.CheckBoxCombo').debug
	__debug2 = qshot.loggers.register_logger('qt.widgets.CheckBoxCombo').debug \
		    if NAG else lambda *x: x
	__info = qshot.loggers.register_logger('qt.widgets.CheckBoxCombo').info

	def __init__(self,  parent=None, items=None, separator=' ', expandOnDoubleClick=True,
	             completion=False, completarooni=False):
		super(CheckBoxCombo, self).__init__(parent)
		self.__debug('')

		# don't animate combo dropdown
		# this clashes with lineEdit click open
		QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, False)

		self.children = []
		self.DATA = items
		self.selected = []
		self.texts = []
		self.orig_data = None
		self.separator = separator
		self.maxHeight = 400
		self.expandOnDoubleClick = expandOnDoubleClick
		self.completion = completion
		self.completarooni = completarooni
		self._lastEmit = []

		self.setFocusPolicy(Qt.NoFocus)
		self.setStyleSheet('QComboBox QAbstractItemView { outline: 0px;}')

		self.CHECKED = []
		self.setEditable(False)

		if self.completion:
			self.completer = QCompleter(self)
			# always show all completions
			self.completer.setCompletionMode(QCompleter.UnfilteredPopupCompletion)
			self.pFilterModel = QSortFilterProxyModel(self)
			self.pFilterModel.setFilterCaseSensitivity(Qt.CaseInsensitive)

			self.completer.setPopup(self.view())
			self.setCompleter(self.completer)

			self.lineEdit().textEdited[unicode].connect(self.pFilterModel.setFilterFixedString)

		self.setView(ComboView(self))
		#if self.completion:
		view = self.view()

		if items:
			self.addItems()

		if self.completion:
			# none of this shit works
			self.connect(view, QtCore.SIGNAL("clicked(QModelIndex)"), self.onClicked)
			self.connect(view.selectionModel(), QtCore.SIGNAL("activated(QModelIndex)"), self.onClicked)
			self.connect(view.selectionModel(), QtCore.SIGNAL("clicked(QModelIndex)"), self.onClicked)
			self.connect(view.selectionModel(), QtCore.SIGNAL("selectionChanged(QItemSelection)"), self.onClicked)
		else:
			#self.connect(view, QtCore.SIGNAL("clicked(QModelIndex)"), self.onClicked)
			self.view().clicked.connect(
			    lambda QModelIndex: self.onClicked(QModelIndex, 'self.view.clicked'))

			def fisk(mid):
				print 'CURRENT INDEX CHANGED', mid
			self.currentIndexChanged.connect(fisk)


		self.view().tabKeyPressed.connect(self.onTabKeyPressed)
		self.view().enterKeyPressed.connect(self.onEnterKey)
		self.view().hideView.connect(self.onViewHide)
		# Trying to make combo open when clicking lineEdit. Not working
		'''

##			self.view().clicked.connect(
##			    lambda QModelIndex: self.onClicked(QModelIndex, 'self.view.clicked'))

##		self.connect(view, QtCore.SIGNAL("tabPressed"), self.onTabKeyPressed)
##		self.connect(view, QtCore.SIGNAL("enterKeyPressed"), self.onEnterKey)
##		self.editTextChanged.connect(self.onEditTextChanged)
##		self.connect(self, QtCore.SIGNAL("editTextChanged(QString)"), self.onEditTextChanged)


##		ed = self.lineEdit()
##		ed.filter = mouseoverEvent(ed)
##		ed.installEventFilter(ed.filter)
##		self.connect(ed.filter, QtCore.SIGNAL("QtCore.QEvent.MouseButtonDblClick"),
##		             self.onLineEditDoubleClicked)
##		ed.expandOnDoubleClick = self.expandOnDoubleClick
##		ed.stupidHack = self.onLineEditDoubleClicked
		'''

	def getCheckedItems(self):
		self.__debug2('')
		checked = [item for item in self.children if item.checkState()]
		return checked

	def getCheckedData(self, key=''):
		self.__debug2('')
		items = self.getCheckedItems()
		if key:
			checked = []
			for item in items:
				if item.text() and not hasattr(item.DATA, 'silly_billy'):
					checked.append(item.DATA[key])
			return checked
		return [item.DATA for item in items]


	def addItems(self):
		self.__debug2('')
		if not self.orig_data:
			self.orig_data = self.DATA

		item = QtGui.QStandardItem('')
		item.setFlags(Qt.ItemIsEnabled)
		item.DATA = None
		self.DATA.insert(0, None)
		self.children.append(item)
		self.model().appendRow(item)

		for row in self.DATA[1:]:
			if not row:
				item = QtGui.QStandardItem('')
				self.children.append(item)
				self.model().appendRow(item)
			else:
				item = QtGui.QStandardItem(row.name)
				item.DATA = row
				row.ITEM = item
				row.item = item
				if row.icon:
					item.setIcon(row.icon.getQIcon())
				if hasattr(row, 'checkBox') and not row.checkBox:
					item.setFlags(Qt.ItemIsEnabled)
				else:
					item.setData(Qt.Unchecked, Qt.CheckStateRole)
					item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
				self.children.append(item)
				self.model().appendRow(item)

		self.model().childItems = self.children
		self.fitHeight()


	def onClicked(self, index, caller=''):
		clickedCheckBox = self.view().CLICKED_CHECKBOX
		self.__info('onClicked(%s, %s) clickedCheckBox: %s' % (index, caller, clickedCheckBox))

		rowNum = index.row()
		item = self.children[rowNum]
		helppperthings = ('Not started','Working','Approval','Work/Apr','Not Final', 'Apr/Final', '')

		if item.text() == 'Not started':
			for it in self.children:
				if it.text() in ('Not Ready','Ready','On Hold'):
					it.setData(Qt.Checked, Qt.CheckStateRole)
				elif it.text() not in helppperthings:
					it.setData(Qt.Unchecked, Qt.CheckStateRole)
			self.setValues(self.getCheckedItems(), False)
			return
		if item.text() == 'Working':
			for it in self.children:
				if it.text() in ('In Progress','View','Rejected','TechFix'):
					it.setData(Qt.Checked, Qt.CheckStateRole)
				elif it.text() not in helppperthings:
					it.setData(Qt.Unchecked, Qt.CheckStateRole)
			self.setValues(self.getCheckedItems(), False)
			return
		if item.text() == 'Approval':
			for it in self.children:
				if it.text() in ('View', 'View', 'To Approval',
				                'Approved', 'Rejected', 'TechCheck'):
					it.setData(Qt.Checked, Qt.CheckStateRole)
				elif it.text() not in helppperthings:
					it.setData(Qt.Unchecked, Qt.CheckStateRole)
			self.setValues(self.getCheckedItems(), False)
			return
		if item.text() == 'Work/Apr':
			for it in self.children:
				if it.text() not in ('Not Ready', 'Ready', 'Wishlist', 'Final', 'Omit')\
				   and it.text() not in helppperthings:
					it.setData(Qt.Checked, Qt.CheckStateRole)
				elif it.text() not in helppperthings:
					it.setData(Qt.Unchecked, Qt.CheckStateRole)
			self.setValues(self.getCheckedItems(), False)
			return
		if item.text() == 'Work/Apr/Final':
			for it in self.children:
				if it.text() not in ('Not Ready', 'Ready', 'Omit')\
				   and it.text() not in helppperthings:
					it.setData(Qt.Checked, Qt.CheckStateRole)
				elif it.text() not in helppperthings:
					it.setData(Qt.Unchecked, Qt.CheckStateRole)
			self.setValues(self.getCheckedItems(), False)
			return
		if item.text() == 'Apr/Final':
			for it in self.children:
				if it.text() in ('Wishlist', 'Approved','Final','Omit'):
					it.setData(Qt.Checked, Qt.CheckStateRole)
				elif it.text() not in helppperthings:
					it.setData(Qt.Unchecked, Qt.CheckStateRole)
			self.setValues(self.getCheckedItems(), False)
			return
		if item.text() == 'Not Final':
			for it in self.children:
				if it.text() not in ('Final','Wishlist', 'Omit')\
				   and it.text() not in helppperthings:
					it.setData(Qt.Checked, Qt.CheckStateRole)
				elif it.text() not in helppperthings:
					it.setData(Qt.Unchecked, Qt.CheckStateRole)
			self.setValues(self.getCheckedItems(), False)
			return

		if rowNum==0:
			self.setValues([], True)
			#return
			#self.setCheckState([])
			#self.setEditText('')


			checked = self.getCheckedItems()


	def setValues(self, items, singleLine=-1, blockSignals=False):
		self.__debug2('')
		values = items and [it.DATA for it in items] or []

		#prinxt '   setValues', values, singleLine

		if not items or singleLine:
			if items:
				self.lineEdit().setText(items[0].DATA.code)
			else:
				self.lineEdit().setText('')

			self.setCheckState(items)
			self.hidePopup()

##		elif singleLine:
####			# if lineEdit_showCode
####			if values[0] and values[0] not in self.values_by_code:
####				values[0] = self.values_by_name[values[0]].code
##
##			self.lineEdit().setText(rows[0].code)
##			self.setCheckState(items)
##			self.hidePopup()

		else:
			sep = [self.separator+' ', self.separator][self.separator==' ']
			text = sep.join([v.code.strip() for v in values if v not in ('',None)])
			self.lineEdit().setText(text)

		if not blockSignals:
			self.checkStateChanged.emit(values)

##		for i, value in enumerate(values):
##			self.setCheckState(values)

	def setValues2(self, items, singleLine=-1, blockSignals=False):
		""" Accepts code string"""
		self.__debug2('')
		values = []
		for it in items:
			if isinstance(it, basestring):
				entries = [e for e in self.DATA if e and e.code==it]
				if entries:
					values.append(entries[0])
			else:
				values.append(it.DATA)

		if not values or singleLine:
			if values:
				self.lineEdit().setText(values[0].code)
			else:
				self.lineEdit().setText('')

			self.setCheckState2(values)
			self.hidePopup()

		else:
			sep = [self.separator+' ', self.separator][self.separator==' ']
			text = sep.join([v.code.strip() for v in values])
			self.lineEdit().setText(text)

		if not blockSignals:
			self.checkStateChanged.emit(values)


	def setValues3(self, items, singleLine=-1, blockSignals=False):
		""" Accepts code string.

		This does NOT take singleLine as an argument. No idea what that was for"""
		self.__debug2('')
		values = []
		for it in items:
			if isinstance(it, basestring):
				entries = [e for e in self.DATA if e and e.code==it]
				if entries:
					values.append(entries[0])
			else:
				values.append(it.DATA)

		sep = [self.separator+' ', self.separator][self.separator==' ']
		text = sep.join([v.code.strip() for v in values])
		self.lineEdit().setText(text)
		self.setCheckState2(values)

		if not blockSignals:
			self.checkStateChanged.emit(values)


	def onViewHide(self):
		self.__debug2('')
		checked = self.getCheckedData()
		self._lastEmit = checked
		self.finishedEditing.emit(checked)


	def hidePopup(self):
		self.__debug2('')
		if self.lineEdit().MOUSE_WAS_JUST_PRESSED:
			print 'MOUSE_WAS_JUST_PRESSED'
			return
		super(CheckBoxCombo, self).hidePopup()
####	# ebba: poo8k  b6ghjj mk,iipl  mmu


##	def setCheckStateFromText(self, text=''):
##		'''Set check state on items based on editText'''
##		self.__debug2('')
##		self.setCheckState(text.split(self.separator))
##
##
##	def setCheckState(self, checkedItems):
##		self.__debug2('')
##		self.blockSignals(True)
##		checkedItems = checkedItems or []
##
##		for item in self.children:
##			if item.text():
##				if item in checkedItems:
##					item.setData(Qt.Checked, Qt.CheckStateRole)
##				else:
##					item.setData(Qt.Unchecked, Qt.CheckStateRole) # QVariant(Qt.Unchecked)
##		self.blockSignals(False)


	def setCheckState2(self, checkedItems):
		"""Takes code strings"""
		self.__debug2('')
		self.blockSignals(True)

		for i, item in enumerate(checkedItems):
			if not isinstance(item, basestring):
				checkedItems[i] = item.code

		for item in self.children[1:]:
			if hasattr(item, 'DATA') and item.DATA.code in checkedItems:
				item.setData(Qt.Checked, Qt.CheckStateRole)
			else:
				item.setData(Qt.Unchecked, Qt.CheckStateRole) # QVariant(Qt.Unchecked)
		self.blockSignals(False)


	def keyPressEvent(self, event): # blahhrgh
		'''Expands combo when alt is pressed. Extends ``QComboBox.event``.'''
		self.__debug2('')
		#if (event.type()==QEvent.KeyPress) and event.key()==16777237:
		if (event.modifiers() & Qt.AltModifier):
			print 'CheckBoxCombo.keyPressEvent'
			self.showPopup()
		return super(CheckBoxCombo, self).keyPressEvent(event)


	def onTabKeyPressed(self, *args):
		'''Hide combo popup.'''
		self.__debug2('')
		print 'CheckBoxCombo.onTabKeyPressed', args
		self.hidePopup()
		checked = self.getCheckedData()
		# do we really need to emit here_ Isnt it covered by onViewHide?
		if checked == self._lastEmit:
			return
		self._lastEmit = checked
		self.finishedEditing.emit(checked)
		#self.tabKeyPressed.emit(self.CHECKED)

##	def focusOutEvent(self,event):
##		self.__debug('')
##		#self.finishedEditing.emit(self.CHECKED)
##		checked = self.getCheckedData()
##		#self.finishedEditing.emit(checked)
##		super(CheckBoxCombo, self).focusOutEvent(event)


	def onEnterKey(self, *args):
		'''THIS DOESNT BLOODY WORK!
		Avoid having enter key make the active list item the ONLY checked
		one; and to uncheck items when hitting enter over checked ones.'''
		self.__debug2('')
		self.setCurrentIndex(0)
		self.setValues3([], True)


	def setModel(self, model):
		self.__debug2('')
		super(CheckBoxCombo, self).setModel(model)
		if self.completion:
			self.pFilterModel.setSourceModel(model)
			self.completer.setModel(self.pFilterModel)
			self.m = self.model()
			self.m.childItems = self.children
		else:
			model.childItems = self.children


	def setModelColumn(self, column):
		self.__debug2('')
		if self.completion:
			self.completer.setCompletionColumn(column)
			self.pFilterModel.setFilterKeyColumn(column)
		super(CheckBoxCombo, self).setModelColumn(column)


	def view(self):
		self.__debug2('')
		if self.completion:
			view = self.completer.popup()
			view.connect(view.selectionModel(),
			             QtCore.SIGNAL("clicked(QModelIndex)"),
			             self.onClicked)
			view.connect(view.selectionModel(),
			             QtCore.SIGNAL("expanded(QModelIndex)"),
			             self.onExpanded)
			view.connect(view.selectionModel(),
			             QtCore.SIGNAL("selectionChanged(QItemSelection, QItemSelection)"),
			             self.onEntered)
			return view
		else:
			return super(CheckBoxCombo, self).view()

	def index(self):
		return self.currentIndex()

	def text(self):
		return self.lineEdit().text()


	def fitHeight(self, maxHeight=None):
		self.__debug2('')
		maxHeight = maxHeight or self.maxHeight
		v=self.view()
		h = len(self.children)*13
		v.setMinimumHeight(h<maxHeight and h or maxHeight)

def comboDemo():
	app = QtGui.QApplication(sys.argv)
	dialog = QtGui.QDialog()
	dialog.resize(200, 50)

	verticalLayout = QtGui.QVBoxLayout(dialog)

	label = QtGui.QLabel(dialog)
	verticalLayout.addWidget(label)

	combo = checkBoxCombo(dialog, ANIMALS, separator=',')
	#combo.setChecked(['baboon', 'aardvark'])
	verticalLayout.addWidget(combo)

	def onCheckStateChanged(values):
		label.setText(', '.join(values.code))
	combo.checkStateChanged.connect(onCheckStateChanged)

	dialog.show()
	sys.exit(app.exec_())

if __name__ == "__main__":
	comboDemo()