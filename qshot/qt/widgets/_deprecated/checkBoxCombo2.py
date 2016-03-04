#!/usr/bin/python
# -*- coding: utf-8-*-

import sys, random, re
import fnmatch
from qshot.qt.QtGui import *
from qshot.qt.QtCore import *
from qshot.qt import QtCore, QtGui
import qshot.qt.widgets.checkBoxCombo_model_view as model_view

##def split(delimiters, string, maxsplit=0):
##    import re
##    regexPattern = '|'.join(map(re.escape, delimiters))
##    return re.split(regexPattern, string, maxsplit)

from qshot.loggers import get_logname, register_logger
_LOGNAME = get_logname(__file__)
LOGGING = True

QCOMPLETER = False
CHECKABLE = False
ALLOW_MULTIPLE_VALUES = True
SHOW_ALL_IF_NOTHING_WRITTEN = True
USE_NODE_MODEL = False
USE_FILTERPROXY = False

##class ComboModel(QStandardItemModel):
##	def __init__(self, *args):
##		super(ComboModel, self).__init__(*args)
##		self.childItems = []
##
##	def columnCount(self, parent=QtCore.QModelIndex()):
##		return 1
##
##	def rowCount(self, parent=QtCore.QModelIndex()):
##		return len(self.childItems)

class LLLL(QtGui.QLineEdit):
	def setText(self, text):
		super(LLLL, self).setText(text)


