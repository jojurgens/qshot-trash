from qshot.entities.shot.page.shot_toolbar import *
import qshot.qt.qtwidgets as qtw
import qshot.lib.debug
import qshot.loggers2 as loggers
import qshot.gui.misc
import qshot.gui.widgets.statusCombo

class ToolBarBase(object):
	_debug = loggers.getLogger(__name__+'.ToolBar').debug

	def _addToolBarItems(self):
		lay = self.mainLayout
		lay.setContentsMargins(0,0,0,0)
##		if qshot.DEV:
##			self.searchLine = ClearableLineEdit(self)
##			self.searchLine.setDelay(0.1)
##			self.searchLine.setPlaceholderText('')
##			self.searchLine.setMaximumWidth(220)
##			self.searchLine.textEditedDelayed.connect(self._textSearchChanged)
##			lay.addWidget(self.searchLine)

		lay.addWidget(QtGui.QLabel('  Step: '))
		self.stepCombo = qshot.gui.widgets.statusCombo.StepCombo(self)
		lay.addWidget(self.stepCombo)
		self.stepCombo.view().setMinimumWidth(65)
		self.stepCombo.checkStateChanged.connect(lambda x: self.filtersChanged.emit({}))

		self.hideMissing = QtGui.QCheckBox('Hide Missing',self)
		self.hideMissing.clicked.connect(lambda: self.filtersChanged.emit({})) # PySide OK
		lay.addWidget(QtGui.QLabel(' '))
		lay.addWidget(self.hideMissing)

		self.hideUnpublished = QtGui.QCheckBox('Hide Unpublished',self)
		self.hideUnpublished.clicked.connect(lambda: self.filtersChanged.emit({})) # PySide OK
		lay.addWidget(QtGui.QLabel(' '))
		lay.addWidget(self.hideUnpublished)

##		lay.addWidget(QtGui.QLabel('  Show: '))
##		self.showCombo = QtGui.QComboBox(self)
##		for code, label in (['latest_workFiles', 'Assets with no files' ],
##	                        ['all_workFiles',    'Only assets with Dev files'],
##	                        ['all_releases',     'Only published assets with publisheded ub File Only'],):
##			self.showCombo.addItem(label)
##		lay.addWidget(self.showCombo)
##			self.combo.currentIndexChanged.connect(lambda *x: self.filtersChanged.emit({}))
##			self.combo.hide()

		if qshot.DEV:
			self.reloadButton = qshot.lib.debug.build_reload_button(self)
			lay.addWidget(self.reloadButton)

			self.wingButton = qshot.lib.debug.build_wing_button(self)
			lay.addWidget(self.wingButton)

			self.restartButton = qtw.PushButton(self, '',
			                                    qicons.actions.undo_grey_16.QIcon,
			                                    flat=True, fixedSize=(20,20),
			                                    parentLayout=lay,
			                                    clicked=lambda: self.signal_command2.emit('restart'))

			self.debugButton =  qtw.PushButton(self, '',
				                               qicons.icons.firebug_16.QIcon,
				                               flat=True, fixedSize=(20,20),
				                               parentLayout=lay)

	def getFilters(self):
		ff = {
		    'exists': self.hideMissing.isChecked(),
		    'published': self.hideUnpublished.isChecked()
		}
		step = self.stepCombo.currentText()
		if step :
			ff['step'] = step.split(' ')
		return ff


	##def _textSearchChanged(self, *x):
	##	text = self.searchLine.text()
	##	columns = self.searchColumnsCombo.currentText().lower()
	##	if columns == 'all':
	##		columns = None
	##	if columns=='project':
	##		columns = 'projectname'
	##	filters = {'column': None, 'text': None}
	##	if text:
	##		filters = {
	##		    'column':  columns,
	##		    'text':     self.searchLine.text()
	##	}
	##	self.filtersChanged.emit(filters)

class ToolBar(ToolBarBase, ToolBar):
	page_type = 'Config'
	filtersChanged = QtCore.Signal(dict)

	def _addToolBarItemsFirst(self):
		pass

class GroupedViewToolBar(ToolBarBase, QtGui.QToolBar):
	filtersChanged = QtCore.Signal(dict)

	def __init__(self, parent):
		super(GroupedViewToolBar, self).__init__(parent)
		self.mainLayout = self
		self.setContentsMargins(0,0,0,0)
		self._addToolBarItems()

		from qshot.qt.widgets.busySpinner import Busy_Indicator_Widget
		self._busySpinnner = Busy_Indicator_Widget(self)
		#self._busySpinnner.hide()
		self.mainLayout.addWidget(self._busySpinnner)


##class StepCombo(IconCheckBoxCombo):
##	def populate(self, entity_type, project, playableOnly=True):
##		import qshot.config.tasks as config_tasks
##		steps = config_tasks.get_steps(entity_type, project, playable=playableOnly)
##		self._addCheckableComboItems(steps)
##		self.lineEdit().values = steps
##	_populateStepCombo = populate
##
##class StepCombo(QtGui.QComboBox):
##	def showEvent(self, event):
##		super(StepCombo, self).showEvent(event)


##		for step in ['','model','look','shapes','rig','fur','setdress']: # projectsteps
##			self.stepCombo.addItem(step)