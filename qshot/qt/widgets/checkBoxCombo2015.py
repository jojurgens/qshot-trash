#!/usr/bin/python
# -*- coding: utf-8-*-

import sys, random, time
from qshot.qt.QtGui import *
from qshot.qt.QtCore import *
from qshot.qt import QtCore, QtGui
from qshot.lib.dicts import odict

import qshot.loggers
_logname = qshot.loggers.get_logname(__file__)
NAG = qshot.loggers.annoying_logging['qt.widgets.CheckBoxCombo']

class _ComboModel(QStandardItemModel):
	def __init__(self, *args):
		super(_ComboModel, self).__init__(*args)
		self.childItems = []

	def columnCount(self, parent=QtCore.QModelIndex()):
		return 1

	def rowCount(self, parent=QtCore.QModelIndex()):
		return len(self.childItems)

class fck(QtGui.QStyledItemDelegate):
	def paint(self, painter, option, index):
		option.state &= ~QtGui.QStyle.State_HasFocus # fuck you, qt
		super(fck, self).paint(painter, option, index)


class _ComboView(QtGui.QListView):
	tabKeyPressed = QtCore.pyqtSignal(object)
	enterKeyPressed = QtCore.pyqtSignal(object)
	hideView = QtCore.pyqtSignal()

	__debug = qshot.loggers.register_logger(_logname+'._ComboView').info \
	    if NAG else lambda *x: x

	def __init__(self, parent):
		super(_ComboView, self).__init__(parent)
		self.setFocusPolicy(Qt.NoFocus)
		self.setMouseTracking(True)
		self.setStyleSheet('QListView::item:hover {'
		                   'background: rgb(57, 102, 157)}')
		self.setItemDelegate(fck(self))

	def event(self, event):
		if (event.type()==QEvent.KeyPress) and (event.key()==Qt.Key_Tab):
			self.__debug('emit tabKeyPressed')
			self.tabKeyPressed.emit(event)
			return True
		if (event.type()==QEvent.KeyPress) \
		   and event.matches(QKeySequence.InsertParagraphSeparator):
			self.__debug('emit enterKeyPressed')
			#self.enterKeyPressed.emit(event)
			event.ignore()
			return False
		#return MAYA_EVENT_HACK(self, event)
		return QtGui.QListView.event(self, event)

	def mouseReleaseEvent(self, event):
		'''Figure out if user clicked a checkBox or the text area, based on mouse
		position.'''
		self.__debug('')
		pos =  event.pos()
		self.__debug(str(pos))
		self.CLICKED_CHECKBOX = pos.x() < 17
		return super(_ComboView, self).mouseReleaseEvent(event)

	def hideEvent(self, event):
		self.__debug('')
		super(_ComboView, self).hideEvent(event)
		self.__debug('emit hideView')
		self.hideView.emit()


class CheckBoxCombo(QComboBox):

	checkStateChanged = QtCore.pyqtSignal(list)
	"""Emitted when a checkBox is clicked in the popup."""

	finishedEditing = QtCore.pyqtSignal(list)
	"""Emitted when the popup closes"""

	__logger = qshot.loggers.register_logger(_logname+'.CheckBoxCombo')
	__debug = __logger.debug
	__debug2 = __logger.nag if NAG else lambda *x: x

	def __init__(self,  parent=None,
	             items = None,
	             separator = ' ',
	             expandOnDoubleClick = True,
	             completion = False,
	             completarooni = False):
		super(CheckBoxCombo, self).__init__(parent)
		self.__debug('')
		self.DICT = self.__dict__

		# Don't animate combo dropdown
		QtGui.QApplication.setEffectEnabled(Qt.UI_AnimateCombo, False)

		self.children = []
		self.DATA = [] # 2.6.5 tags
		self.selected = []
		self.texts = []
		self.orig_data = None
		self.separator = separator
		self.maxHeight = 400
		self.expandOnDoubleClick = expandOnDoubleClick
		self.completion = completion
		self.completarooni = completarooni
		self._lastEmit = []
		self._keepShowingPopuphack = False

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