class CheckBoxCombo(QComboBox):
	# changed signal is emitted by onClicked and onEditTextChanged
	# This happens while combo view is still visible or while editing the text
	checkStateChanged = QtCore.pyqtSignal(list)
	finishedEditing = QtCore.pyqtSignal(list)
	#tabKeyPressed = QtCore.pyqtSignal(object)
	enterKeyPressed = QtCore.pyqtSignal(object)


	__debug = register_logger(_LOGNAME+'.ComboView').debug \
	    if LOGGING else lambda *x: None
	__critical = register_logger(_LOGNAME+'.ComboView').critical \
	    if LOGGING else lambda *x: None


	def __init__(self,  parent=None, items=None, separator=' ',
	             expandOnDoubleClick=True, completion=QCOMPLETER,
	             completarooni=False):
		super(CheckBoxCombo, self).__init__(parent)
		self.__debug('')
		self.DICT = self.__dict__

		# don't animate combo dropdown (this clashes with lineEdit click open)
		QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, False)

		self.children = []
		self.DATA = items or []
		self.selected = []
		self.texts = []
		self.orig_data = None
		self.separator = separator
		self.maxHeight = 400
		self.expandOnDoubleClick = expandOnDoubleClick
		self.completion = completion
		self._firstEmpty = 1

		self.setLineEdit(LLLL())

		self.CHECKED = []

		self.setEditable(True)

		if USE_FILTERPROXY:
			self.pFilterModel = model_view.SortFilterProxyModel(self)
			self.pFilterModel.setFilterCaseSensitivity(Qt.CaseInsensitive)
			self.pFilterModel.COMBO = self

			self.lineEdit().textEdited[unicode].connect(
			    self.pFilterModel.setFilterFixedString)

		if self.completion:
			self.setView(model_view.ComboView())
			if USE_NODE_MODEL:
				self.setModel(model_view.NodeModel(self))

			completer = self.completer = QCompleter(self)
			completer.setCompletionMode(QCompleter.UnfilteredPopupCompletion)
			completer.setPopup(self.view())
			self.setCompleter(completer)

			def setTextIfCompleterIsClicked(text):
				if text:
					index = self.findText(text)
					self.setCurrentIndex(index)
			completer.activated.connect(setTextIfCompleterIsClicked)


		else:
			self.setView(model_view.ComboView())
			if USE_NODE_MODEL:
				self.setModel(model_view.NodeModel(self))
			view = self.view()
			view.setFocusPolicy(Qt.NoFocus)

			view.clicked.connect(
				    lambda QModelIndex: self.onClicked(QModelIndex, 'self.view.clicked'))

			view.tabKeyPressed.connect(self.onTabKeyPressed)
			view.enterKeyPressed.connect(self.onEnterKey)
			view.hideView.connect(self.onViewHide)
			view.keyPressed.connect(self.onKeyPressedOverView)
			self.editTextChanged.connect(self.onEditTextChanged)

	def setModel(self, model):
		self.blockSignals(True)
		self.lineEdit().blockSignals(True)
		if USE_NODE_MODEL:
			model = model_view.NodeModel()
		super(CompleterCombo, self).setModel(model)
		if QCOMPLETER:
			self.completer.setModel(self.pFilterModel)
		if USE_FILTERPROXY:
			self.pFilterModel.setSourceModel(model)
			self.setModelColumn(0)
		else:
			self.view().setModel(self.pFilterModel)
		self.lineEdit().blockSignals(False)
		self.blockSignals(False)


	def setModelColumn(self, column):
		if QCOMPLETER:
			self.completer.setCompletionColumn(column)
		if USE_FILTERPROXY:
			self.pFilterModel.setFilterKeyColumn(column)
		super(CompleterCombo, self).setModelColumn(column)


	def getCheckedItems(self):
		checked = [item for item in self.children if item.checkState()]
		self.__debug(','.join([it.DATA.code for it in checked]))
		return checked


	def getCheckedData(self):
		self.__debug('')
		checked = [item for item in self.children if item.checkState()]
		self.__debug(','.join([it.DATA.code for it in checked]))
		return [item.DATA for item in checked]


	def addItems(self, data):
		self.__debug('')
		self.blockSignals(True)
		self.model().blockSignals(True)

		if self.children:
			raise Exception('Items already added. Clear self.children first and maintain referencecece')
		if not self.orig_data:
			self.orig_data = data

		for row in data:
			item = QtGui.QStandardItem('')
			if isinstance(row, basestring):
				item.setText(row)
			elif isinstance(row, dict):
				item.setText(row['name'])
			else:
				item.setText(row.name)

			item.DATA = row
			if row.icon:
				item.setIcon(row.icon.getQIcon())

			item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
			item.setData(Qt.Unchecked, Qt.CheckStateRole)
			self.children.append(item)
			self.model().appendRow(item)
		self.model().childItems = self.children
		self.fitHeight()
		self.blockSignals(False)
		self.model().blockSignals(False)



	def onClicked(self, index, caller=''):
		checkBox = self.view()._clickedCheckBoxArea
		#prinxt ['clicked (single line)', 'clicked (checkBox)'][checkBox]
		#prinxt('onClicked (checkBox: %s) checkBox: %s' % (index, checkbox))
		self.__critical('onClicked(%s, %s) checkBox: %s' % (index, caller, checkBox))

		rowNum = index.row()
		item = self.children[rowNum]

		if rowNum==0 and self._firstEmpty:
			self.setValues([], True)

		elif not self.view()._clickedCheckBoxArea:
			self.setValues([item], True)

		else:
			checked = self.getCheckedItems()
			self.setValues(checked, blockSignals=False)


	def setValues(self, items, singleLine=-1, blockSignals=False):
		self.__debug('')
		values = items and [it.DATA for it in items] or []
		if not items or singleLine is True:
			if items:
				self.lineEdit().setText(items[0].DATA.code)
			else:
				self.lineEdit().setText('')

			self.setCheckState(items)
			#not here! self.hidePopup()

		else:
			sep = [self.separator+' ', self.separator][self.separator==' ']
			text = sep.join([v.code.strip() for v in values])

			self.lineEdit().blockSignals(True)
			self.lineEdit().setText(text)
			self.lineEdit().blockSignals(False)

		if not blockSignals:
			self.checkStateChanged.emit(values)

	def hidePopup(self):
		return


	def onViewHide(self):
		self.__debug('')
		print 'finishedEditing', self.getCheckedData()
		self.finishedEditing.emit(self.getCheckedData())


	def onKeyPressedOverView(self, texxt):
		if texxt=='Qt.Key_Backspace':
			text = self.lineEdit().text()[:-1]
			print 'delete char', text
		else:
			text = self.lineEdit().text() + texxt

		print 'onKeyPressedOverView', texxt, text

		#self.lineEdit().blockSignals(True)
		self.lineEdit().setText(text)
		#self.lineEdit().blockSignals(False)

		if USE_NODE_MODEL:
			words = [x for x in re.split(' |,', text) if x!='']
			if words:
				self.model().set_filter(words[-1])
			else:
				self.addItem(self.orig_data)


	def onEditTextChanged(self, text):
		print 'onEditTextChanged', text
		try:
			if self.model().MODEL_RESETTING:
				return True
		except:
			pass

		if not QCOMPLETER:
			if not text:
				return

			#self.blockSignals(True)
			self.showPopup()
			#self.blockSignals(False)

			self.__debug(text)
			#self.showPopup()

			if not text:
				return True
			#self.lineEdit().setFocus()
			words = [x for x in re.split(' |,', text) if x!='']

			if USE_NODE_MODEL:# and len(text)==1:
				if words:
					self.model().set_filter(words[-1])
			else:
				self.filterItems(words[-1])
			self.lineEdit().setFocus()
		return True

	def clear(self):
		#super(CheckBoxCombo, self).clear()
		for i, it in enumerate(self.children):
			self.removeItem(i)

		self.children = []
		self.model()._all = []
		self.model()._items = []

	def filterItems(self, text):
		filtered = []
		self.clear()

		for item in self.orig_data:
			if text in item.name:
				filtered.append(item)

		self.lineEdit().blockSignals(True)
		self.view().blockSignals(True)
		self.blockSignals(True)
		print 'ADD ITEMS', filtered
		self.addItems(filtered)

		self.blockSignals(False)
		self.view().blockSignals(False)
		self.lineEdit().blockSignals(False)


