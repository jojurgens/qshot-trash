"""
`qshot.qt.widgets.checkboxCombo.CheckBoxCombo`
is only used by
`qshot.gui.widgets.statusCombo.IconCheckBoxCombo`.
But `IconCheckBoxCombo` is used by...
 * `qshot.entities.assetfile.page.assetfile_toolbar.GalleryStatusCombo`
 * `qshot.apps.taskstatus.gui.ToolBar`
 * `qshot.gui.sidebar.sidebar_taskfilters.StatusCombo`
 * `qshot.entities.version.page.version_toolbar.ToolBar.addStepCombo()`

Meanwhile, `qshot.qt.widgets.checkBoxCombo2015.CheckBoxCombo2015` is used by
 * candidate_toolbar
 * `qshot.gui.sidebar.sidebar_comborow.ClearableComboWidget`

ClearableComboWidget is used buy  shot sidebar and a bunch of sidebars that inherit from this.

This is all quite a mess, which we WILL clean up in due time - I promise
"""
from __future__ import print_function
import sys, random
import qshot
import qshot.config as CONFIG
import qshot.qt
from qshot.qt.QtGui import *
from qshot.qt.QtCore import *
from qshot.qt import QtCore, QtGui

from qshot import loggers
from qshot.qsix import unicode
from qshot.qsix import basestring
NAG = CONFIG.debug2.ANNOYING_LOGGING['qt.widgets.CheckBoxCombo']

class ComboModel(QStandardItemModel):
	def __init__(self, *args):
		super(ComboModel, self).__init__(*args)
		self.childItems = []

	def columnCount(self, parent=QtCore.QModelIndex()):
		return 1

	def rowCount(self, parent=QtCore.QModelIndex()):
		return len(self.childItems)

class _StyledDelegate(QtGui.QStyledItemDelegate):
	def paint(self, painter, option, index):
		option.state &= ~QtGui.QStyle.State_HasFocus # stupid qt
		super(_StyledDelegate, self).paint(painter, option, index)

class ComboView(QtGui.QListView):
	tabKeyPressed = QtCore.Signal(object)
	enterKeyPressed = QtCore.Signal(object)
	hideView = QtCore.Signal()

	_log = loggers.getLogger(__name__+'.ComboView')

	def __init__(self, parent):
		super(ComboView, self).__init__(parent)
		self.setFocusPolicy(Qt.NoFocus)
		self.setMouseTracking(True)
		self.setStyleSheet('QListView::item:hover{background: rgb(57, 102, 157)}')
		self.setItemDelegate(_StyledDelegate(self))

	def event(self, event):
		if isinstance(event, QtGui.QWidgetItem):
			try:
				raise RuntimeError('event is QWidgetItem')
			except:
				qshot.report_exception()
				qshot.RAISE_HELL(event is QWidgetItem)
		try:

			"""
		if (event.type()==QEvent.KeyPress) and (event.key()==Qt.Key_Tab): # PySide2 error
			self._log.nag('emit tabKeyPressed')
			self.tabKeyPressed.emit(event)
			return True
		if (event.type()==QEvent.KeyPress) \
		   and event.matches(QKeySequence.InsertParagraphSeparator):
			self._log.nag('emit enterKeyPressed')
			self.enterKeyPressed.emit(event)
			return False
			"""
			if event.type()==QEvent.KeyPress:
				if event.key()==Qt.Key_Tab:
					self._log.nag('emit tabKeyPressed')
					self.tabKeyPressed.emit(event)
					return True
				if  event.matches(QKeySequence.InsertParagraphSeparator):
					self._log.nag('emit enterKeyPressed')
					self.enterKeyPressed.emit(event)
					return False
			return QtGui.QListView.event(self, event)
		except:
			qshot.report_exception()


	def mouseReleaseEvent(self, event):
		'''Figure out if user clicked a checkBox or the text area, based on mouse position.'''
		pos =  event.pos()
		self.CLICKED_CHECKBOX = pos.x() < 17
		return super(ComboView, self).mouseReleaseEvent(event)

	def hideEvent(self, event):
		super(ComboView, self).hideEvent(event)
		self.hideView.emit()


