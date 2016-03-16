import qshot
from qshot.entities.shot.page.shot_toolbar import *
from qshot.qt.widgets.lineEdit import ClearableLineEdit
if qshot.QGRID1:
	import qshot.qgrid.menus as qgrid_menus
else:
	import qshot.qgrid2.menus as qgrid_menus
_LOGNAME = get_logname(__file__)

class ToolBar(ToolBar):
	page_type = 'Config'
	filters_changed = QtCore.Signal(dict)

	__debug = register_logger(_LOGNAME+'.ToolBar').debug
	__signal = register_logger(_LOGNAME+'.ToolBar.signals').warn

	def __init__(self, parent, MEGA=None, **kwargs): # 2.6
		self.APP = qshot._get_app_from_parent(parent)
		assert self.APP is MEGA
		super(ToolBar, self).__init__(parent, **kwargs)

	def add_items(self):
		lay = self.mainLayout
		self._add_create_button(force=True, blue=True)
		self.add_spacer(20,1,False)

		lay.addWidget(QtGui.QLabel('   Search: '))

		self.searchLine = ClearableLineEdit()
		self.searchLine.setDelay(0.1)
		self.searchLine.setPlaceholderText('')
		self.searchLine.setMaximumWidth(220)
		self.searchLine.textEditedDelayed.connect(self._emitChanged)
		lay.addWidget(self.searchLine)

		lay.addWidget(QtGui.QLabel('  '))

		self.searchColumnsCombo = QtGui.QComboBox()
		self.searchColumnsCombo.setToolTip('Select which columns to search in')
		self.searchColumnsCombo.setStatusTip('Select which columns to search in')
		for x in ('All', 'Project', 'Category','Code', 'Description'):
			self.searchColumnsCombo.addItem(x)
		lay.addWidget(self.searchColumnsCombo)
		self.searchColumnsCombo.currentIndexChanged.connect(self._emitChanged)

##		self.cb_all       = QtGui.QRadioButton('All ')
##		self.cb_ok        = QtGui.QRadioButton('Ok ')
##		self.cb_errors    = QtGui.QRadioButton('Errors ')
##		self.cb_not_fin   = QtGui.QRadioButton('Not Final ')
##		self.cb_all.setChecked(True)
##		#self.cb_head_tail = QtGui.QCheckBox('Head/Tail ')
##
##		for cb in (self.cb_all, self.cb_ok, self.cb_errors, self.cb_not_fin):#, self.cb_head_tail):
##			lay.addWidget(cb)
##			#cb.setChecked(True)
##			cb.setFocusPolicy(Qt.NoFocus)
##			cb.clicked.connect(self._emitChanged)

		def tryToGetMultiGroupingToWork(button, level, code):
			button.setText('%s: %s' % (level+1, code))
			self.view_controller.setMultiGrouping(level, code)
		#columns = config_columns.ColumnConfig()
		self.groupingButtons = []
		for i in range(3):
			groupButt = QtGui.QPushButton('Group %i' % (i+1))
			menu = qgrid_menus.GroupingMenu(self, self.APP, self.view_controller.COLUMNS,
			                                view = self.view_controller.viewManager.gridView)
			menu.sig_setGrouping.connect(
			    lambda col, b=groupButt, level=i: tryToGetMultiGroupingToWork(b, level, col))
			groupButt.setMenu(menu)
			self.addWidget(groupButt)
			self.groupingButtons.append(groupButt)

		import qshot.qt.qtwidgets as qtwidgets
		def clearPriority():
			self.view_controller.setGroupingNEW('turnOffMotherFucker')
			for i,w in enumerate(self.groupingButtons):
				w.setText('Group %i' % (i+1))

		removeGrouping = \
		    qtwidgets.FlatHoverButt2(self, text='x',
		                             parentLayout = self,
		                             fixedSize = (20,20),
		                             clicked=clearPriority)
		self.add_spacer(1,1,True)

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