##			self.lineEdit().textEdited[unicode].connect(self.pFilterModel.setFilterFixedString)

		self.setView(_ComboView(self))
		#if self.completion:
		view = self.view()
		#else:
		#	view = self.view()

		if items:
			self.addItems(items)

		if self.completion:
			# none of this shit works
			view.clicked.connect(self.onClicked)
			view.selectionModel().activated.connect(self.onClicked)
			view.selectionModel().clicked.connect(self.onClicked)
			view.selectionModel().selectionChanged.connect(self.onClicked)
		else:
			#self.connect(view, QtCore.SI GNAL("clicked(QModelIndex)"), self.onClicked)
			self.view().clicked.connect(
			    lambda QModelIndex: self.onClicked(QModelIndex, 'self.view.clicked'))

##			self.view().clicked.connect(
##			    lambda QModelIndex: self.onClicked(QModelIndex, 'self.view.clicked'))
		self.view().hideView.connect(self.onViewHide)

		try:
			self.view().tabKeyPressed.connect(self.onTabKeyPressed)
			self.view().enterKeyPressed.connect(self.onEnterKey)
		except Exception as err:
			print repr(err)

##		#self.connect(view, QtCore.SI GNAL("tabPressed"), self.onTabKeyPressed)
####		self.connect(view, QtCore.SI GNAL("enterKeyPressed"), self.onEnterKey)
##		self.editTextChanged.connect(self.onEditTextChanged)
##		#self.connect(self, QtCore.SI GNAL("editTextChanged(QString)"), self.onEditTextChanged)

		'''
		ed = self.lineEdit()
		ed.filter = mouseoverEvent(ed)
		ed.installEventFilter(ed.filter)
		self.connect(ed.filter, QtCore.SI GNAL("QtCore.QEvent.MouseButtonDblClick"),
		             self.onLineEditDoubleClicked)
		ed.expandOnDoubleClick = self.expandOnDoubleClick
		ed.stupidHack = self.onLineEditDoubleClicked
		'''


	def getCheckedItems(self):
		self.__debug2('')
		checked = [item for item in self.children if item.checkState()]
		return checked
	checkedItems = getCheckedItems

	def getCheckedData(self, key=''):
		self.__debug2('')
		items = self.getCheckedItems()
		if key:
			checked = []
			for item in items:
				if not hasattr(item.DATA, 'silly_billy'):
					checked.append(item.DATA[key])
			return checked
			#return [item.DATA[key] for item in items
			#        if not hasattr(item.DATA, 'silly_billy')]
		return [item.DATA for item in items]
	checkedData = getCheckedData

	def clear(self): # 2.6.5 tags
		super(CheckBoxCombo, self).clear()
		self.DATA = []
		self.children = []

	def addItems(self, data):
		self.__debug2('')
		#self.ModelChildren = self.model().childItems
		if not self.orig_data:
			self.orig_data = data

##		if data is not self.DATA:
##			raise Exception('clap face')

		item = QtGui.QStandardItem('')
		item.setFlags(Qt.ItemIsEnabled)
		item.DATA = None
		self.DATA.insert(0, None)
		self.children.append(item)
		self.model().appendRow(item)

		defaultChecked = []
		for row in data: # 2.6.5 tags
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
				if not row.checkBox:
					item.setFlags(Qt.ItemIsEnabled)
				else:
					checked = Qt.Checked if row.defaultChecked else Qt.Unchecked
					item.setData(checked, Qt.CheckStateRole)
					item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
					if row.defaultChecked:
						defaultChecked.append(row)
				self.children.append(item)
				self.model().appendRow(item)

		self.model().childItems = self.children
		self.fitHeight()
		if any([row.defaultChecked for row in self.DATA[1:]]):
			self.setLineEditText(defaultChecked)


	def onClicked(self, index, caller=''):
		clickedCheckBox = self.view().CLICKED_CHECKBOX
		self.__debug('onClicked (clickedCheckBox: %s)' % (clickedCheckBox))

		rowNum = index.row()
		item = self.children[rowNum]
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
			self.__debug2('Selected first item; clear selected clickedCheckBoxes')
			self.setValues([], True)

		elif not clickedCheckBox:
			self.__debug2('Selecteded item text, not clickedCheckBox. Unselect others')
			self.setValues([item], True)
		else:
			# FIXME: Fails when first row is empty and we're supposd to select everything (in MsSync for example)
			self.__debug2('Clicked clickedCheckBox')
			checked = self.getCheckedItems()
			self.setValues(checked, False)

		if not clickedCheckBox:
			self.__debug2('Call hideCheckBox')
			self.hidePopup()


	def setLineEditText(self, checkedItems):
		lineEdit = self.lineEdit()
		if hasattr(lineEdit, 'setFittableText'):
			lineEdit.setFittableText(checkedItems, self.separator)
		else:
			sep = [self.separator+' ', self.separator][self.separator==' ']
			text = sep.join([v.code.strip()
			                 for v in checkedItems if v not in ('',None)])
			lineEdit.setText(text)


	def setValues(self, items, singleLine=-1, blockSignals=False):
		self.__debug2('')