class CheckBoxCombo(QComboBox):
	# `changed` signal is emitted by `onClicked` and `onEditTextChanged`
	# This happens while combo view is still visible or while editing the text
	checkStateChanged = QtCore.Signal(list)
	finishedEditing = QtCore.Signal(list)

	_log = loggers.getLogger(__name__+'.CheckBoxCombo')

	def __init__(self,  parent=None, items=None, separator=' ', expandOnDoubleClick=True,
	             completion=False, completarooni=False, objectName2018=''):
		super(CheckBoxCombo, self).__init__(parent)
		if objectName2018:
			qshot.qt.setStrictObjectName(self, objectName2018)
		self._log.nag('')

		# Disable combo dropdown animation (this clashes with lineEdit click open)
		QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, False)
		#self.setInsertPolicy(QtGui.QComboBox.NoInsert)

		self.children = []
		self.DATA = items
		self.selected = []
		self.texts = []
		self.orig_data = None
		self.separator = ' ' if separator is None else separator
		self.maxHeight = 400
		self.expandOnDoubleClick = expandOnDoubleClick
		self.completion = completion
		self.completarooni = completarooni
		self._lastEmit = []

		self.setFocusPolicy(Qt.NoFocus)
		self.setStyleSheet('QComboBox QAbstractItemView { outline: 0px;}')

		self.CHECKED = []
		self.setEditable(False)
		if objectName2018:
			qshot.qt.setStrictObjectName(self, objectName2018)

		if self.completion:
			# I dont think completer is working
			self.completer = QCompleter(self)
			# always show all completions
			self.completer.setCompletionMode(QCompleter.UnfilteredPopupCompletion)
			self.pFilterModel = QSortFilterProxyModel(self)
			self.pFilterModel.setFilterCaseSensitivity(Qt.CaseInsensitive)

			self.completer.setPopup(self.view())
			self.setCompleter(self.completer)

			self.lineEdit().textEdited[unicode].connect(self.pFilterModel.setFilterFixedString)

		self.setView(ComboView(self))
		view = self.view()

		if items:
			self._addCheckableComboItems()

		if self.completion:
			self.view.clicked.connect(self.onClicked)
			self.view.selectionModel().activated.connect(self.onClicked)
			self.view.selectionModel().clicked.connect(self.onClicked)
			self.view.selectionModel().selectionChanged.connect(self.onClicked)
		else:
			self.view().clicked.connect(
			    lambda QModelIndex: self.onClicked(QModelIndex, 'self.view.clicked'))

		self.view().tabKeyPressed.connect(self.onTabKeyPressed)
		self.view().enterKeyPressed.connect(self.onEnterKey)
		self.view().hideView.connect(self.onViewHide)

		# git:0f4784c4 Trying to make combo open when clicking lineEdit. Not working

	def getCheckedItems(self):
		if NAG: self._log.nag2('')
		checked = [item for item in self.children if item.checkState()]
		return checked

	def getCheckedData(self, key=''):
		if NAG: self._log.nag2('')
		items = self.getCheckedItems()
		if key:
			checked = []
			for item in items:
				if item.text() and not hasattr(item.DATA, 'silly_billy'):
					checked.append(item.DATA[key])
			return checked
		return [item.DATA for item in items]

	_addCheckableComboItems = lambda slf, *x, **xx: slf.addItems(secret='sdlk', *x, **xx)
	def addItems(self, items=None, firstEmpty=True, secret='', blockSignals=False):
		if not secret:
			qshot.RAISE_HELL('oh no')
		if NAG: self._log.nag2('')
		if blockSignals:
			signalsBlocked = self.signalsBlocked()
			self.blockSignals(True)
		if items:
			self.DATA = items
		else:
			self.DATA # breakpoint - this code is such unbearable shit
		if not self.orig_data:
			self.orig_data = self.DATA
		if firstEmpty:
			item = QtGui.QStandardItem('')
			item.setFlags(Qt.ItemIsEnabled)
			item.DATA = None
			self.DATA.insert(0, None)
			self.children.append(item)
			self.model().appendRow(item)

		startAt = 1 if firstEmpty else 0
		for row in self.DATA[startAt:]:
			refactorUgliness = ('qshot.config.tasks.step.Step' in str(type(row))
			                    or 'qshot.config.tasks.status.Status' in str(type(row)))
			if not row:
				item = QtGui.QStandardItem('')
			elif isinstance(row, basestring) and not refactorUgliness:
				qshot.RAISE_HELL('combo items are string')
				item = QtGui.QStandardItem(row)
				item.DATA = row
			else:
				if not isinstance(row, dict) and not refactorUgliness:
					qshot.RAISE_HELL('kgljgkihg')
					if 'Benny' not in str(row) and 'Billy' not in str(row): # idiot refactor
						row #breakpoint
				#	if 'RenderTypeCombo' not in self.objectName():
				#		qshot.RAISE_HELL('combo items are dict')
				#	item = QtGui.QStandardItem(row['name'])
				#	item.DATA = row
				#	if row['icon']:
				#		# support path and QIcon here
				#		item.setIcon(row['icon'].getQIcon())
				#elif hasattr(row, 'code'):
				item = QtGui.QStandardItem(row.get('name', row['code']))
				item.DATA = row
				##row['ITEM_oh_yes_deprecate_this'] = item
				##row['item_oh_yes_deprecate_this'] = item
				##item.DATA_oh_yes_deprecate_this = row
				if row['icon']:
					item.setIcon(row['icon'].getQIcon())
				#if getattr(row, 'comboItemCheckable', None) is not False:
				#	item.setFlags(Qt.ItemIsEnabled)
				item.setData(Qt.Unchecked, Qt.CheckStateRole)
				item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
				#elif isinstance(row, basestring):
				#	qshot.RAISE_HELL('combo items are string')
				#	item = QtGui.QStandardItem(row)
				#	item.DATA = row
				#else:
				#	raise TypeError('CheckBoxCombo item')
			self.children.append(item)
			self.model().appendRow(item)

		self.model().childItems = self.children
		self.fitHeight()
		if self.lineEdit():
			self.lineEdit().values = self.DATA

		if blockSignals and not signalsBlocked:
			self.blockSignals(False)

	def onClicked(self, index, caller=''):
		clickedCheckBox = self.view().CLICKED_CHECKBOX
		self._log.debug('clickedCheckBox: %s' % (clickedCheckBox))

		rowNum = index.row()
		item = self.children[rowNum]
		if clickedCheckBox:
			checked = self.getCheckedItems()
			self._setCheckboxComboValues(checked, blockSignals=False, hidePopup=False)
		else:
			# todo: should we hide popup if clicking first, empty row
			self._setCheckboxComboValues([item], blockSignals=False, hidePopup=True)

	def setValues(self, items, blockSignals, hidePopup=False, setCheckState=True):
		if NAG: self._log.nag2('')
		values = []
		for it in items:
			if isinstance(it, dict):
				it = it['code']
			if isinstance(it, basestring):
				entries = [e for e in self.DATA if e and e['code']==it]
				if entries:
					values.append(entries[0])
			elif isinstance(it, QtGui.QStandardItem):
				# ugly hack
				values.append(it.DATA)
		values = [x for x in values if x]
		sep = [self.separator+' ', self.separator][self.separator==' ']
		text = sep.join([v['code'].strip() for v in values])


		if setCheckState:
			self.setCheckState2(values)

		if self.lineEdit():
			self.lineEdit().setText(text)
			self.lineEdit().repaint()

		if hidePopup:
			self.hidePopup()

		if not blockSignals:
			self.checkStateChanged.emit(values)
	_setCheckboxComboValues = setValues # unique name for easier searching

	def onViewHide(self):
		if NAG: self._log.nag2('')
		checked = self.getCheckedData()
		self._lastEmit = checked
		if NAG: self._log.nag('emit finishedEditing')
		self.finishedEditing.emit(checked)

	def hidePopup(self):
		if NAG: self._log.nag2('')
		if getattr(self.lineEdit(), 'MOUSE_WAS_JUST_PRESSED', False):
			return
		super(CheckBoxCombo, self).hidePopup()
