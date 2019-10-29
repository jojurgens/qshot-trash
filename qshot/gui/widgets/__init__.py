# -*- coding: utf-8-*-

import qshot as _qshot
from qshot.qt import QtGui as _QtGui, QtCore as _QtCore, Qt as _Qt
import qshot.icons2 as _qicons
import qshot.qt.qthelpers as _qth
import qshot.loggers2 as _loggers
import qshot.config as _CONFIG
import qshot.config.tasks as _config_tasks
_LOGNAME = _loggers.getLogName(__file__)

class EntityMenu(_QtGui.QMenu): # used in 2.6
	signal_entitymenu_changed = _QtCore.Signal(object)
	signal_entitymenu_saved = _QtCore.Signal(object)
	_log = _loggers.getLogger(_LOGNAME+'.EntityMenu')

	def __init__(self, parent):
		super(EntityMenu, self).__init__(parent)
		self.setStyleSheet('''QMenu::icon:checked { /* appearance of a 'checked' icon */
		                                            background: gray;
		                                            border: 1px inset pink;
		                                            position: absolute;
		                                            top: 1px;
		                                            right: 1px;
		                                            bottom: 1px;
		                                            left: 1px;
		                                            font-size:32px;
		                                        }''')

	def add_items(self, data, display_key, first_empty, checked=None):
		self.data = data
		self.display_key = display_key
		self.first_empty = first_empty

		self.blockSignals(True)
		if first_empty:
			action = _qth.makeAction(self, '',
			                         lambda *x: self._on_changed(None))
			action.ENTITY = None

		for entity in data:
			icon = (None, _qicons.Icon(entity['icon']).getQIcon())['icon' in entity]
			action = _qth.makeAction(self, entity[display_key],
			                         lambda x, e=entity: self._on_changed(e),
			                         icon,
			                         checkable=True)
			action.ENTITY = entity
		self.blockSignals(False)
		self._refresh_check_state(checked)

		if _CONFIG.debug['show_menu_labels']:
			_qth.makeAction(self, 'm-2882')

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
				#if _qshot.USERNAME in ('jo','joju'):
				#	raise Exception('sdkjskdjskjdsj')
				ac.ENTITY
			else:
				ac.setChecked(ac.ENTITY['id'] == entity['id'])


	def _on_changed(self, entity):
		self._refresh_check_state(entity)
		self.signal_entitymenu_changed.emit(entity)


class EntityCombo(_QtGui.QComboBox): # used in 2.6
	signal_combo_changed = _QtCore.pyqtSignal(object)

	def __init__(self, parent):
		super(EntityCombo, self).__init__(parent)
		self._log = _loggers.getLogger(_LOGNAME+'.'+self.__class__.__name__)
		self.DICT = self.__dict__
		self.data = None
		self.first_empty = None

	def add_items(self, data, display_key='name', first_empty=False):
		self._log.nag('')
		self.clear()
		self.data = data
		self.display_key = display_key
		self.first_empty = first_empty

		self.blockSignals(True)
		self.addItem('')

		for entry in data:
			if 'icon' in entry:
				icon = _qicons.Icon(entry['icon']).getQIcon()
				self.addItem(icon, entry[display_key])
			else:
				self.addItem(entry[display_key])
		self.blockSignals(False)

	def on_changed(self, idx):
		self._log.nag('')
		if not self.data:
			return
		if self.first_empty and idx == 0:
			self.signal_combo_changed.emit('')
			self.setToolTip('')
			self.setStatusTip('')
			return
		elif self.first_empty:
			idx -= 1

		self.signal_combo_changed.emit(self.data[idx])

		self.setToolTip(self.data[idx]['name'])
		self.setStatusTip(self.data[idx]['name'])

	@_qshot.catch_errors
	def get_value(self):
		self._log.nag2('')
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
		self._log.nag('')
		if not self.data:
			return
		if value in (None,''):
			_qth.setComboValue(self, '', blockSignals)
			return

		data_by_code = dict((d['code'], d) for d in self.data)
		if value in data_by_code:
			_qth.setComboValue(self, data_by_code[value]['name'], blockSignals)
			return
		elif isinstance(self.data, (list, tuple)):
			self._log.warn('EntityCombo.data is list - should be dict') # breakpoint 2018-11-17
			return
		elif 'name' in self.data[0].keys():
			data_by_name = dict((d['name'], d) for d in self.data)
			if value in data_by_name:
				_qth.setComboValue(self, data_by_name[value], blockSignals)
				return
		_qshot.RAISE_HELL("Failed to set value: %s on '%s' (%s)" % (value, self, self.objectName()))


