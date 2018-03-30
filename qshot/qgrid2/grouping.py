import qshot
from qshot.qt import QtGui, QtCore, Qt

import qshot.icons2 as qicons
import qshot.qt.qtwidgets2 as qtw2
import menus as qgrid_menus
class GroupingRow(QtGui.QWidget):
	menuChanged = QtCore.Signal(str)

	def __init__(self, parent, app, grid):
		super(GroupingRow, self).__init__(parent)
		self.app = qshot.connect_app2018(self, app)
		self.grid = grid
		self.build()

	def build(self):
		with qtw2.HBoxLayout(self, spacing=1, contentsMargins=(0,0,0,0)) as self.mainLayout:
			self.setLayout(self.mainLayout)
			self.menu = qgrid_menus.GroupingMenu(self, self.app, self.grid.COLUMNS,
				                            view = self.grid.viewManager.gridView)
			self.menuButton = qtw2.PushButton(self, fixedSize=(100,25),
				                              menu = self.menu)
	##		self.menuButton.setMenu(self.menu)
			self.downButton = qtw2.PushButton(self, fixedSize=(20,25),
				                              icon=qicons.arrow.thin_down_8)
			self.upButton = qtw2.PushButton(self, fixedSize=(20,25),
				                            icon=qicons.arrow.thin_up_8)
			self.removeButton = qtw2.PushButton(self, fixedSize=(15,25),
			                                    flat=True,
			                                    icon=qicons.actions.clear_small)
			self.menu.sig_setGrouping.connect(self.menuChanged)
			#    lambda col, b=groupButt, level=i: tryToGetMultiGroupingToWork(b, level, col))

		self

class GroupingControl(QtGui.QWidget):
	def __init__(self, parent, app, grid):
		super(GroupingControl, self).__init__(parent)
		self.app = qshot.connect_app2018(self, app)
		self.grid = grid
		self.rows = []
		self.build()

	def build(self):
		with qtw2.VBoxLayout(self) as self.mainLayout:
			self.setLayout(self.mainLayout)

			for i in range(3):
				row = GroupingRow(self, self.app, self.grid)
				row.setFixedHeight(30)
				self.mainLayout.addWidget(row) #
				self.rows.append(row)
				row.menuChanged.connect(
				    lambda colname, level=i: self.setGrouping(level, colname))

			self.clearButton = qtw2.PushButton(self, 'Clear Grouping',
			                                   clicked = self.clearGrouping,
			                                   parentLayout=self.mainLayout)

			from qshot.lib.debug import build_reload_button, build_wing_button
			with qtw2.HBoxLayout() as self.buttonLayout:
				self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
				                                           QtGui.QSizePolicy.Fixed))
				self.setMaximumWidth(190)
				build_reload_button(self, self.buttonLayout)
				build_wing_button(self, self.buttonLayout)

		self.mainLayout.addItem(
	        QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Fixed,
	                          QtGui.QSizePolicy.Expanding))
		self

	def setGrouping(self, level, colname):
		#button.setText('%s: %s' % (level+1, code))
		self.grid._setMultiGrouping(level, colname)

	def clearGrouping(self):
		grid.setGroupingNEW('turnOffMotherFucker')
##		for i,w in enumerate(toolbar.groupingButtons):
##			w.setText('Group %i' % (i+1))


def _advancedGroupingButtons(toolbar, app, grid, parentLayout=None):
	import menus as qgrid_menus
	if parentLayout is None:
		parentLayout = toolbar

	#columns = config_columns.ColumnConfig()
	toolbar.groupingButtons = []
	for i in range(3):
		groupButt = QtGui.QPushButton('Group %i' % (i+1))
		menu = qgrid_menus.GroupingMenu(toolbar, app, grid.COLUMNS,
	                                    view = grid.viewManager.gridView)
		groupButt.setMenu(menu)
		toolbar.groupingButtons.append(groupButt)
		parentLayout.addWidget(groupButt)

	import qshot.qt.qtwidgets as qtwidgets
	def clearPriority():
		grid.setGroupingNEW('turnOffMotherFucker')
		for i,w in enumerate(toolbar.groupingButtons):
			w.setText('Group %i' % (i+1))

	removeGrouping = \
            qtwidgets.FlatHoverButt2(toolbar, text='x',
                                     parentLayout = parentLayout,
                                     fixedSize = (20,20),
                                     clicked=clearPriority)