####	# ebba: poo8k  b6ghjj mk,iipl  mmu

	def setCheckState2(self, checkedItems, blockSignals=True):
		"""Takes code strings"""
		if NAG: self._log.nag2('')
		if blockSignals:
			self.blockSignals(True)

		for i, item in enumerate(checkedItems):
			if not isinstance(item, basestring):
				checkedItems[i] = item['code']

		for item in self.children:
			if (getattr(item, 'DATA', None)
			    and item.DATA['code'] in checkedItems):
				item.setData(Qt.Checked, Qt.CheckStateRole)
			else:
				item.setData(Qt.Unchecked, Qt.CheckStateRole) # QVariant(Qt.Unchecked)
		if blockSignals:
			self.blockSignals(False)

	def keyPressEvent(self, event): # blahhrgh
		'''Expands combo when alt is pressed. Extends QComboBox.event.'''
		if NAG: self._log.nag2('')
		#if (event.type()==QEvent.KeyPress) and event.key()==16777237:
		if (event.modifiers() & Qt.AltModifier):
			print('CheckBoxCombo.keyPressEvent')
			self.showPopup()
		return super(CheckBoxCombo, self).keyPressEvent(event)

	def onTabKeyPressed(self, *args):
		'''Hide combo popup.'''
		if NAG: self._log.nag2('')
		print('CheckBoxCombo.onTabKeyPressed %s' % args)
		self.hidePopup()
		checked = self.getCheckedData()
		# do we really need to emit here_ Isnt it covered by onViewHide?
		if checked == self._lastEmit:
			return
		self._lastEmit = checked
		self.finishedEditing.emit(checked)

	def onEnterKey(self, *args):
		'''THIS DOESNT BLOODY WORK!
		Avoid having enter key make the active list item the ONLY checked
		one; and to uncheck items when hitting enter over checked ones.'''
		if NAG: self._log.nag2('')
		self.setCurrentIndex(0)
		self._setCheckboxComboValues([], True)

	def setModel(self, model):
		if NAG: self._log.nag2('')
		super(CheckBoxCombo, self).setModel(model)
		if self.completion:
			self.pFilterModel.setSourceModel(model)
			self.completer.setModel(self.pFilterModel)
			self.m = self.model()
			self.m.childItems = self.children
		else:
			model.childItems = self.children

	def setModelColumn(self, column):
		if NAG: self._log.nag2('')
		if self.completion:
			self.completer.setCompletionColumn(column)
			self.pFilterModel.setFilterKeyColumn(column)
		super(CheckBoxCombo, self).setModelColumn(column)

	def view(self):
		if NAG: self._log.nag2('')
		if self.completion:
			view = self.completer.popup()
			view.selectionModel().clicked.connect(self.onClicked)
			view.selectionModel().expanded.connect(self.onExpanded)
			view.selectionModel().selectionChanged.connect(self.onEntered)
			return view
		else:
			return super(CheckBoxCombo, self).view()

	def index(self):
		return self.currentIndex()

	def text(self):
		return self.lineEdit().text()

	def fitHeight(self, maxHeight=None):
		if NAG: self._log.nag2('')
		maxHeight = maxHeight or self.maxHeight
		v=self.view()
		h = len(self.children)*13
		v.setMinimumHeight(h<maxHeight and h or maxHeight)

	def clear(self):
		super(CheckBoxCombo, self).clear()
		self.children = []
		self.DATA = []
	_clearCheckableCombo = clear

