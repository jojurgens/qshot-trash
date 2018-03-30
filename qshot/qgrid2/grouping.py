import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qtwidgets2 as qtw2
import menus as qgrid_menus


class Grouping2018(object):
	def __init__(self, grid):
		self.grid = grid

	def setGrouping2018(self, grouping2017, caller=''):
		if grouping2017 is False:
			self.grouping2017 = None
			return
		if isinstance(grouping2017, basestring):
			grouping2017 = _makeGroupingConfig(self, grouping2017)
			if caller not in ('gridView.signal','toolbar.menu.sig_setGrouping', 'setTaskGrouping'):
				warnings.warn('_setGrouping2017 - Unknown calller %s' % caller)
		elif isinstance(grouping2017, dict):
			raise TypeError('grouping2017')

		groupCol = grouping2017[0]['column']
		if not grouping2017:
			self.grouping2017 = None
		elif groupCol not in self.grid.COLUMNS:
			if groupCol.startswith('task:') and '/' in groupCol:
				if groupCol.split('/')[0] not in self.grid.COLUMNS:
					warnings.warn("Trying to group by none existing key: '%s'" % grouping2017[0]['column'])
					grouping2017 = None
					self.grouping2017 = grouping2017
				else:
					self.grouping2017 = grouping2017
			else:
				# Stupid bugfix which should be fixed upstairs:
				# Group column does not exist. This usually happens when a column has
				# been removed from the columnCOnfig, but it is specified as group column
				# in saved settings. Just cancel grouping and move on.
				warnings.warn("Trying to group by none existing key: '%s'" % grouping2017[0]['column'])
				grouping2017 = None
				self.grouping2017 = grouping2017
		else:
			self.grouping2017 = grouping2017
		return self.grouping2017


	def clearGrouping(self):
		self.grouping2017 = None


	def setAutoCollapseGroups(self, state=None):
		"""Sets auto collapse, or toggles existing value if `state` is None"""
		# Cheap fix, should be implemented through signals on the controller/view
		if state is None:
			state = not self.autoCollapseGroups
		self.autoCollapseGroups = state
		if self.autoCollapseGroups:
			self.grid.VIEW.collapseAll()

SAVE = False

def CONTROLLER_setGrouping2018(self, grouping2017, caller):
	if hasattr(self.MODEL, 'GROUPING_2015'):
		qshot.RAISE_HELL('self.MODEL.GROUPING_2015')

	if grouping2017 == [{'column': u'false', 'groupSort': [], 'rowSort': []}]:
		# some bug with preference saving
		qshot.RAISE_HELL('Saved grouping has wrongness in it')
		return

	if not self.gridView:
		# This may be called by viewManager while gui is being built, at which point
		# view doesnt exist yet
		return
	if self.viewManager.currentViewType in ('cardView', 'boxView'):
		return

	if grouping2017 == 'turnOffMotherFucker':
		if SAVE:
			self.savedSettings._setGrouping2017(False)
		self.MODEL.setGrouping(None)
		self.gridView.setGroupingOff2(secretArgument=2383823)
		self.updateView(self.sourceData(), emit_layout_changed=False)

	elif grouping2017:
		grouping2017 = self.grouping2018.setGrouping2018(grouping2017, caller)
		self.savedSettings.grouping2017 = grouping2017
		if grouping2017:
			self.MODEL.setGrouping(grouping2017, caller='')
			self.gridView.setGrouping(grouping2017, secretArgument=2383823)
			if SAVE and self.savedSettings.autoCollapseGroups:
				self.gridView.collapseAll()



class __CONTROLLER_deprecated:

	def __setGrouping____deprecated(self, grouping=None, caller=''):
		self.__debug(str(grouping))
		caller += 'Ctr.setGroupingNEW > '

		if not hasattr(self, 'gridView'):
			# 2014-08-16 grouping: This may be called by viewManager during build,
			# at which point view doesnt exist yet
			return
		if hasattr(self, 'viewManager'):
			if self.viewManager.currentViewType in ('cardView', 'boxView'):
				raise Exception('booga booger')

		if grouping == 'turnOffMotherFucker':
			self.gridConfig['grouping2'] = None
			self.savedSettings['grouping2'] = None
			self._grouping = None
			self.model().setGrouping(None)
			self.gridView.setGroupingOff2(secretArgument=2383823)
			self.updateView(self.sourceData(), emit_layout_changed=False)
			return

		sourcedata = self.sourceData()
		if sourcedata:
			# todo:
			{u'column': 'type',
			 'sortGroups': 'anotherType',
			 'sortGroupsDirection': 'asc',
			 'sortRows': 'thirdType',
			 'sortRowsDirection': 'desc'}

			# Apply multi grouping preset hack for testing
##			etype = sourcedata[0]['entity_type']
##			if etype=='Asset': # HACK multi grouping of shit
##				grouping = [{u'column': 'type'},
##					                  {u'column': 'subtype'}]
##			elif etype == 'Project':
##				grouping = [{u'column': 'project_type'},
##				                      {u'column': 'technique'},
##				                      {u'column': 'status'}]
##			elif etype=='Shot':
##				grouping = [{'column': u'seqname'},
##				                      {'column': u'task:comp/status'},
##				                      {'column': u'task:comp/artist'}]
##			elif etype=='Version':
##				grouping = [{'column': u'shotname'},
##				                      {'column': u'step'},
##				                      {'column': u'layer'}]
##			elif etype == 'Drit':
##				grouping = [{u'column': 'type'},
##				                      {u'column': 'artist',   'sort': 'asc'},
##				                      {u'column': 'status',   'sort': 'asc'}]
##			elif etype == 'Take':
##				grouping = [{u'column': 'Shot>seqname'},
##				                      {u'column': 'animator'},
##				                      {u'column': 'layer'}]
##			elif isinstance(grouping, basestring):
			grouping = self._groupingConfig(grouping)


		self.model().setGrouping(grouping, caller='')
		self.gridView.setGrouping(grouping, secretArgument=2383823)
		self.gridConfig['grouping2'] = grouping
		self._grouping = grouping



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