##		this works w strings as data, I think. deal w later
##		values = []
##		for it in items:
##			if isinstance(it, basestring):
##				entries = [e for e in self.DATA if e and e.code==it]
##				if entries:
##					values.append(entries[0])
##			else:
##				values.append(it.DATA)
		values = [it.DATA for it in items]
		self.setLineEditText(values)
		self.setCheckState(items)

		if not blockSignals:
			self.checkStateChanged.emit(values)


	def onViewHide(self):
		self.__debug2('')
		checked = self.getCheckedData()
		self._lastEmit = checked
		self.__debug('emit finishedEditing')
		self.finishedEditing.emit(checked)


	def hidePopup(self):
		self.__debug2('')
		lineEdit = self.lineEdit()
		if getattr(lineEdit, 'MOUSE_WAS_JUST_PRESSED', False):
			print 'MOUSE_WAS_JUST_PRESSED'
			return
		super(CheckBoxCombo, self).hidePopup()
####	# ebba: poo8k  b6ghjj mk,iipl  mmu


	def setCheckStateFromText(self, text=''):
		'''Set check state on items based on editText'''
		self.__debug2('')
		self.setCheckState(text.split(self.separator))


	def setCheckState(self, checkedItems, setText=False):
		self.__debug2('')
		self.blockSignals(True)
		checkedItems = checkedItems or []
		if all([isinstance(x, basestring) for x in checkedItems]):
			words = checkedItems
		else:
			words = [x.text() for x in checkedItems]
		for item in self.children[1:]:
			if item.text() in words:
				item.setData(Qt.Checked, Qt.CheckStateRole)
			else:
				item.setData(Qt.Unchecked, Qt.CheckStateRole) # QVariant(Qt.Unchecked)
		if setText:
			self.setLineEditText(words)
		self.blockSignals(False)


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
		return
		self.setCurrentIndex(0)
##		pos = self.view().mapFromGlobal(QtGui.QCursor.pos())
##		self.view().indexAt(pos)
##		self.setValues([], True)
##		self.hidePopup()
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
			view.selectionModel().clicked.connect(self.onClicked)
##			view.connect(view.selectionModel(),
##			             QtCore.SI GNAL("expanded(QModelIndex)"),
##			             self.onExpanded)
##			view.connect(view.selectionModel(),
##			             QtCore.SI GNAL("selectionChanged(QItemSelection, QItemSelection)"),
##			             self.onEntered)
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

	def hidePopup(self):
		if not self._keepShowingPopuphack:
			super(CheckBoxCombo, self).hidePopup()


