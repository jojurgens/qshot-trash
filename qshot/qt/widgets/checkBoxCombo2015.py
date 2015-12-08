#!/usr/bin/python
# -*- coding: utf-8-*-

import sys, random
from qshot.qt.QtGui import *
from qshot.qt.QtCore import *
from qshot.qt import QtCore, QtGui
from qshot.lib.dicts import odict

import qshot.loggers
NAG = qshot.loggers.annoying_logging['qtlib.widgets.CheckBoxCombo']
NAG = True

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
	"""Used by...

	version_toolbar > stepCombo > statusCombo.IconCheckBoxCombo
	   c:\qvisten_pipeline\qshot-dev\qshot\gui\widgetss\statusCombo.py
	   LineEdit must be set manually - IconCheckBoxCombo sets IconLineEdit as combo's lineEdit

	TaskFilterRow
	   c:\qvisten_pipeline\qshot-dev\qshot\gui\taskfilters.py


	"""
	# changed signal is emitted by onClicked and onEditTextChanged
	# This happens while combo view is still visible or while editing the text
	checkStateChanged = QtCore.pyqtSignal(list)
	finishedEditing = QtCore.pyqtSignal(list)
	#tabKeyPressed = QtCore.pyqtSignal(object)
	enterKeyPressed = QtCore.pyqtSignal(object)

	__logger = qshot.loggers.register_logger('qtlib.widgets.CheckBoxCombo')
	__debug = __logger.debug
	__debug2 = __logger.info if NAG else lambda *x: x
	__info = __logger.info
	__warn = __logger.warn

	def __init__(self,  parent=None,
	             items = None,
	             separator = ' ',
	             expandOnDoubleClick = True,
	             completion = False,
	             completarooni = False):
		super(CheckBoxCombo, self).__init__(parent)
		self.__debug('')
		self.DICT = self.__dict__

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
		#else:
		#	view = self.view()

		if items:
			self.addItems(items)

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

##			self.view().clicked.connect(
##			    lambda QModelIndex: self.onClicked(QModelIndex, 'self.view.clicked'))

		self.view().tabKeyPressed.connect(self.onTabKeyPressed)
		self.view().enterKeyPressed.connect(self.onEnterKey)
		self.view().hideView.connect(self.onViewHide)


##		#self.connect(view, QtCore.SIGNAL("tabPressed"), self.onTabKeyPressed)
####		self.connect(view, QtCore.SIGNAL("enterKeyPressed"), self.onEnterKey)
##		self.editTextChanged.connect(self.onEditTextChanged)
##		#self.connect(self, QtCore.SIGNAL("editTextChanged(QString)"), self.onEditTextChanged)

		'''
		ed = self.lineEdit()
		ed.filter = mouseoverEvent(ed)
		ed.installEventFilter(ed.filter)
		self.connect(ed.filter, QtCore.SIGNAL("QtCore.QEvent.MouseButtonDblClick"),
		             self.onLineEditDoubleClicked)
		ed.expandOnDoubleClick = self.expandOnDoubleClick
		ed.stupidHack = self.onLineEditDoubleClicked
		'''



##	def setChecked(self, checked):
##		self.__debug('')
##		self.CHECKED = checked
##		self.setCheckState(checked)
##		self.setEditText(self.separator.join(checked))


	def getCheckedItems(self):
		self.__debug2('')
		checked = [item for item in self.children if item.checkState()]
		#self.__debug(','.join([it.code for it in checked]))
		return checked

	def getCheckedData(self, key=''):
		self.__debug2('')
		items = self.getCheckedItems()
		if key:
			cock = []
			for item in items:
				if not hasattr(item.DATA, 'silly_billy'):
					cock.append(item.DATA[key])
			return cock
			#return [item.DATA[key] for item in items
			#        if not hasattr(item.DATA, 'silly_billy')]
		return [item.DATA for item in items]


	def addItems(self, data):
		self.__debug2('')
		#self.ModelChildren = self.model().childItems
		if not self.orig_data:
			self.orig_data = data

		if data is not self.DATA:
			raise Exception('clap face')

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
		checkBox = self.view().CLICKED_CHECKBOX
		# move this to StausCOmbo childclass
		#prinxt ['clicked (single line)', 'clicked (checkBox)'][checkBox]
		#prinxt('onClicked (checkBox: %s) checkBox: %s' % (index, checkbox))
		self.__warn('onClicked(%s, %s) checkBox: %s' % (index, caller, checkBox))
		#print('onClicked(%s, %s) checkBox: %s' % (index, caller, checkBox))

		rowNum = index.row()
		item = self.children[rowNum]
		helppperthings = ('Not started','Working','Approval','Work/Apr','Not Final', 'Apr/Final', '')

		"""
		From StatusCombo
		if item.text() == 'Not started':
			for it in self.children:
				if it.text() in ('Not Ready','Ready','On Hold'):
					it.setData(Qt.Checked, Qt.CheckStateRole)
				elif it.text() not in helppperthings:
					it.setData(Qt.Unchecked, Qt.CheckStateRole)
			self.setValues(self.getCheckedItems(), False)
		"""

		if rowNum==0:
			self.__info('Selected first item; cvlear selected checkBoxes')
			self.setValues([], True)
			#return
			#self.setCheckState([])
			#self.setEditText('')


