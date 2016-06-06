from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.loggers
import qshot.config as CONFIG

class EntityCombo(QtGui.QComboBox):
	changed = QtCore.pyqtSignal(object) # DEPRECATE!
	signal_combo_changed = QtCore.pyqtSignal(object)

	def __init__(self, parent):
		super(EntityCombo, self).__init__(parent)
		self.DICT = self.__dict__
		self.data = None
		self.first_empty = None

	def add_items(self, data, display_key='name', first_empty=False):
		self.clear()
		self.data = data
		self.display_key = display_key
		self.first_empty = first_empty

		self.blockSignals(True)
		self.addItem('')

		for entry in data:
			#if isinstance(entry, basestring):
			#	self.addItem(entry)

			if 'icon' in entry:
				icon = qicons.Icon(entry['icon']).getQIcon()
				self.addItem(icon, entry[display_key])
			else:
				self.addItem(entry[display_key])
		self.blockSignals(False)

	def on_changed(self, idx):
		if not self.data:
			return
		if self.first_empty and idx == 0:
			self.changed.emit('')
			self.signal_combo_changed.emit('')
			self.setToolTip('')
			self.setStatusTip('')
			return
		elif self.first_empty:
			idx -= 1

		self.changed.emit(self.data[idx])
		self.signal_combo_changed.emit(self.data[idx])

		self.setToolTip(self.data[idx]['name'])
		self.setStatusTip(self.data[idx]['name'])

	def get_value(self):
		if not self.data:
			return None
		idx = self.currentIndex()
		if self.first_empty:
			idx -= 1
		if idx == -1:#ok
			return None
		data = self.data[idx]
		#if 'ID' in data:
		return data#

	def set_value(self, value, blockSignals=True):
		if not self.data:
			return
		if value in (None,''):
			qth.setComboValue(self, '', blockSignals)
			return

		data_by_code = dict((d['code'], d) for d in self.data)
		if value in data_by_code:
			qth.setComboValue(self, data_by_code[value]['name'], blockSignals)
			return
		elif 'name' in self.data[0].keys():
			data_by_name = dict((d['name'], d) for d in self.data)
			if value in data_by_name:
				qth.setComboValue(self, data_by_name[value], blockSignals)
				return
		print ValueError(value)



class EntityCombo2(EntityCombo):

	def __init__(self, parent, data=None, display_key='name', first_empty=True):
		assert parent is not None
		QtGui.QComboBox.__init__(self, parent)
		self.DICT = self.__dict__

		self.data = data
		#self.display_key = display_key
		self.first_empty = first_empty
		#self.data = data

		self.currentIndexChanged.connect(self.on_changed)
		if data:
			self.add_items(data, display_key, first_empty)



class ArtistCombo(EntityCombo2):
	def __init__(self, parent, data=None, display_key='shortname', first_empty=True):
		super(ArtistCombo, self).__init__(parent, data, display_key, first_empty)

class SequenceComboLayout(QtGui.QFrame):
	__logname = 'qgui.widgets.SequenceComboLayout'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def __init__(self, parent):
		super(SequenceComboLayout, self).__init__(parent)
		self.__debug('')
		#self._parent = parent
		self.mainLayout = QtGui.QHBoxLayout(self)

		self.setContentsMargins(0,0,0,0)
		self.mainLayout.setContentsMargins(0,0,0,0)
		self.mainLayout.setSpacing(0)

		self.setLayout(self.mainLayout)
		self.sequences = None
		self.seqName = None


	def initSlots(self):
		self.__debug('')
		self.butt_prev.clicked[bool].connect(self.selectPrevSeq)
		self.butt_next.clicked[bool].connect(self.selectNextSeq)

		self.butt_prev.setStyleSheet('{outline: 0}')
		self.butt_next.setStyleSheet('{outline: 0}')
		# fix annoying focus problem
		self.combo.currentIndexChanged.connect(lambda x: self.combo.clearFocus())

##	def makeLayout(self, combo, butt_prev, butt_next, initSlots=True):
##		'''Turns a preexisting combo with two buttons into a SequenceComboLayout'''
##		self.__debug('')
##		self.combo = combo
##		self.butt_prev = butt_prev
##		self.butt_next = butt_next
##
##		for thing in (self.butt_next, self.butt_prev):
##			thing.setFocusPolicy(QtCore.Qt.NoFocus)
##
##		if initSlots:
##			self.initSlots()

	def setDisabled(self, dis):
		#self.label.setDisabled(dis)
		self.__debug('')
		self.combo.setDisabled(dis)
		self.butt_prev.setDisabled(dis)
		self.butt_next.setDisabled(dis)

	def setEnabled(self, enbl):
		self.__debug('')
		self.setDisabled(not enbl)

	def hide(self):
		self.__debug('')
		self.combo.hide()
		self.butt_prev.hide()
		self.butt_next.hide()

	def show(self):
		self.__debug('')
		self.combo.show()
		self.butt_prev.show()
		self.butt_next.show()

	def build(self):
		self.__debug('')
		#if 'maya' not in sy