class _LineEdit(QtGui.QLineEdit):
	def __init__(self, parent):
		super(_LineEdit, self).__init__(parent)
		self.setMouseTracking(True)

	def mousePressEvent(self, event):
		combo = self.parent()
		combo._keepShowingPopuphack = True
		combo.showPopup()
		QTimer.singleShot(500,
		        lambda: setattr(combo, '_keepShowingPopuphack', False))


	def setFittableText(self, values, separator=', '):
		"""Hacky setText method that will try to squeeze as much text as
		possible into the lineEdit - by reducing the font size, removing spaces,
		and then removing more and more vowels until the whole thing becomes
		unreadable."""
		tm = time.time()
		if separator in (' ',','):
			separator = ', '

		words = []
		for v in values:
			if isinstance(v, basestring):
				if v not in words:
					words.append(v)
			elif v.name not in ('',None):
				words.append(v.name.strip())
		text = separator.join(words)

		font = self.font()
		font.setPointSize(8)
		self.setFont(font)

		def notEnough(font, text):
			fontMetrics = QtGui.QFontMetrics(font)
			textWidth = fontMetrics.width(text)
			diff = self.width() - textWidth
			return diff < 5

		if notEnough(font, text):
			words = []
			for v in values:
				if v.name not in ('',None):
					if v.shortText:
						words.append(v.shortText)
					else:
						words.append(v.name.strip())
			text = separator.join(words)

		if notEnough(font, text):
			# first removing spaces and similar between words
			##for i,w in enumerate(words):
			words = [w.replace(' ','').replace('-','').replace('_','')
			         for w in words]
			text = ','.join(words)

			if notEnough(font, text):
				# reduce font size
				font.setPointSize(7)
				self.setFont(font)

				if notEnough(font, text):
					# lowercase
					words = [w.lower() for w in words]

					if notEnough(font, text):
						# remove the letter A
						words = [w[0]+w[1:].replace('a','') for w in words]
						text = ','.join(words)

						if notEnough(font, text):
							# remove E
							words = [w[0]+w[1:].replace('e','') for w in words]
							text = ','.join(words)

							if notEnough(font, text):
								# remove O
								words = [w[0]+w[1:].replace('o','') for w in words]
								text = ','.join(words)

								if notEnough(font, text):
									# Remove I
									words = [w[0]+w[1:].replace('i','') for w in words]
									text = ','.join(words)
		self.setText(text)
		#print 'setText', round(time.time()-tm, 3)


def checkBoxCombo(parent, data, **kwargs):
	'''OUTDATED helper function to build a CompleterCombo, set the model and
	add combo items. Returns the combo object.'''
	model = _ComboModel(parent)
	combo = CheckBoxCombo(parent, data, **kwargs)
	combo.setModel(model)
	combo.setModelColumn(0)
	#combo.addItems(data)
	return combo

from qshot.lib.helpers import address
class Bobby:
	"""Temp hack, gonna refactor"""
	this_is_bobby = True
	_none = object
	_true_false = ['No','Yes']
	def __init__(self, data):
		if data in (True, False):
			displayValue = self._true_false[1] if data else self._true_false[0]
			self.value = data
			self.name = self.code = displayValue
			self.data = {'code': data, 'name': displayValue}
		else:
			if isinstance(data, basestring):
				data = {'code': data}
			self.data = data
			self.code = data['code']
			self.value = data['code'] # filter refactor $2017-07-11-multiChoiceCombo

			if 'name' not in data:
				self.name = ' '.join([x.capitalize()
					                  for x in self.code.split('_')])
			else:
				self.name = data['name']

		self.shortText = self.data.get('shortText', self.data.get('shorttext'))
		self.icon = None # qicons.arrow.thin_right_8
		self.checkBox = True
		self.id = self.data.get('id')
		self.defaultChecked = self.data.get('checked', False)

	def __repr__(self):
		return u"<Bobby code='%s', name='%s' at %s>"\
		       % (self.code, self.name, address(self))

	def __getitem__(self, key):
		return self.__dict__[key]

	def get(self, key, default=_none):
		if default != self._none:
			return self.__dict__.get(key, default)
		return self.__dict__[key]

	def __getstate__(self):
		# using a class for this is just silly, so when pickling while saving
		# qsettings, just save the dict
		data = self.__dict__.copy()
		data.pop('ITEM', None)
		data.pop('item', None)
		data.pop('data', None)
		return data


def setup(parent, data):
	if data:
		data = map(Bobby, data)
	combo = CheckBoxCombo(parent, None)#, completion=True)
	lineEdit = _LineEdit(parent)
	combo.setLineEdit(lineEdit)
	if data:
		combo.addItems(data)
	return combo