##		return
##
##		item = self.children[index.row()]
##		checkState = item.checkState()
##
####		self.__debug('onClicked - key:%s, state:%s, current: %s'\
####		             % (key, checkState, self.CHECKED))


		elif not checkBox:
			self.__info('Selecteded item text, not checkBox. Unselect others')
			self.setValues([item], True)
		else:
			self.__info('Clicked checkBox')
			checked = self.getCheckedItems()
##			if item in checked:
##				checked.remove(item)
##			else:
##				checked.append(item)

			self.setValues(checked, False)

##			#prinxt 'onClicked - %s: %s (%s), checked: %s' \
##			#% (row, key, [False,'hngh',True][checkState], checked)
##
##			#if not self.completion:
##			#	self.setEditTextFromValues(force=True)
##			#else:
##			self.blockSignals(True)
##			text = self.separator.join(self.CHECKED)
##			self.setEditText(text)
##			self.setCheckState(self.CHECKED)
##			self.blockSignals(False)
##
##			self.changed.emit(self.CHECKED)
#else:
##
##			self.setChecked([checked])
##			self.CHECKED = [checked]
##			self.setEditText(checked)
##			self.changed.emit(self.CHECKED)
##			self.finishedEditing.emit([checked])


##	def setValues(self, items, singleLine):
##		prinxt '   setValues', values, singleLine
##		#self.setEditText(str(values))
##		if singleLine:
##			# if lineEdit_showCode
##			if values[0] and values[0] not in self.values_by_code:
##				values[0] = self.values_by_name[values[0]].code
##
##			self.lineEdit().setText(self.separator.join(values))
##			self.setCheckState(values)
##			self.changed.emit([v.DATA for v in values])
##			self.hidePopup()
##
##		else:
##			sep = [self.separator+' ', self.separator][self.separator==' ']
##			text = sep.join([it.DATA.code.strip() for it in items])
##			self.lineEdit().setText(text)
##			self.changed.emit([v.DATA for v in values])


	def setValues(self, items, singleLine=-1, blockSignals=False):
		self.__debug2('')
		values = items and [it.DATA for it in items] or []
		lineEdit = self.lineEdit()

		#prinxt '   setValues', values, singleLine

		if not items or singleLine:
			if items:
				lineEdit.setText(items[0].DATA.code)
			else:
				lineEdit.setText('')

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
			if hasattr(lineEdit, 'verySpecialSetTextMethod'):
				lineEdit.verySpecialSetTextMethod(items, self.separator)
			else:
				sep = [self.separator+' ', self.separator][self.separator==' ']
				text = sep.join([v.code.strip() for v in values if v not in ('',None)])
				lineEdit.setText(text)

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
		lineEdit = self.lineEdit()
		if getattr(lineEdit, 'MOUSE_WAS_JUST_PRESSED', False):
			print 'MOUSE_WAS_JUST_PRESSED'
			return
		super(CheckBoxCombo, self).hidePopup()


	def __onEditTextChanged(self, text):
		self.__debug('')
		return
		previousSelection = self.CHECKED[:]

		children = [x[0].lower() for x in self.children]
		items  = [str(x).strip() for x in unicode(text).split(self.separator)]
		items = [x for x in items if x!='' and x.lower() in children]

		self.CHECKED = sorted(set(items))
		self.setCheckState(self.CHECKED)