def makeComboEntries(items, **kwargs):
	newItems = []
	for itemData in items:
		if isinstance(itemData, basestring):
			itemData = {'code': itemData}
		else:
			itemData = itemData.copy()

		data = {'code': itemData.pop('code', itemData.get('name', 'Stinky Pile of Shit'))}

		if 'name' in itemData:
			data['name'] = itemData.pop('name')
		else:
			data['name'] = ' '.join([x.capitalize()
		                          for x in data['code'].split('_')])
		data.update({
		    'id':        itemData.pop('id', None),
		    'icon':      itemData.pop('icon', None),
	        'checkable': itemData.pop('checkable', True),
		    'checked':   itemData.pop('checked', False),
		    'bobby':     itemData.pop('bobby', None),
		    'type':      itemData.pop('type', None), # ugly asset menu shotform config buaargs
		    'shortName': itemData.pop('shortName', itemData.pop('shortname', None))
		})
		if kwargs:
			for k, v in kwargs.items():
				if k in itemData:
					qshot.RAISE_HELL('%s specified in item entry AND argument' % k)
				else:
					data[k] = v

		newItems.append(data)

	return newItems

def setup(parent, data=None):
	combo = CheckBoxCombo(parent, None)#, completion=True)
	#lineEdit = _LineEdit(parent)
	#combo.setLineEdit(lineEdit)
	if data:
		data = makeComboEntries(data, helloYouFucker='checkBoxCombo.setup')
		combo._addCheckableComboItems(data)
	return combo

def _demo():
	import qshot.icons2 as qicons
	from qshot.lib.qdebug.testdata import ANIMALS
	qapp = QtGui.QApplication(sys.argv)
	dialog = QtGui.QDialog()
	dialog.resize(200, 50)

	verticalLayout = QtGui.QVBoxLayout(dialog)

	label = QtGui.QLabel(dialog)
	verticalLayout.addWidget(label)
	animals = [{'code': x, 'name': x, 'icon': qicons.qvisten.qvistenBlue}
	           for x in ANIMALS]
	combo = CheckBoxCombo(dialog, animals, separator=',')
	combo.setEditable(True)
	verticalLayout.addWidget(combo)

	def onCheckStateChanged(values):
		print('onCheckStateChanged')
		label.setText(', '.join(values))
	def onFinishedEditing(values):
		print('finishedEditing')

	combo.checkStateChanged.connect(onCheckStateChanged)
	combo.finishedEditing.connect(onFinishedEditing)

	dialog.show()
	combo._setCheckboxComboValues(['baboon', 'aardvark'], blockSignals=True)
	sys.exit(qapp.exec_())

if __name__ == "__main__":
	_demo()