def comboDemo(parent, data):
	from qshot.lib.debug import ANIMALS
	import qshot.icons2 as qicons
	qapp = QtGui.QApplication(sys.argv)

	dialog = QtGui.QDialog()
	dialog.resize(200, 50)

	verticalLayout = QtGui.QVBoxLayout(dialog)

	labels = {}
	for signal in ('checkStateChanged','finishedEditing'):
		labels[signal]	= QtGui.QLabel(signal+':\n')
		labels[signal].setMaximumWidth(180)
		verticalLayout.addWidget(labels[signal])

	combo = setup(parent, data)
	#combo.setChecked(['baboon', 'aardvark'])
	verticalLayout.addWidget(combo)

	def slot(what, values):
		print '\n'.join(map(str, values))
		labels[what].setText(
	       what+':\n'+', '.join([v.name for v in values]))

	combo.checkStateChanged.connect(lambda x: slot('checkStateChanged', x))
	combo.finishedEditing.connect(lambda x: slot('finishedEditing', x))
##	    lambda values: labels['checkStateChanged'].setText(
##	        'checkStateChanged:\n'+', '.join([v.name for v in values])))
##
##	combo.finishedEditing.connect(
##	    lambda values: labels['finishedEditing'].setText(
##	        'finishedEditing:\n'+', '.join([v.name for v in values])))

	dialog.show()
	sys.exit(qapp.exec_())

##ASSETS = """(CROW TREE),/BLACKBERRY CLAUS/,/HAT CLAUS/,/HAT MARVIN/,0,acorn,AnyProp,basket for cookies 2,
##    Basket Squirrel,birch tree,Blackberry,bone,broom,Cake ,Cake Box Bruised Ripped off,Cake Box C-O,Cake Box Close,
##    Cake Box Closed Bruised,Cake Box lid ripped off,Cake Box O-C,Cake Box Open,Cake Box Open Bruised,cake eating plates,
##    Carrot Moose,Carrot Moose Bitten,cash mashine,Chair BearFather,ChickenPaws,Cookies falling,copper pot,courtains,
##    courtains - translucid,CowTongue,DonkeyPaw,Fly,Hat Marvin,Hat Morten,Hazelnuts x4,kill,Lamp,Law paper,Oaknut Squirrel,
##    Oaknut Squirrel Bitten,Oaknuts x10,Oaknuts x8,One more prop,paper bag,Paper Squirrel,parachute,Pen Squirrel,Piece of cake,
##    PigMouth,pine cone,plate for margarin,rock,Shotgun,Tail (Marvin),That,translucid courtains,Tree Crow,ukelele ,Ukelele back,
##    Ukelele from back to play,Ukelele playing,Umbrella closed,Umbrella open"""
##ASSETS = ASSETS.replace('\n', '').split(',')
##ASSETS = sorted([w.strip() for w in ASSETS if w], key=str.lower)
##
##PUPPETS = """A,AnyPuppet,BearFather,BearMother,BirdBlue,BirdGreen,BirdRed,Bobo,Bruin,Butterfly,Claus,
##Crow,FarmAnimals,Farmer,FarmersWife,Grandma,Hannibal,Horace,Marvin,Marvin Tail,Moose,Morten,Mr. Hare,Owl,
##Squirrel Lise,Squirrel Pa,Squirrel Peter,Squirrel Tom,StoreMouse,Tongue"""
##PUPPETS = PUPPETS.replace('\n', '').split(',')
##PUPPETS = sorted([w.strip() for w in PUPPETS if w], key=str.lower)
##

if __name__ == "__main__":
	DINGBATS = [{'name': 'Bobby Bang',   'code': 'bobby', 'shortText': 'Bob', 'checked': True},
		        {'name': 'Benny Bozo',   'code': 'benny', 'shortText': 'Ben', 'checked': True},
		        {'name': 'Billy Bazooka','code': 'billy', 'shortText': 'Bil', 'checked': True},
		        {'name': 'Brad Big Boom','code': 'brad',  'shortText':  'Brd'}]
	qshot.loggers.register_logger('bobby bang boom').debug('CLEAR_LOGVIEW')
	comboDemo(None, DINGBATS)