##		if previousSelection != self.CHECKED:
##			self.changed.emit(self.CHECKED)


##	def setEditText(self, text):
##		#'''Sets editText and updates the checkState of combo items'''
##		prinxt 'setEditText', text
##		self.__debug(text)
##		sep = self.separator
##		text = text.replace(sep+sep, sep) # avoid double
##		self.__debug(text)
##		#super(CheckBoxCombo, self).setEditText(text.replace(sep+sep, sep))
##		self.lineEdit().setText(text)
##		self.texts.append(text)
####	# ebba: poo8k  b6ghjj mk,iipl  mmu


	def setCheckStateFromText(self, text=''):
		'''Set check state on items based on editText'''
		self.__debug2('')
		self.setCheckState(text.split(self.separator))


	def setCheckState(self, checkedItems):
		self.__debug2('')
		self.blockSignals(True)
		checkedItems = checkedItems or []

		for item in self.children[1:]:
			if item in checkedItems:
				item.setData(Qt.Checked, Qt.CheckStateRole)
			else:
				item.setData(Qt.Unchecked, Qt.CheckStateRole) # QVariant(Qt.Unchecked)
		self.blockSignals(False)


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
		self.setValues([], True)
####		self.changed.
####		return
####		prinxt 'CheckBoxCombo.onEnterKey', args, self.lineEdit().text(), '***', self.texts[-1]
####		# Cheap hack to avoid having enter key make the active list the ONLY selected one
####		previousValue = map(unicode, self.texts[-1].split(self.separator))
####		currentValue = unicode(self.lineEdit().text())
####
####		try:
####			# qshot statusmenu hack
####			if currentValue not in self.statuses:
####				FUCK_HACK = dict((st.name, st) for st in self.statuses.values())
####				if currentValue in FUCK_HACK:
####					currentValue  = FUCK_HACK[currentValue].code
####				self.setCurrentIndex(0)
####		except:
####			pass
####
####		if currentValue in previousValue:
####			# item was chekced, so enter key should uncheck it
####			previousValue.remove(currentValue)
####			values = previousValue
####		else:
####			# add new value to previous items
####			previousValue.append(currentValue)
####			values = sorted(previousValue)
####			#values = (self.seppreviousValue + self.separator + currentValue).split(self.separator)
####		text = self.separator.join(values)
####		self.blockSignals(True)
####		# refactor this so we set the code, not the text
######		self.lineEdit().setText(text)
######		self.texts.append(text)
######		self.setCheckStateFromText(text)
####		self.lineEdit().setText(text)
####		self.setCheckStateFromText(text)
####
######		for key, item in self.children:
######			if key in values:
######				item.setData(Qt.Checked, Qt.CheckStateRole)
######			else:
######				item.setData(Qt.Unchecked, Qt.CheckStateRole)
####
####		#self.setEditText(text)
####		self.blockSignals(False)
####		prinxt text



##	def onExpanded(self, *args):
##		self.__debug('')
##		pass
##
##
##	def onEntered(self, *args):
##		self.__debug('')
##		pass

	'''
	def onLineEditDoubleClicked(self):
		if self.expandOnDoubleClick:
			self.showPopup()
	'''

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


class MyMagicLineEdit(QtGui.QLineEdit):
	def verySpecialSetTextMethod(self, items, separator=', '):
		if separator in (' ',','):
			separator = ', '
		words = [v.DATA.name.strip() for v in items if v.DATA.name not in ('',None)]
		text = separator.join(words)

		fontMetrics = QtGui.QFontMetrics(self.font())
		textWidth = fontMetrics.width(text)
		diff = self.width() - textWidth

		if diff < 0:
			# first removing spaces and similar between words
			for i,w in enumerate(words):
				words[i] = w.replace(' ','').replace('-','').replace('_','')
				text = separator.join(words)
				diff = self.width() - textWidth

		print 'widgetWidth/textWidth: %s/%s: Diff: %s' % (self.width(), textWidth, diff)
		self.setText(text)


def checkBoxCombo(parent, data, **kwargs):
	'''Helper function to build a CompleterCombo, set the model and add combo items.
	Returns the combo object.'''
	model = ComboModel(parent)
	combo = CheckBoxCombo(parent, data, **kwargs)
	combo.setModel(model)
	combo.setModelColumn(0)
	#combo.addItems(data)
	return combo