##		previousSelection = self.CHECKED[:]
##
##		children = [x.DATA.code.lower() for x in self.children]
##		items  = [str(x).strip() for x in unicode(text).split(self.separator)]
##		items = [x for x in items if x!='' and x.lower() in children]
##
##		self.CHECKED = sorted(set(items))
##		self.setCheckState(self.CHECKED)
####	# ebba: poo8k  b6ghjj mk,iipl  mmu


##	def setCheckStateFromText(self, text=''):
##		'''Set check state on items based on editText'''
##		self.__debug(text)
##		self.setCheckState(text.split(self.separator))


	def setCheckState(self, checkedItems):
		self.__debug('')
		self.blockSignals(True)
		checkedItems = checkedItems or []

		for item in self.children[self._firstEmpty:]:
			if item.DATA.code in checkedItems:
				print 'setChecked', item.DATA.code
				item.setData(Qt.Checked, Qt.CheckStateRole)
			else:
				item.setData(Qt.Unchecked, Qt.CheckStateRole) # QVariant(Qt.Unchecked)
		self.blockSignals(False)


	def keyPressEvent(self, event): # blahhrgh
		'''Expands combo when alt is pressed. Extends ``QComboBox.event``.'''
		self.__debug('')
		#if (event.type()==QEvent.KeyPress) and event.key()==16777237:
		if (event.modifiers() & Qt.AltModifier):
			print 'CheckBoxCombo.keyPressEvent'
			self.showPopup()
		return super(CheckBoxCombo, self).keyPressEvent(event)


	def onTabKeyPressed(self, *args):
		'''Hide combo popup.'''
		self.__debug('')
		print 'CheckBoxCombo.onTabKeyPressed', args
		self.hidePopup()
		checked = self.getCheckedData()
		self.finishedEditing.emit(checked)


	def onEnterKey(self, *args):
		'''THIS DOESNT BLOODY WORK!
		Avoid having enter key make the active list item the ONLY checked
		one; and to uncheck items when hitting enter over checked ones.'''
		self.__debug('')
		self.setCurrentIndex(0)
		self.setValues([], True)


	def setModel(self, model):
		self.__debug('')
		super(CheckBoxCombo, self).setModel(model)
		if self.completion:
			self.pFilterModel.setSourceModel(model)
			self.completer.setModel(self.pFilterModel)
			self.m = self.model()
			self.m.childItems = self.children
		else:
			model.childItems = self.children


	def setModelColumn(self, column):
		self.__debug('')
		if self.completion:
			self.completer.setCompletionColumn(column)
			self.pFilterModel.setFilterKeyColumn(column)
		super(CheckBoxCombo, self).setModelColumn(column)


