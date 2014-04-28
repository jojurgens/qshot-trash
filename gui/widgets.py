from qshot.qt import QtGui, QtCore
import qshot.qt.icons as qicons
import qshot.qt.qthelpers as qth
import qshot.loggers
import qshot.config_tasks
import qshot.config as qshconfig

class EntityCombo(QtGui.QComboBox):
	changed = QtCore.pyqtSignal(unicode)

	def __init__(self, parent=None, values=None):
		QtGui.QComboBox.__init__(self, parent)

		self.currentIndexChanged.connect(self.on_changed)
		self.values = []
		self.set_values(values)

	def set_values(self, values):
		if not values:
			return
		if values[0] in ('', ('',''), ['','']):
			values[0] = ('','')
		elif values[0]:
			values.insert(0, ('',''))

		for (code, status) in sorted(values):
			try:
				icon = status and qicons.Shotgun().status(status).getQIcon() or ''
			except:
				icon = ''
			if icon:
				self.addItem(icon, code)
			else:
				self.addItem(code)

			self.values.append(code)

	def on_changed(self, idx):
		if self.values:
			if not self.values[idx]:
				self.changed.emit('')#hack
				self.setToolTip('')
				self.setStatusTip('')
			else:
				self.changed.emit(self.values[idx])
				self.setToolTip(self.values[idx])
				self.setStatusTip(self.values[idx])

	def get_value(self):
		if not self.values:
			return None
		idx = self.currentIndex()
		return self.values[idx]

	def set_value(self, value, blockSignals=True):
		qth.setValue(self, value, blockSignals)

##	def addItem(self, icon, value):
##		super(EntityCombo, self).addItem(value)
##		self.values.append(value)


class ArtistCombo(EntityCombo):
	#changed = QtCore.pyqtSignal(unicode)

	def __init__(self, parent, assignees):
		QtGui.QComboBox.__init__(self, parent)

		self.values = []
		#for step, artists val in values:
		#	self.
		self.currentIndexChanged.connect(self.on_changed)
		self.values = assignees

		for shortname, longname in assignees:
			self.addItem(shortname)

		self.view().setMinimumHeight(len(assignees)*13)
		#self.addItem(str(self.view().sizeHint()))
		#v = self.view()

	def on_changed(self, idx):
		self.changed.emit(self.values[idx][1])

	def get_value(self, shortname=True):
		idx = self.currentIndex()
		return self.values[idx][not shortname]



##status_icons = qicons.Shotgun().status
##
##
##class EntityCombo(QtGui.QComboBox):
##	changed = QtCore.pyqtSignal(unicode)
##	status_icons = status_icons

class StatusCombo(QtGui.QComboBox):
	changed = QtCore.pyqtSignal(unicode)

	__logname = 'qgui.widgets.StatusCombo'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn


	def __init__(self, parent, entity_type, projectname, step):
		self.__debug('')
		QtGui.QComboBox.__init__(self, parent)
		self._status_icons = qicons.Shotgun().status


		self.values = qshot.config_tasks.get_statuses(entity_type, projectname, step)
		self.values.insert(0, ('',''))
##		self.values = [['', '']],
##		    ['wtg', 'Waiting to Start'],
##		    ['rdy', 'Ready to start'],
##		    ['ip',  'In Progress'],
##		    ['rev', 'To Approval'],
##		    ['apr', 'Approved'],
##		    ['rej', 'Rejected'],
##		    ['cmpt', 'Complete'],
##		    ['fin', 'Final'],
##		    ['omt', 'Omit'],
##		    ['hld', 'ssssOn Hold']]


		self.setMaximumWidth(40)
		self.view().setMinimumWidth(120) # todo: fontMetrics
		self.view().setMinimumHeight(len(self.values)*14)

##		if step=='clean':
##			self.values.insert(3, ['dlvr',  'Delivered'])

		for status in self.values:
			if status==('',''):
				self.addItem('')
			else:
				self.addItem(status.icon.getQIcon(), status.name)

		self.currentIndexChanged.connect(self.on_changed)

	def on_changed(self, idx):
		if idx == 0:
			self.__debug("emit changed('')")
			self.changed.emit('')
		else:
			self.__debug('emit changed(%s)' % self.values[idx].code)
			self.changed.emit(self.values[idx].code)

	def get_value(self, code=True):
		self.__debug('') # who got here
		status = self.values[self.currentIndex()]
		if status==('',''):
			return ''
		return (status.name, status.code)[code]

	def set_value(self, value, blockSignals=False):
		self.blockSignals(blockSignals)
		if not value:
			qth.setValue(self, '')
		else:
			name = [x for x in self.values if (x!=('','') and x.name==value)]
			code = [x for x in self.values if (x!=('','') and x.code==value)]
			if name:
				qth.setValue(self, name[0].name)
			elif code:
				qth.setValue(self, code[0].name)
			else:
				raise ValueError(value)
		if blockSignals:
			self.blockSignals(False)


	def get_valuex(self, code=True, name=False):
		self.__debug('')
		if code and name:
			raise ValueError('code and name')
		status = self.values[self.currentIndex()]
		if status == ('',''):
			return None
		if code or name:
			return (status.name, status.code)[code]
		return status