class EntityCombo2(EntityCombo): # used in 2.6

	def __init__(self, parent, data=None, display_key='name', first_empty=True):  # used in 2.6
		assert parent is not None
		_QtGui.QComboBox.__init__(self, parent)
		self.DICT = self.__dict__
		self._log = _loggers.getLogger(_LOGNAME+'.'+self.__class__.__name__)

		self.data = data
		self.first_empty = first_empty

		self.currentIndexChanged.connect(self.on_changed)
		if data:
			self.add_items(data, display_key, first_empty)


class ArtistCombo(EntityCombo2): # used in 2.6
	def __init__(self, parent, data=None, display_key='shortname', first_empty=True):
		super(ArtistCombo, self).__init__(parent, data, display_key, first_empty)
		self._log.nag('')


class StepCombo(_QtGui.QComboBox): # used in 2.6
	changed = _QtCore.pyqtSignal(unicode)
	tip = 'Select pipeline step to use for image sequence paths and Rv playback'
	__debug = _loggers.getLogger(_LOGNAME+'.StepCombo').debug

	_steps = _config_tasks.Steps3()

	def __init__(self, owner, layout=None, steps=None, page_type=''):
		super(StepCombo, self).__init__(owner)
		self.DICT = self.__dict__
		self.__debug('')
		self.page_type = page_type

		self.setStyleSheet(_CONFIG.look['stylesheets']['noChromeCombo'])
		self.setToolTip(self.tip)
		self.setStatusTip(self.tip)
		self.setMinimumWidth(78)
		self.setMaximumWidth(78)
		self.view().setFocusPolicy(_QtCore._Qt.NoFocus)
		self.view().setMinimumWidth(84)
		self.view().setMinimumHeight(45 + len(steps)*15)

		if layout:
			layout.addWidget(self)

		self.fill(steps)

	def fill(self, steps):
		self.steps = steps

		if len(steps)>1:
			self.addItem(_qicons2.qshot.sg_task.getQIcon(), 'Date')
			self.addItem(_qicons2.shotgun.Task.getQIcon(), 'Step')
			self.addItem('')

		for i, step in enumerate(steps):
			self.addItem(step.qicon, step.name)
			if step.code=='date':
				self.setItemData(i, ("Always play the newest version. If an anim blast "
				                     "is newer than a render, for example, the anim "
				                     "blast will be played."), _Qt.ToolTipRole)
			if step.code=='step':
				self.setItemData(i, ("Always play the version that exists for the highest step. "
				                     "If there's a new, approved Anim blast, and an old, "
				                     "rejected render, the render will still be played."), _Qt.ToolTipRole)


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
			_qth.setComboValue(self, step.capitalize(), True)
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


class RotatedLabel(_QtGui.QLabel):
	def __init__(self, text, direction=-90):
		super(RotatedLabel, self).__init__(text)
		self.text = text
		self.setFixedHeight(self.width())
		self.setFixedWidth(20)
		self.direction = direction

	def paintEvent(self, event):
		painter = _QtGui.QPainter(self)
		#painter.setPen(_QtGui.QColor(111,12,213))
		painter.setPen(_QtGui.QColor(200,200,200))
		if self.direction==-90:
			painter.translate(20, self.height())
		painter.rotate(self.direction)
		painter.drawText(0, 0, self.text)
		painter.end()