##		self.label = QtGui.QLabel()
##		self.label.setText('Sequence: ')
##		self.layout.addWidget(self.label)
##		self.seq_butt = QtGui.QPushButton(self.parent())
##		self.seq_butt.setFlat(True)
##		self.seq_butt.setIcon(qicons.shotgun.Shot.getQIcon())
##		self.layout.addWidget(self.seq_butt)

		from qshot.qt.widgets.ugly_old_completerCombo import CompleterCombo
		#self.combo = QtGui.QComboBox(self.parent())
		self.combo = CompleterCombo()
		self.combo.setMinimumContentsLength(8)
		self.combo.setMaxVisibleItems(50)
		self.combo.setMaximumWidth(70)
		self.combo.setToolTip('Select sequence')
		self.combo.setStatusTip('Select sequence')

		self.butt_prev = QtGui.QPushButton(self.parent())
		self.butt_next = QtGui.QPushButton(self.parent())
		self.butt_prev.setText('<')
		self.butt_next.setText('>')
		self.butt_prev.setMaximumHeight(20)
		self.butt_next.setMaximumHeight(20)
		self.butt_prev.setMaximumWidth(20)
		self.butt_next.setMaximumWidth(20)
		self.butt_prev.setFlat(True)
		self.butt_next.setFlat(True)

		#palette.buttonPalette(self.butt_prev)
		#palette.buttonPalette(self.butt_next)

		self.mainLayout.addWidget(self.combo)
		self.mainLayout.addWidget(self.butt_prev)
		self.mainLayout.addWidget(self.butt_next)

		self.initSlots()

		for thing in (self.butt_next, self.butt_prev):
			thing.setFocusPolicy(QtCore.Qt.NoFocus)

		return self

	def fill_seqcombo(self, sequences):
		#	self.fill('deprecate_seqname_argument', sequences)

		#def fill(self, seqName, sequences):
		#self.__debug("seqName: %s; %s sequences" % (seqName, seqName) )
		# todo: this shouldn't take seqname argument
		#if isinstance(seqName, list):
		#	raise TypeError('Expected str, list')

		# first item empty
		sequences = sequences[:]
		sequences.insert(0, {'code':''})

		#self.seqName = ['', seqName][seqName!='deprecate_seqname_argument']
		self.sequences = sequences

		#sequences = sequences or self.sequences

		self.combo.blockSignals(True)
		self.combo.clear()

		#try:
		# if completercombo
		self.combo.addItem('')
		self.combo.setItems([q['code'] for q in sequences])
		#except:

##		self.model = QtGui.QStandardItemModel()
##		for q in sequences:
##			item = QtGui.QStandardItem(q)
##			self.model.appendRow([item])#, checked_item])

##		self.view = QtGui.QTreeView()
##		self.view.setRootIsDecorated(False)
##		self.view.setHeaderHidden(True)
##
##		self.combo.setView(self.view)
##		self.combo.setModel(self.model)

##		if seqName:
##			self.combo.setEditText('')

		self.combo.blockSignals(False)

		return self

##	def setCurrentIndex(self, idx): # just for logging
##		self.log(a=idx)
##		super(self.__class__, self).setCurrentIndex(idx)

	def selectPrevSeq(self, *x):
		self.__debug('')
		currIdx = self.combo.currentIndex()
		self.combo.setCurrentIndex(currIdx-1)

	def selectNextSeq(self, *x):
		self.__debug('')
		currIdx = self.combo.currentIndex()
		#self.combo.blockSignals(True)
		self.combo.setCurrentIndex(currIdx+1)
		#self.combo.blockSignals(False)

	def setValue(self, seqName):
		self.__debug('')

		# oh dear lord, spaghetti hack code
		# if for some reason toolbar not loaded yet, gotta do that now
		#if not self.sequences:

		currentSeqIndex = 0
		add_one = 1# [0,1][self.sequences[0]==''] # ugly
		#if self.parent().__class__.__name__ == 'SolanShotToolbar':
		#	add_one = 0
		if seqName!='':
			for i, q in enumerate(self.sequences):
				if q['code']==seqName:
					currentSeqIndex = i + add_one # ugly bugly
					break

		self.combo.blockSignals(True)
		#self.combo.setCurrentIndex(currentSeqIndex)
		self.combo.blockSignals(False)

	def getValue(self):
		self.__debug('')
		return  qth.getValue(self.combo)