import qshot.gui.widgetss.statusCombo

class StatusCombo_NEW_FUCKER(qshot.gui.widgetss.statusCombo.IconCheckBoxCombo):
	changed = QtCore.pyqtSignal(unicode)

	__logname = 'qgui.widgets.StatusCombo'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn


	def __init__(self, parent, entity_type, projectname, step):
		self.__debug('')
		self._status_icons = qicons.Shotgun().status

		self.values = qshot.config_tasks.get_statuses(entity_type, projectname, step)
		#self.values.insert(0, ('',''))

		super(StatusCombo, self).__init__(parent, [x.name for x in self.values])

##		self.values = [['', '']],
##		    ['wtg', 'Waiting to Start'],
##		    ['rdy', 'Ready to start'],
##		    ['ip',  'In Progress'],
##		    ['rev', 'To Approval'],
##		    ['apr', 'Approved'],
##		    ['rej', 'Rejected'],
##		    ['cmpt', 'Complete'],
##		    ['fin', 'Final'],
##		    ['omt', 'Omit'],
##		    ['hld', 'ssssOn Hold']]


		#self.setMaximumWidth(100)
		self.view().setMinimumWidth(120) # todo: fontMetrics
		self.view().setMinimumHeight(len(self.values)*14)




####		if step=='clean':
####			self.values.insert(3, ['dlvr',  'Delivered'])
##
##		for status in self.values:
##			if status==('',''):
##				self.addItem('')
##			else:
##				self.addItem(status.icon.getQIcon(), status.name)
##
##		self.currentIndexChanged.connect(self.on_changed)

	def on_changed(self, idx):
		if idx == 0:
			self.__debug("emit changed('')")
			self.changed.emit('')
		else:
			self.__debug('emit changed(%s)' % self.values[idx].code)
			self.changed.emit(self.values[idx].code)

	def get_value(self, code=True):
		self.__debug('') # who got here
		status = self.values[self.currentIndex()]
		if status==('',''):
			return ''
		return (status.name, status.code)[code]

	def set_value(self, value, blockSignals=False):
		self.blockSignals(blockSignals)
		if not value:
			qth.setValue(self, '')
		else:
			name = [x for x in self.values if (x!=('','') and x.name==value)]
			code = [x for x in self.values if (x!=('','') and x.code==value)]
			if name:
				qth.setValue(self, name[0].name)
			elif code:
				qth.setValue(self, code[0].name)
			else:
				raise ValueError(value)
		if blockSignals:
			self.blockSignals(False)


	def get_valuex(self, code=True, name=False):
		self.__debug('')
		if code and name:
			raise ValueError('code and name')
		status = self.values[self.currentIndex()]
		if status == ('',''):
			return None
		if code or name:
			return (status.name, status.code)[code]
		return status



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


class StepCombo(QtGui.QComboBox):
	changed = QtCore.pyqtSignal(QtCore.QString)
	tip = 'Select pipeline step to use for image sequence paths and Rv playback'

	__logname = 'qgui.widgets.StepCombo'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	_steps = qshconfig.Steps()

	def __init__(self, owner, layout=None, steps=None):
		super(StepCombo, self).__init__(owner)
		self.__debug('')

		self.steps = steps
		self.setToolTip(self.tip)
		self.setStatusTip(self.tip)
		self.view().setMinimumWidth(63)

		for step in steps:
			step = self._steps[step]
			self.addItem(step.qicon, step.name)

		if layout:
			layout.addWidget(self)

	#def fill(self, steps):


	def setValue(self, step, blockSignals=True):
		self.__debug('')
		step = step or ''
		self.blockSignals(blockSignals)
		for i, comboStep in enumerate(self.steps):
			if comboStep.lower() == step:
				self.setCurrentIndex(i)
				self.blockSignals(False)
				return
		self.setCurrentIndex(0)
		self.blockSignals(False)

	def getValue(self):
		return str(self.currentText()).lower()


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
		self.butt_prev.clicked.connect(self.selectPrevSeq)
		self.butt_next.clicked.connect(self.selectNextSeq)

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

		from qshot.programs.shotgun_model.gui.completerCombo import CompleterCombo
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
		#	self.fill('decrepate_seqname_argument', sequences)

		#def fill(self, seqName, sequences):
		#self.__debug("seqName: %s; %s sequences" % (seqName, seqName) )
		# todo: this shouldn't take seqname argument
		#if isinstance(seqName, list):
		#	raise TypeError('Expected str, list')

		# first item empty
		sequences = sequences[:]
		sequences.insert(0, {'code':''})

		#self.seqName = ['', seqName][seqName!='decrepate_seqname_argument']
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


