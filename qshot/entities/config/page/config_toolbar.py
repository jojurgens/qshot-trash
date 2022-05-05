import qshot
from qshot.entities.shot.page.shot_toolbar import *
from qshot.qt.widgets.lineEdit2 import FunkyLineEdit
import qshot.qgrid.menus as qgrid_menus
import qshot.qgrid.toolbar as qgrid_toolbar

class ToolBar(ToolBar):
	page_type = 'Config'
	_log = loggers.getLogger(__name__+'.ToolBar')

	filters_changed = QtCore.Signal(dict)

	def _addToolBarItems(self):
		lay = self.mainLayout
		self._add_create_button(force=True)
		self.add_spacer(20,1,False)

		lay.addWidget(QtGui.QLabel('   Search: '))

		self.searchLine = FunkyLineEdit(self)
		#self.searchLine.setDelay(0.1)
		self.searchLine.setPlaceholderText('')
		self.searchLine.setMaximumWidth(220)
		self.searchLine.funkyTextEditDone.connect(self._emitChanged)
		lay.addWidget(self.searchLine)

		lay.addWidget(QtGui.QLabel('  '))

		self.searchColumnsCombo = QtGui.QComboBox()
		self.searchColumnsCombo.setToolTip('Select which columns to search in')
		self.searchColumnsCombo.setStatusTip('Select which columns to search in')
		for x in ('All', 'Project', 'Category','Code', 'Description'):
			self.searchColumnsCombo.addItem(x)
		lay.addWidget(self.searchColumnsCombo)
		self.searchColumnsCombo.currentIndexChanged.connect(self._emitChanged)

	def add_last(self):
		pass

	def add_view_buttons(self):
		super(ToolBar, self).add_view_buttons()
		from qshot.lib.debug import build_reload_button
		butt = build_reload_button(self)
		self.addWidget(butt)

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
