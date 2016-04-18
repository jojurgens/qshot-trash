# -*- coding: utf-8-*-

from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.loggers
import qshot.config as CONFIG
import qshot.config_tasks
import qshot.config as qshconfig
import qshot.config_tasks as config_tasks
_LOGNAME = 'qgui.widgets'

class EntityMenu(QtGui.QMenu):
	signal_entitymenu_changed = QtCore.pyqtSignal(object)
	signal_entitymenu_saved = QtCore.pyqtSignal(object)

##	def __init__(self, parent):
##		super(EntityMenu, self).__init__(parent)
##		self.setStyleSheet('''QMenu::icon:checked { /* appearance of a 'checked' icon */
##     background: gray;
##     border: 1px inset gray;
##     position: absolute;
##     top: 1px;
##     right: 1px;
##     bottom: 1px;
##     left: 1px;
##	 font-size:32px;
## }''')

	def add_items(self, data, display_key, first_empty, checked=None):
		#self.removeAction

		self.data = data
		self.display_key = display_key
		self.first_empty = first_empty

		self.blockSignals(True)
		if first_empty:
			action = qth.makeAction(self, '',
			                        lambda *x: self._on_changed(None))
			action.ENTITY = None

		for entity in data:
			icon = (None, qicons.Icon(entity['icon']).getQIcon())['icon' in entity]
			action = qth.makeAction(self, entity[display_key],
			                        lambda x, e=entity: self._on_changed(e),
			                        icon,
			                        checkable=True)
			action.ENTITY = entity
		self.blockSignals(False)
		self._refresh_check_state(checked)

		if CONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-2882')

	def _refresh_check_state(self, entity):
		if not entity:
			for ac in self.actions():
				ac.setChecked(False)
			return

		for ac in self.actions():
			if not hasattr(ac, 'ENTITY'):
				print 'EntityMenu error: Action has no entity attribute'
				return
			if ac.ENTITY is None:
				continue
##				raise Exception('NOT IMPLEMENTED')
##				if ac.ENTITY is None:
##					ac.setChecked(True)
##				else:
##					ac.setChecked(False)
##				continue
			else:
				ac.setChecked(ac.ENTITY['id'] == entity['id'])


	def _on_changed(self, entity):
		self._refresh_check_state(entity)
		self.signal_entitymenu_changed.emit(entity)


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

	@qshot.catch_errors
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

	def __init__(self, parent=None, data=None, display_key='name', first_empty=True):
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
	def __init__(self, parent=None, data=None, display_key='shortname', first_empty=True):
		super(ArtistCombo, self).__init__(parent, data, display_key, first_empty)


##class StatusCombo(QtGui.QComboBox):
##	changed = QtCore.pyqtSignal(unicode)
##
##	__logname = _LOGNAME + '.StatusCombo'
##	__debug = qshot.loggers.register_logger(__logname).debug
##	__signal = qshot.loggers.register_logger(__logname+'.signals').warn
##
##
##	def __init__(self, parent, entity_type, projectname, step):
##		self.__debug('')
##		QtGui.QComboBox.__init__(self, parent)
##		self._status_icons = qicons.Shotgun().status
##
##		self.values = qshot.config_tasks.get_statuses(entity_type, projectname, step)
##		self.values.insert(0, ('',''))
##
##		self.setMaximumWidth(40)
##		self.view().setMinimumWidth(120) # todo: fontMetrics
##		self.view().setMinimumHeight(len(self.values)*14)
##
##		for status in self.values:
##			if status==('',''):
##				self.addItem('')
##			else:
##				self.addItem(status.icon.getQIcon(), status.name)
##
##		self.currentIndexChanged.connect(self.on_changed)
##
##	def on_changed(self, idx):
##		if idx == 0:
##			self.__debug("emit changed('')")
##			self.changed.emit('')
##		else:
##			self.__debug('emit changed(%s)' % self.values[idx].code)
##			self.changed.emit(self.values[idx].code)
##
##	def get_value(self, code=True):
##		self.__debug('') # who got here
##		status = self.values[self.currentIndex()]
##		if status==('',''):
##			return ''
##		return (status.name, status.code)[code]
##
##	def set_value(self, value, blockSignals=False):
##		self.blockSignals(blockSignals)
##		if not value:
##			qth.setValue(self, '')
##		else:
##			name = [x for x in self.values if (x!=('','') and x.name==value)]
##			code = [x for x in self.values if (x!=('','') and x.code==value)]
##			if name:
##				qth.setValue(self, name[0].name)
##			elif code:
##				qth.setValue(self, code[0].name)
##			else:
##				raise ValueError(value)
##		if blockSignals:
##			self.blockSignals(False)
##
##
##	def get_valuex(self, code=True, name=False):
##		self.__debug('')
##		if code and name:
##			raise ValueError('code and name')
##		status = self.values[self.currentIndex()]
##		if status == ('',''):
##			return None
##		if code or name:
##			return (status.name, status.code)[code]
##		return status