##	def setMinimumSize(self, *x):
##		self.combo.setMinimumSize(*x)
##	def addItem(self, *x):
##		self.combo.addItem(*x)
##	def setItemText(self, *x):
##		self.combo.setItemText(*x)

class ProgressDialog(object):
	__logname = 'qgui.widgets.ProgressDialog'
	__debug = qshot.loggers.register_logger(__logname).debug

	def __init__(self, parent=None, app=None):
		#super(ProgressBarWin, self).__init__(parent)
		self.__debug('')
		self.app = QtGui.QApplication.instance()

		progress = QtGui.QProgressDialog("Processing", "Cancel", 0, 100, parent)
		progress.setWindowModality(QtCore.Qt.WindowModal)
		progress.setAutoReset(True)
		progress.setAutoClose(True)
		progress.setMinimum(0)
		progress.setMaximum(0)
		#progress.setCancelButton(0)
		progress.resize(200, 100)
		progress.setWindowTitle('Doing bunch of stuff')
		progress.show()
		self.app.processEvents()
		self.pbar = progress

	def hide(self):
		self.__debug('')
		self.pbar.hide()

	def show(self):
		self.__debug('')
		self.pbar.show()

	def update(self, text, progress=10):
		self.__debug('')
		#self.pbar.setValue(progress)
		self.pbar.setLabelText(text)
		print progress, text
		self.app.processEvents()




##import qshot.qgrid._dependencies.widgetMenu as widgetMenu
##class DataSourceMenu(widgetMenu.WidgetMenu):
##	doc = 'Set where the shot data should be loaded from: Xml files, Shotgun or current Maya scene'''
##
##	triggered = QtCore.pyqtSignal(QtCore.QString)
##
##	__logname = 'qgui.widgets.DataSourceMenu'
##	__debug = qshot.loggers.register_logger(__logname).debug
##	__signal = qshot.loggers.register_logger(__logname+'.signals').warn
##
##	def __init__(self, parent, defaultValue='maya'):
##		self.__debug('')
##		super(self.__class__, self).__init__(parent, width=20, setTextLabel=False)
##
##		self.items = {
##		    'xml':        self.addItem('XML',         qicons.filetypes.xml,  self.onTriggered),
##		    'maya':       self.addItem('Maya',        qicons.maya_logo,      self.onTriggered),
##		    'filesystem': self.addItem('File System', qicons.filetypes.tree, self.onTriggered),
##		}
##
##		self.selectWidget(self.items[defaultValue])
##
##		self.setToolTip(self.doc)
##		self.setStatusTip(self.doc)
##
##	def addItem(self, title, icon, callback, main=False):
##		self.__debug('')
##		menuWidget = widgetMenu.AuimdWidget(self, title, icon, callback, iconWidth=16)
##		self.newWidget(menuWidget)
##		return menuWidget
##
####
##	def setValue(self, which, blockSignals=True):
##		self.__debug('')
##		self.blockSignals(blockSignals)
##		self.selectWidget(self.items[which])
##		self.blockSignals(False)
##
####		menuWidget = widgetMenu.AuimdWidget(self, title, icon, callback, iconWidth=16)
####		self.newWidget(menuWidget)
####		return menuWidget
##
##
##
##	def onTriggered(self, widget):
##		'''Signalled by widgetMenu.WidgetMenu.widgetSelected (triggered slot)'''
##		self.__debug('')
##		selected = widget.widgetTitle()
##
##		self.__signal("emit triggered('%s')" % selected)
##		self.triggered.emit(selected)



class RotatedLabel(QtGui.QLabel):
	def __init__(self, text, direction=-90):
		super(RotatedLabel, self).__init__(text)
		self.text = text
		self.setFixedHeight(self.width())
		self.setFixedWidth(20)
		self.direction = direction

	def paintEvent(self, event):
		painter = QtGui.QPainter(self)
		#painter.setPen(QtGui.QColor(111,12,213))
		painter.setPen(QtGui.QColor(200,200,200))
		if self.direction==-90:
			painter.translate(20, self.height())
		painter.rotate(self.direction)
		painter.drawText(0, 0, self.text)
		painter.end()
