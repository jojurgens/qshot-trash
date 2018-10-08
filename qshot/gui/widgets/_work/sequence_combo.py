from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qthelpers as qth
import qshot.loggers
import qshot.config as CONFIG


class SequenceComboLayout(QtGui.QFrame):
	__logname = 'qgui.widgets.SequenceComboLayout'
	__debug = qshot.loggers.register_logger(__logname).debug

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

if __name__=='__main__':
	app = QtGui.QApplication([])
	seqs = qshot.find('Sequence', projectname='kutoppen').execute()
	widget = SequenceComboLayout(None)
	widget.build()
	widget.fill_seqcombo(seqs._raw)
	widget.show()
	app.exec_()