class FlatHoverButt(_QtGui.QPushButton): # used in 2.6
	def __init__(self, parent, text='', tip='', icon=None, width=0):
		super(FlatHoverButt, self).__init__(parent)
		self.setFlat(True)
		self.setMouseTracking(True)
		self.setFocusPolicy(_Qt.NoFocus)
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


class DropThumbnail(_QtGui.QPushButton): # used in 2.6
	signal_receivedDrop = _QtCore.pyqtSignal(list)
	__debug = _loggers.getLogger(_LOGNAME+'.DropThumbnail').debug

	def __init__(self, parent, setImageOnDrop=True):
		assert parent is not None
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
		self.setIconSize(_QtCore.QSize(290, 163))

	def setImage(self, path):
		self.__debug('')
		self.path = path
		icon1 = _QtGui.QIcon()
		icon1.addPixmap(_QtGui.QPixmap(path))
		self.setIcon(icon1)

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


class ProjectMenu_SeqList(_QtGui.QWidget):
	projectSelected = _QtCore.Signal(object)
	sequenceSelected = _QtCore.Signal(list)

	def __init__(self, parent, project='', sequence='', lazy=False):
		#assert parent is not None
		super(ProjectMenu_SeqList, self).__init__(parent)
		self.setObjectName('ProjectMenu_SeqList')
		if not lazy:
			self.build(project)

	def build(self, project):
		lay = _QtGui.QVBoxLayout(self)

		import qshot.gui.widgets.projectmenu as prjmenu
		import qshot.gui.sidebar.sidebar_seqlist as seqlist

		self.projectButton = prjmenu.ProjectMenuButton2(self)
		self.projectButton.setMinimumWidth(150)
		self.projectButton.setText('Select Project')
		self.projectButton.changed.connect(lambda x: self.projectSelected.emit(x))
		self.projectButton.changed.connect(lambda x: self.loadSequences(x))
		lay.addWidget(self.projectButton)

		self.seqlist = seqlist.SeqListWidget(self, config_page={'project': None,
		                                                        'page_type':'Sequence'})

		self.seqlist.entitylist_selectionChanged.connect(
		    lambda x: self.sequenceSelected.emit(x))
		lay.addWidget(self.seqlist)

		if project:
			self.setProject(project)

	def project(self):
		return self.projectButton.project()

	def setProject(self, project):
		self.projectButton.setProject(project, blockSignals=True)
		self.loadSequences(project)

	def loadSequences(self, project):
		#self.setDisabled(True)
		self.setCursor(_Qt.BusyCursor)
		_QtGui.QApplication.processEvents()
		self.projectButton.setProject(project, blockSignals=True)
		self.seqlist.config_page = {'page_type': 'Sequence',
		                            'project': project,
		                            'projectname': project['code']}
		self.seqlist.load()
		self.setCursor(_Qt.ArrowCursor)
		self.setEnabled(True)


##if __name__=='__main__':
##	import qshot.qt.darkscheme as ds
##	app = _QtGui.QApplication([])
##	from qshot.config import default_projects as _default_projects
##	widgets = []
##	#for i in range(10):
##	widget = ProjectMenu_SeqList(None)
##	widget.setProject(_default_projects['elias'])
##	ds.applyScheme(widget)
##	widget.show()
##	widgets.append(widget)
##	app.exec_()


##def _demo():
##	app = _QtGui.QApplication([])
##	mainWidget = _QtGui.QWidget()
##	layout = _QtGui.QVBoxLayout(mainWidget)
##	#button = ProjectMenuButton(mainWidget)
##	layout.addWidget(button)
##	label = _QtGui.QLabel('knerten_01 preselected')
##	layout.addWidget(label)
##
##	# To set a project programaically, call `button.setProject()` with the project
##	# code (not the same as project name; check Qshot if unsure)
##	button.setProject('knerten_01')
##
##	# The `changed` signal is triggered when the user selects a project
##	def callback(project):
##		label.setText(project['name']+' selected')
##	button.changed.connect(callback)
##
##	# Use button.project() to find out what is currently selected.
##	project = button.project()
##
##	mainWidget.show()
##	app.exec_()