##import qshot.gui.widgetss.statusCombo
##
##class StatusCombo_NEW_FUCKER(qshot.gui.widgetss.statusCombo.IconCheckBoxCombo):
##	changed = QtCore.pyqtSignal(unicode)
##
##	__logname = 'qgui.widgets.StatusCombo'
##	__debug = qshot.loggers.register_logger(__logname).debug
##	__signal = qshot.loggers.register_logger(__logname+'.signals').warn
##
##
##	def __init__(self, parent, entity_type, projectname, step):
##		self.__debug('')
##		self._status_icons = qicons.Shotgun().status
##
##		self.values = qshot.config_tasks.get_statuses(entity_type, projectname, step)
##		#self.values.insert(0, ('',''))
##
##		super(StatusCombo, self).__init__(parent, [x.name for x in self.values])
##
####		self.values = [['', '']],
####		    ['wtg', 'Waiting to Start'],
####		    ['rdy', 'Ready to start'],
####		    ['ip',  'In Progress'],
####		    ['rev', 'To Approval'],
####		    ['apr', 'Approved'],
####		    ['rej', 'Rejected'],
####		    ['cmpt', 'Complete'],
####		    ['fin', 'Final'],
####		    ['omt', 'Omit'],
####		    ['hld', 'ssssOn Hold']]
##
##
##		#self.setMaximumWidth(100)
##		self.view().setMinimumWidth(120) # todo: fontMetrics
##		self.view().setMinimumHeight(len(self.values)*14)
##
##
##
##
######		if step=='clean':
######			self.values.insert(3, ['dlvr',  'Delivered'])
####
####		for status in self.values:
####			if status==('',''):
####				self.addItem('')
####			else:
####				self.addItem(status.icon.getQIcon(), status.name)
####
####		self.currentIndexChanged.connect(self.on_changed)
##
##	def on_changed(self, idx):
##		if idx == 0:
##			self.__debug("emit changed('')")
##			self.changed.emit('')
##		else:
##			self.__debug('emit changed(%s)' % self.values[idx].code)
##			self.changed.emit(self.values[idx].code)
##
##	def get_value(self, code=True):
##		self.__debug('') # who got here
##		status = self.values[self.currentIndex()]
##		if status==('',''):
##			return ''
##		return (status.name, status.code)[code]
##
##	def set_value(self, value, blockSignals=False):
##		self.blockSignals(blockSignals)
##		if not value:
##			qth.setValue(self, '')
##		else:
##			name = [x for x in self.values if (x!=('','') and x.name==value)]
##			code = [x for x in self.values if (x!=('','') and x.code==value)]
##			if name:
##				qth.setValue(self, name[0].name)
##			elif code:
##				qth.setValue(self, code[0].name)
##			else:
##				raise ValueError(value)
##		if blockSignals:
##			self.blockSignals(False)
##
##
##	def get_valuex(self, code=True, name=False):
##		self.__debug('')
##		if code and name:
##			raise ValueError('code and name')
##		status = self.values[self.currentIndex()]
##		if status == ('',''):
##			return None
##		if code or name:
##			return (status.name, status.code)[code]
##		return status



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

	_steps = config_tasks.Steps3()

	def __init__(self, owner, layout=None, steps=None, page_type=''):
		super(StepCombo, self).__init__(owner)
		self.DICT = self.__dict__
		self.__debug('')
		self.page_type = page_type

		self.setStyleSheet(CONFIG.look['stylesheets']['noChromeCombo'])
		self.setToolTip(self.tip)
		self.setStatusTip(self.tip)
		self.setMinimumWidth(78)
		self.setMaximumWidth(78)
		self.view().setFocusPolicy(QtCore.Qt.NoFocus)
		self.view().setMinimumWidth(84)
		self.view().setMinimumHeight(45 + len(steps)*15)

		if layout:
			layout.addWidget(self)

		self.fill(steps)

	def fill(self, steps):
		self.steps = steps

		if len(steps)>1:
			self.addItem(qicons2.qshot.sg_task.getQIcon(), 'Date')
			self.addItem(qicons2.shotgun.Task.getQIcon(), 'Step')
			self.addItem('')
		#self.addSe
		for i, step in enumerate(steps):
			#step = self._steps[self.page_type][step['code']]
			self.addItem(step.qicon, step.name)
			if step.code=='date':
				self.setItemData(i, ("Always play the newest version. If an anim blast "
				                     "is newer than a render, for example, the anim "
				                     "blast will be played."), Qt.ToolTipRole)
			if step.code=='step':
				self.setItemData(i, ("Always play the version that exists for the highest step. "
				                     "If there's a new, approved Anim blast, and an old, "
				                     "rejected render, the render will still be played."), Qt.ToolTipRole)


	tooltips = {
	    'date': ("Always play the newest version. If an Anim blast "
	             "is newer than a render, for example, the anim "
	             "blast will be played."),
	    'status': ("Always play the version that has the highest status. "
	               "If the Anim task is Approved, and a Lighttask is "
	               "In Progress, the blast will be played."),
	    'step': ("Always play the version that exists for the highest step. "
	             "If there's a new, approved Anim blast, and an old, "
	             "rejected render, the render will still be played.")
	}

	def setValue(self, step, blockSignals=True):
		self.__debug('')
		tip = self.tooltips.get(step, '')
		self.setToolTip(tip)
		self.setStatusTip(tip)

		if step.lower() in ('date','status', 'step'):
			qth.setComboValue(self, step.capitalize(), True)
			return

		if isinstance(step, basestring):
			step = {'code': step}
		if step:
			text = step['code']
		else:
			text = ''
		self.blockSignals(blockSignals)
		for i, comboStep in enumerate(self.steps):
			if comboStep['code'].lower() == step['code']:
				self.setCurrentIndex(i+3)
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


