
class SequenceComboLayout(QtGui.QFrame): # used in 2.6

	__debug = loggers.register_logger(_LOGNAME+'.SequenceComboLayout').debug

	def __init__(self, parent):
		super(SequenceComboLayout, self).__init__(parent)
		self.__debug('')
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

		from qshot.qt.widgets.ugly_old_completerCombo import CompleterCombo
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

		self.mainLayout.addWidget(self.combo)
		self.mainLayout.addWidget(self.butt_prev)
		self.mainLayout.addWidget(self.butt_next)

		self.initSlots()

		for thing in (self.butt_next, self.butt_prev):
			thing.setFocusPolicy(QtCore.Qt.NoFocus)

		return self

	def fill_seqcombo(self, sequences):
		sequences = sequences[:]
		sequences.insert(0, {'code':''})
		self.sequences = sequences

		self.combo.blockSignals(True)
		self.combo.clear()

		self.combo.addItem('')
		self.combo.setItems([q['code'] for q in sequences])
		self.combo.blockSignals(False)

		return self

	def selectPrevSeq(self, *x):
		self.__debug('')
		currIdx = self.combo.currentIndex()
		self.combo.setCurrentIndex(currIdx-1)

	def selectNextSeq(self, *x):
		self.__debug('')
		currIdx = self.combo.currentIndex()
		self.combo.setCurrentIndex(currIdx+1)

	def setValue(self, seqName):
		self.__debug('')
		currentSeqIndex = 0
		if seqName!='':
			for i, q in enumerate(self.sequences):
				if q['code']==seqName:
					currentSeqIndex = i + 1 # ugly bugly
					break

		self.combo.blockSignals(True)
		self.combo.blockSignals(False)

	def getValue(self):
		self.__debug('')
		return  qth.getValue(self.combo)


class ProjectCombo(QtGui.QComboBox):

	projectChanged = QtCore.pyqtSignal(QtCore.QString)

	__logname = 'qgui.widgets.ProjectCombo'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	def __init__(self, parent):
		super(ProjectCombo, self).__init__(parent)
		self.__debug('')
		self.currentIndexChanged.connect(self.onChangeValue)


	def set_project_names(self, projectnames, default_project=''):
		self.projectnames = projectnames[:]
		if self.projectnames[0]:
			self.projectnames = [''] + self.projectnames

		self.setToolTip('Select Project')
		self.setStatusTip('Select Project')

		for prj in [''] + self.projectnames:
			self.addItem(prj)

		if default_project:
			self.setValue(default_project, blockSignals=True)


	def setValue(self, projectname, blockSignals=False):
		self.__debug('')
		self.blockSignals(blockSignals)

		qth.setValue(self, projectname)

##		for i, prj in enumerate(self.projectnames):
##			if prj == projectname:
##				self.setCurrentIndex(i)
##				self.blockSignals(False)
##				return

		#self.setCurrentIndex(0)
		self.blockSignals(False)


	def onChangeValue(self, x):
		project = self.currentText()
		self.__signal('emit projectChanged(%s)' % project)
		self.projectChanged.emit(project)