##	def view(self):
##		self.__debug('')
##		if self.completion:
##			view = self.completer.popup()
##			view.connect(view.selectionModel(),
##			             QtCore.SIGNAL("clicked(QModelIndex)"),
##			             self.onClicked)
##			view.connect(view.selectionModel(),
##			             QtCore.SIGNAL("expanded(QModelIndex)"),
##			             self.onExpanded)
##			view.connect(view.selectionModel(),
##			             QtCore.SIGNAL("selectionChanged(QItemSelection, QItemSelection)"),
##			             self.onEntered)
##			return view
##		else:
##			return super(CheckBoxCombo, self).view()

	def index(self):
		self.__debug('')
		return self.currentIndex()

	def text(self):
		self.__debug('')
		return self.lineEdit().text()


	def fitHeight(self, maxHeight=None):
		self.__debug('')
		maxHeight = maxHeight or self.maxHeight
		v=self.view()
		h = len(self.children)*13
		v.setMinimumHeight(h<maxHeight and h or maxHeight)

def checkBoxCombo(parent, data, **kwargs):
	'''Helper function to build a CompleterCombo, set the model and add combo items.
	Returns the combo object.'''
	#model = ComboModel()
	combo = CheckBoxCombo(parent, None, **kwargs)
	#combo.setModel(model)
	combo.setModelColumn(0)
	combo.addItems(data)
	return combo

def comboDemo():
	ANIMALS = '''aardvark alligator ant anteater antelope ape armadillo ass baboon
		badger bat bear beaver bighorn bison boar buffalo bull bunny burro camel
		canary cat chameleon chamois cheetah chimpanzee chinchilla chipmunk cow
		coyote crocodile crow deer dingo doe dog donkey dromedary duckbill
		elephant elk fawn ferret finch fish fox frog gazelle giraffe gnu goat
		gopher gorilla grizzly@bear ground@hog guanaco guinea@pig hamster hare
		hedgehog hippopotamus hog horse hyena ibex iguana impala jackal jaguar
		jerboa kangaroo kid kitten koala koodoo lamb lemur leopard lion lizard
		llama lovebird lynx mandrill mare mink mole mongoose monkey moose
		mountain@goat mouse mule musk@deer musk@ox muskrat mustang mynah@bird
		newt ocelot opossum orangutan otter ox panda panther parakeet parrot
		peccary pig platypus polar pony porcupine porpoise prairie@dog puma
		puppy rabbit raccoon ram rat reindeer reptile rhinoceros salamander seal
		sheep silver@fox skunk sloth snake springbok squirrel stallion steer
		tapir tiger toad turtle walrus warthog waterbuck weasel whale wildcat
		wolf wolverine wombat woodchuck'''
	ANIMALS = ANIMALS.replace('\n', ' ').split(' ')
	ANIMALS = sorted([w.strip().replace('@',' ') for w in ANIMALS if w], key=str.lower)

	qapp = QtGui.QApplication(sys.argv)
	dialog = QtGui.QDialog()
	dialog.resize(200, 50)

	verticalLayout = QtGui.QVBoxLayout(dialog)

	label = QtGui.QLabel(dialog)
	verticalLayout.addWidget(label)

	class Entry(object):
		def __init__(self, code, name, icon, checkable=True):
			self.code = code
			self.name = name
			self.icon = icon
			self.checkable = checkable

		def __getitem__(self, key):
			return self.__dict__[key]

		def __repr__(self):
			return "Entry(code='{code}', name='{name}')".format(**self.__dict__)

	ENTRIES = [Entry(a,a,None) for a in ANIMALS]
	ENTRIES.insert(0, Entry('','',None, False))

	combo = checkBoxCombo(dialog, ENTRIES, separator=',')
	#combo.setChecked(['baboon', 'aardvark'])
	verticalLayout.addWidget(combo)

	def onCheckStateChanged(values):
		label.setText(', '.join([v.code for v in values]))
	combo.checkStateChanged.connect(onCheckStateChanged)

	dialog.show()
	sys.exit(qapp.exec_())

if __name__ == "__main__":
	comboDemo()