##	def setMinimumSize(self, *x):
##		self.combo.setMinimumSize(*x)
##	def addItem(self, *x):
##		self.combo.addItem(*x)
##	def setItemText(self, *x):
##		self.combo.setItemText(*x)

##class ProgressDialog(object):
##	__logname = 'qgui.widgets.ProgressDialog'
##	__debug = qshot.loggers.register_logger(__logname).debug
##
##	def __init__(self, parent=None, app=None):
##		#super(ProgressBarWin, self).__init__(parent)
##		self.__debug('')
##		self.app = QtGui.QApplication.instance()
##
##		progress = QtGui.QProgressDialog("Processing", "Cancel", 0, 100, parent)
##		progress.setWindowModality(QtCore.Qt.WindowModal)
##		progress.setAutoReset(True)
##		progress.setAutoClose(True)
##		progress.setMinimum(0)
##		progress.setMaximum(0)
##		#progress.setCancelButton(0)
##		progress.resize(200, 100)
##		progress.setWindowTitle('Doing bunch of stuff')
##		progress.show()
##		self.app.processEvents()
##		self.pbar = progress
##
##	def hide(self):
##		self.__debug('')
##		self.pbar.hide()
##
##	def show(self):
##		self.__debug('')
##		self.pbar.show()
##
##	def update(self, text, progress=10):
##		self.__debug('')
##		#self.pbar.setValue(progress)
##		self.pbar.setLabelText(text)
##		prinxt progress, text
##		self.app.processEvents()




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

class FlatHoverButt(QtGui.QPushButton):
	def __init__(self, parent, text='', tip='', icon=None, width=0):
		super(FlatHoverButt, self).__init__(parent)
		self.setFlat(True)
		self.setMouseTracking(True)
		self.setFocusPolicy(Qt.NoFocus)
		if text:
			self.setText(text)
		if tip:
			self.setToolTip(tip)
			self.setStatusTip(tip)
		if icon:
			self.setIcon(icon)
		if width:
			self.setMinimumWidth(width)
			self.setMaximumWidth(width)

	def enterEvent(self, e):
		super(FlatHoverButt, self).enterEvent(e)
		self.setFlat(False)

	def leaveEvent(self, e):
		super(FlatHoverButt, self).leaveEvent(e)
		self.setFlat(True)









from qshot.qt import QtGui, QtCore, Qt
import qshot.loggers as log
_LOGNAME = log.get_logname(__file__)
import sys


