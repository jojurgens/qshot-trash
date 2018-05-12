# -*- coding: utf-8-*-

import sys
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.icons2 as qicons2
import qshot.qt.qthelpers as qth
import qshot.loggers as loggers
import qshot.config as CONFIG
import qshot.config as qshconfig
import qshot.config_tasks as config_tasks
_LOGNAME = loggers.get_logname(__file__)

class EntityMenu(QtGui.QMenu): # used in 2.6
	signal_entitymenu_changed = QtCore.pyqtSignal(object)
	signal_entitymenu_saved = QtCore.pyqtSignal(object)
	_log = loggers.register_logger(_LOGNAME+'.EntityMenu')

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
				#if qshot.USERNAME in ('jo','joju'):
				#	raise Exception('sdkjskdjskjdsj')
				pass
			else:
				ac.setChecked(ac.ENTITY['id'] == entity['id'])


	def _on_changed(self, entity):
		self._refresh_check_state(entity)
		self.signal_entitymenu_changed.emit(entity)



class EntityCombo(QtGui.QComboBox): # used in 2.6
	signal_combo_changed = QtCore.pyqtSignal(object)
	widgetBecameVisible = QtCore.Signal()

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
			self.signal_combo_changed.emit('')
			self.setToolTip('')
			self.setStatusTip('')
			return
		elif self.first_empty:
			idx -= 1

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
		raise ValueError(value)

class NoteStepCombo(EntityCombo):
	def populate(self, context):
		"""
		Populate the StepCombo (the one in the CreateNote form, not EditNote) with
		the steps for current entity. Entity steps are project dependent, so the
		combo will show different steps depending on entity type and project.
		"""
		ctx = context
		if not ctx.entity:
			self.clear()
			return
		link_type = ctx.get_link_type()

		steps = config_tasks.get_steps3(ctx.get_link_type(), ctx.projectname)
		#self._log.important('fillStepCombo: %s' % ','.join([x.code for x in steps]))

		self.add_items(steps, display_key='name', first_empty=True)

		if ctx.entity_type in ('Assetfile', 'Version', 'Task'):
			step = ctx.entity['step']
			if step:
				self.set_value(step)



class EntityCombo2(EntityCombo): # used in 2.6

	def __init__(self, parent=None, data=None, display_key='name', first_empty=True):  # used in 2.6
		QtGui.QComboBox.__init__(self, parent)
		self.DICT = self.__dict__

		self.data = data
		self.first_empty = first_empty

		self.currentIndexChanged.connect(self.on_changed)
		if data:
			self.add_items(data, display_key, first_empty)



class ArtistCombo(EntityCombo2): # used in 2.6
	def __init__(self, parent=None, data=None, display_key='shortname', first_empty=True):
		super(ArtistCombo, self).__init__(parent, data, display_key, first_empty)


class StepCombo(QtGui.QComboBox): # used in 2.6
	changed = QtCore.pyqtSignal(QtCore.QString)
	tip = 'Select pipeline step to use for image sequence paths and Rv playback'
	__debug = loggers.register_logger(_LOGNAME+'.StepCombo').debug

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

		for i, step in enumerate(steps):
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


class FlatHoverButt(QtGui.QPushButton): # used in 2.6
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


class DropThumbnail(QtGui.QPushButton): # used in 2.6
	signal_receivedDrop = QtCore.pyqtSignal(list)
	__debug = loggers.register_logger(_LOGNAME+'.DropThumbnail').debug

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


class ProjectMenu_SeqList(QtGui.QWidget):
	projectSelected = QtCore.Signal(object)
	sequenceSelected = QtCore.Signal(list)

	def __init__(self, parent, project='', sequence='', lazy=False):
		assert parent is not None
		super(ProjectMenu_SeqList, self).__init__(parent)
		self.setObjectName('ProjectMenu_SeqList')
		if not lazy:
			self.build(project)

	def build(self, project):
		lay = QtGui.QVBoxLayout(self)

		import qshot.gui.widgets.projectmenu as prjmenu
		import qshot.gui.pages.sidebar_seqlist as seqlist
		reload(prjmenu)
		reload(seqlist)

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
		self.setCursor(Qt.BusyCursor)
		QtGui.QApplication.processEvents()
		self.projectButton.setProject(project, blockSignals=True)
		self.seqlist.config_page = {'page_type': 'Sequence',
		                            'project': project,
		                            'projectname': project['code']}
		self.seqlist.load()
		self.setCursor(Qt.ArrowCursor)
		self.setEnabled(True)


if __name__=='__main__':
	import qshot.qt.darkscheme as ds
	app = QtGui.QApplication([])
	from qshot.config import default_projects as _default_projects
	widgets = []
	#for i in range(10):
	widget = ProjectMenu_SeqList(None)
	widget.setProject(_default_projects['elias'])
	ds.applyScheme(widget)
	widget.show()
	widgets.append(widget)
	app.exec_()


##def _demo():
##	app = QtGui.QApplication([])
##	mainWidget = QtGui.QWidget()
##	layout = QtGui.QVBoxLayout(mainWidget)
##	#button = ProjectMenuButton(mainWidget)
##	layout.addWidget(button)
##	label = QtGui.QLabel('knerten_01 preselected')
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


if __name__=='__main__':
	_demo()