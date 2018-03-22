from qshot.entities.shot.page.shot_toolbar import *
from qshot.qt.widgets.lineEdit import ClearableLineEdit
import qshot.qt.qtwidgets as qtw
import qshot.lib.debug
import qshot.gui.misc
_LOGNAME = get_logname(__file__)

class ToolBar(ToolBar):
	"""This is NOT the main toolbar that has the Create, Open, Reference etc
	buttons. This one has debug buttons, and will have combo for setting work
	context"""
	page_type = 'Config'
	filters_changed = QtCore.Signal(dict)

	__debug = register_logger(_LOGNAME+'.ToolBar').debug

	def add_items(self):
		lay = self.mainLayout
		lay.setContentsMargins(0,0,0,0)
##		if 'qshot-dev' in __file__:
##			self.searchLine = ClearableLineEdit(self)
##			self.searchLine.setDelay(0.1)
##			self.searchLine.setPlaceholderText('')
##			self.searchLine.setMaximumWidth(220)
##			self.searchLine.textEditedDelayed.connect(self._emitChanged)
##			lay.addWidget(self.searchLine)

		lay.addWidget(QtGui.QLabel('  Step: '))
		self.stepCombo = QtGui.QComboBox(self)
		lay.addWidget(self.stepCombo)
		for step in ['','model','look','shapes','rig','fur','setdress']: # projectsteps
			self.stepCombo.addItem(step)
		self.stepCombo.currentIndexChanged.connect(lambda *x: self.filters_changed.emit({}))

		self.hideMissing = QtGui.QCheckBox('Hide Missing',self)
		self.hideMissing.clicked.connect(lambda *x: self.filters_changed.emit({}))
		lay.addWidget(QtGui.QLabel(' '))
		lay.addWidget(self.hideMissing)

		self.hideUnpublished = QtGui.QCheckBox('Hide Unpublished',self)
		self.hideUnpublished.clicked.connect(lambda *x: self.filters_changed.emit({}))
		lay.addWidget(QtGui.QLabel(' '))
		lay.addWidget(self.hideUnpublished)

##		lay.addWidget(QtGui.QLabel('  Show: '))
##		self.showCombo = QtGui.QComboBox(self)
##		for code, label in (['latest_workFiles', 'Assets with no files' ],
##	                        ['all_workFiles',    'Only assets with Dev files'],
##	                        ['all_releases',     'Only published assets with publisheded ub File Only'],):
##			self.showCombo.addItem(label)
##		lay.addWidget(self.showCombo)
##			self.combo.currentIndexChanged.connect(lambda *x: self.filters_changed.emit({}))
##			self.combo.hide()

		if 'qshot-dev2' in __file__:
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

##	def add_view_buttons(self):
##		super(ToolBar, self).add_view_buttons()
##
##		from qshot.qt.widgets.busySpinner import Busy_Indicator_Widget
##		self._busySpinnner = Busy_Indicator_Widget(self)
##		#self._busySpinnner.hide()
##		self.mainLayout.addWidget(self._busySpinnner)

	def saveSnapshot(self):
		import qshot.apps.published.actions as ac

		def dialogCallback(files):
			print files[-1]

		ac.showSnapshotDialog(self, "", dialogCallback)


	def add_items_first(self):
		pass

	def add_last(self):
		pass


	def getFilters(self):
		ff = {
		    'exists': self.hideMissing.isChecked(),
		    'published': self.hideUnpublished.isChecked()
		}
		step = self.stepCombo.currentText()
		if step:
			ff['step'] = step
		return ff


	def _emitChanged(self, *x):
		text = self.searchLine.text()
		columns = self.searchColumnsCombo.currentText().lower()
		if columns == 'all':
			columns = None
		if columns=='project':
			columns = 'projectname'
		filters = {'column': None, 'text': None}
		if text:
			filters = {
			    'column':  columns,
			    'text':     self.searchLine.text()
		}
		self.filters_changed.emit(filters)