class DropThumbnail(QtGui.QPushButton):
	signal_receivedDrop = QtCore.pyqtSignal(list)
	__debug = log.register_logger(_LOGNAME).debug

	def __init__(self, parent=None, setImageOnDrop=True):
		super(DropThumbnail, self).__init__(parent)
		self.__debug('')
		self.id = -666
		self.path = None
		self.setImageOnDrop = setImageOnDrop

		self.setMinimumWidth(292)
		self.setMinimumHeight(165)
		self.setMaximumHeight(292)
		self.setMaximumWidth(165)
		self.setAcceptDrops(True)
		self.setIconSize(QtCore.QSize(290, 163))

	def setImage(self, path):
		self.__debug('')
		self.path = path
		#image = QtGui.QImage(QtGui.QPixmap(path))
		icon1 = QtGui.QIcon()
		icon1.addPixmap(QtGui.QPixmap(path))
		self.setIcon(icon1)
		print 'processEvents 84878'
		QtGui.QApplication.processEvents()
		print 'processEvents 84878 done'

	def getValue(self):
		return self.path

	def dragEnterEvent(self, event):
		if event.mimeData().hasUrls:
			url = str(str(event.mimeData().urls()[0]))
			event.accept()
		else:
			event.ignore()

	def dragMoveEvent(self, event):
		event.accept()

	def dropEvent(self, event):
		self.__debug('')
		urls = event.mimeData().urls() # tests the actual presence of an url in the mimeData
		l = []
		for url in event.mimeData().urls(): # todo: fix unicode errors w strangely named files
			l.append(url.toLocalFile()) # url.toEncoded()

		self.signal_receivedDrop.emit(l) # @30i90edi

		if self.setImageOnDrop:
			self.setImage(l[0])

##if __name__=='__main__':
##	app = QtGui.QApplication([])
##	widget = DropThumbnail()
##	widget.show()
##	app.exec_()




import time
from qshot.qt import QtGui,QtCore,Qt
from qshot.loggers import register_logger, get_logname
import qshot.icons2 as qicons
import qshot.api.cache as api_cache
import qshot.qt.qthelpers as qth

_LOGNAME = get_logname(__file__)