def comboDemo(data):
	import qshot.icons2 as qicons
	app = QtGui.QApplication(sys.argv)

	dialog = QtGui.QDialog()
	dialog.resize(200, 50)

	verticalLayout = QtGui.QVBoxLayout(dialog)

	label = QtGui.QLabel(dialog)
	label.setMaximumWidth(180)
	verticalLayout.addWidget(label)
	class Bobby:
		def __init__(self, code):
			self.name = ' '.join([x.capitalize() for x in code.split('_')])
			self.code = code
			self.icon = None # qicons.arrow.thin_right_8
			self.checkBox = True

	data = map(Bobby, data)


	#model = ComboModel(dialog)
	combo = CheckBoxCombo(dialog, data)
	lineEdit = MyMagicLineEdit(combo)
	combo.setLineEdit(lineEdit)
	#combo.setModel(model)
	#combo.setModelColumn(0)

	#combo.setChecked(['baboon', 'aardvark'])
	verticalLayout.addWidget(combo)

	def onCheckStateChanged(values):
		label.setText(', '.join([v.name for v in values]))
	combo.checkStateChanged.connect(onCheckStateChanged)

	dialog.show()
	sys.exit(app.exec_())

if __name__ == "__main__":
	ANIMALS = '''angry_aardvark albino_alligator antsy_anteater antelope ape armadillo ass baboon
		badger bat bear bear beaver bighorn bison boar buffalo bull bunny burro camel
		canary cat chameleon chamois cheetah chimpanzee chinchilla chipmunk cow
		coyote crocodile crow deer dingo doe dog donkey dromedary duckbill
		elephant elk fawn ferret finch fish fox frog gazelle giraffe gnu goat
		gopher gorilla grizzly_bear ground_hog guanaco guinea_pig hamster hare
		hedgehog hippopotamus hog horse hyena ibex iguana impala jackal jaguar
		jerboa kangaroo kid kitten koala koodoo lamb lemur leopard lion lizard
		llama lovebird lynx mandrill mare mink mole mongoose monkey moose
		mountain_goat mouse mule musk_deer musk_ox muskrat mustang mynah_bird
		newt ocelot opossum orangutan otter ox panda panther parakeet parrot
		peccary pig platypus polar pony porcupine porpoise prairie_dog puma
		puppy rabbit raccoon ram rat reindeer reptile rhinoceros salamander seal
		sheep silver_fox skunk sloth snake springbok squirrel stallion steer
		tapir tiger toad turtle walrus warthog waterbuck weasel whale wildcat
		wolf wolverine wombat woodchuck'''
	ANIMALS = ANIMALS.replace('\n', ' ').split(' ')
	ANIMALS = sorted([w.strip().replace('@',' ') for w in ANIMALS if w], key=str.lower)

	ASSETS = """(CROW TREE),/BLACKBERRY CLAUS/,/HAT CLAUS/,/HAT MARVIN/,0,acorn,AnyProp,basket for cookies 2,
	Basket Squirrel,birch tree,Blackberry,bone,broom,Cake ,Cake Box Bruised Ripped off,Cake Box C-O,Cake Box Close,
	Cake Box Closed Bruised,Cake Box lid ripped off,Cake Box O-C,Cake Box Open,Cake Box Open Bruised,cake eating plates,
	Carrot Moose,Carrot Moose Bitten,cash mashine,Chair BearFather,ChickenPaws,Cookies falling,copper pot,courtains,
	courtains - translucid,CowTongue,DonkeyPaw,Fly,Hat Marvin,Hat Morten,Hazelnuts x4,kill,Lamp,Law paper,Oaknut Squirrel,
	Oaknut Squirrel Bitten,Oaknuts x10,Oaknuts x8,One more prop,paper bag,Paper Squirrel,parachute,Pen Squirrel,Piece of cake,
	PigMouth,pine cone,plate for margarin,rock,Shotgun,Tail (Marvin),That,translucid courtains,Tree Crow,ukelele ,Ukelele back,
	Ukelele from back to play,Ukelele playing,Umbrella closed,Umbrella open"""
	ASSETS = ASSETS.replace('\n', '').split(',')
	ASSETS = sorted([w.strip() for w in ASSETS if w], key=str.lower)

	comboDemo(ASSETS)