class ProjectMenu(QtGui.QMenu):
	changed = QtCore.pyqtSignal(dict)
	project_menu_changed = QtCore.pyqtSignal(dict)
	__debug = register_logger(_LOGNAME+'.ProjectButtonMenu').debug


	_HACK_NAME_OVERRIDES = {
	    'Pelle Politibil 1': u'Pelle Politibil 1: går i vannet',
	    'pelle2': u'Pelle Politibil 2: på Sporet',
	    'solan': u'Solan & Ludvig 1: Jul i Flåklypa',
	    'solan2': u'Solan & Ludvig 2: Herfra til Flåklypa'}

	def __init__(self, parent=None, button=None):
		super(ProjectMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self.DICT = self.__dict__
		self.button = button
		self._project = None
		if button:
			self.button.setMenu(self)
		self.projects = {}

##		if not QtGui.qt5:
##			self.omnibar = self._build_omnibar()
##			wac=QtGui.QWidgetAction(self)
##			wac.setDefaultWidget(self.omnibar)
##			self.addAction(wac)

##		project_cache = api_cache.ProjectCache()
##		projects1 = project_cache.active_projects
##		projects2 = project_cache._more_projects_hack

		import qshot.entities.project.find as project_find
		project_cache = project_find.CachedQueries()
		projects1 = project_cache.active_projects
		projects2 = project_cache.get_more_projects_hack()
		main_projects = []
		more_projects = []
		show_last = []
		for p in projects1:
			if p['code'] in ('knutsen',
			                 'amnesty_international',
			                 'hakkebakke',
			                 'solan2'):
				main_projects.append(p)
			else:
				more_projects.append(p)

##		for p in projects2:
##			if p['code'] in ('rulletrappen',
##			                 'solan',
##			                 'hakkebakke_pilot'):
##				show_last.append(p)

		self.addSeparator()

		self._add_project_actions(self, main_projects)
		self.addSeparator()

		submenu_in_production = QtGui.QMenu(self)
		submenu_in_production.setTearOffEnabled(True)
		submenu_in_production.setTitle('In Production')
		self.addMenu(submenu_in_production)
		self._add_project_actions(submenu_in_production, more_projects)

		submenu_old_projects = QtGui.QMenu(self)
		submenu_old_projects.setTearOffEnabled(True)
		submenu_old_projects.setTitle('Old Projects')
		self.addMenu(submenu_old_projects)
		self._add_project_actions(submenu_old_projects,
		                         [p for p in projects2 if p and p['status'] != 'Test'])

		for x in sorted(show_last, key=lambda x: x['code']):
			self._add_project_actions(self, [x])

	def setProject(self, project,  blockSignals=True):
		if isinstance(project, basestring):
			import qshot.sql.helpers as sqh
			self._project = sqh.execute("SELECT * FROM Project WHERE code='%s'" % project)[0]
		else:
			self._project = project

		name = self._project['name']
		name = self._HACK_NAME_OVERRIDES.get(name, name).replace('&','&&')

		self.button.setText(name+' ')
		icon = self._get_icon(self._project)
		if icon:
			self.button.setIcon(icon.getQIcon())
		return self._project

	def project(self):
		return self._project

	def findProject(self, projectname):
		return api_cache.ProjectCache().get(projectname)

	def _add_project_actions(self, parent, projects):
		for prj in projects:
			name = prj['name'] or prj['code']
			name = self._HACK_NAME_OVERRIDES.get(name, name)
			name = name.replace('&', '&&')
			icon = self._get_icon(prj)

			callback = lambda x, p=prj, ic=icon: self._on_project_selected(p, ic)
			ac = qth.makeAction(parent, name, callback, icon)

			ac._DATA = prj
		self.projects.update(dict((e['id'], e) for e in projects))

	def _get_icon(self, prj):
		#prj = self.projects.get(prj['id'], prj)
		#icon = qicons.getProjectIcon('project_type', prj['project_type'])
		return None

	def _on_project_selected(self, project, icon):
		name = project['name'].replace('&','&&')
		self.button.setText(name+'  ')
		if icon:
			self.button.setIcon(icon.getQIcon())
		self.changed.emit(project)
		self.project_menu_changed.emit(project)


	def _build_omnibar(self):
		import qshot.qt.omnibar.omnibar as omnibar
		import qshot.qt.omnibar.loader as loader
		import qshot.qt.omnibar.constants as constants

		class DataLoader(loader.LoaderThread):
			"""Thread to populate the initial file list"""
			def __init__(self, root='', mask=None, func=None, parent=None):
				super(DataLoader, self).__init__(func, parent)
				self._root = root
				self._mask = mask

			def __len__(self):
				"""Returns how much of the long name to trim"""
				return len(self._root)

			def run(self):
				tm = time.time()
				from qshot.sql.helpers import execute
				if qshot.LOCATION=='animando':
					assets = execute(("SELECT id, code, name, project_type, agency, client, "
						              "year, technique, status FROM Project WHERE tagstr='animando'"),
						             scoped_session=True)
				else:
					assets = execute(("SELECT id, code, name, project_type, agency, client, "
						              "year, technique, status FROM Project"),
						             scoped_session=True)
				for ass in assets:
					subject = (ass['name'] or ass['code'])
					item = QtGui.QStandardItem(subject)
					content = str(ass['year']) or ''
					item.setData(subject.lower(), constants.FILTER_ROLE)
					item.setData(ass, constants.DATA_ROLE)
					item.setData('{project_type}/{technique} - {year}'.format(**ass),
					             constants.LONG_NAME_ROLE)
					#item.setData('%i <b>%s</b>: %s' % (ass['id'], content, ass['technique']),
					#             constants.LONG_NAME_ROLE)
					#item.setData(self._func, constants.COMMAND_ROLE)

					self._model.appendRow(item)
				#print 'OmniBar QThread got %i in %s' % (len(assets), time.time()-tm)

		loader = DataLoader()
		omnibar = omnibar.Omnibar(self, loader)
		omnibar._view.setMinimumWidth(250)
		omnibar._view.setMaximumHeight(600)

		def shitSelected(slef, project):
			icon = slef._get_icon(project)
			slef._on_project_selected(project, icon)
			slef.hide()

		omnibar.somethingSelected.connect(lambda x: shitSelected(self, x))
		return omnibar


class ProjectMenuButton(QtGui.QPushButton):
	changed = QtCore.pyqtSignal(dict)
	useGetValue = True
	def __init__(self, parent=None):
		super(ProjectMenuButton, self).__init__(parent)
		self.menu = ProjectMenu(self, self)
		self.menu.changed.connect(self.changed)
		self.menu.changed.connect(self.changed)

	def setProject(self, project):
		return self.menu.setProject(project)

	def project(self):
		return self.menu.project()

	def findProject(self):
		return self.menu.findProject()

	def getValue(self):
		return self.menu.project()


def _demo():
	app = QtGui.QApplication([])
	mainWidget = QtGui.QWidget()
	layout = QtGui.QVBoxLayout(mainWidget)
	button = ProjectMenuButton(mainWidget)
	layout.addWidget(button)
	label = QtGui.QLabel('knerten_01 preselected')
	layout.addWidget(label)

	# To set a project programaically, call `button.setProject()` with the project
	# code (not the same as project name; check Qshot if unsure)
	button.setProject('knerten_01')

	# The `changed` signal is triggered when the user selects a project
	def callback(project):
		label.setText(project['name']+' selected')
	button.changed.connect(callback)

	# Use button.project() to find out what is currently selected.
	project = button.project()

	mainWidget.show()
	app.exec_()


if __name__=='__main__':
	_demo()