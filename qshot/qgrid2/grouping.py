__all__ = ['Grouping2018']

from warnings import warn
import qshot
from qshot.qt import QtGui, QtCore, Qt
import qshot.icons2 as qicons
import qshot.qt.qtwidgets2 as qtw2
import menus as qgrid_menus


class Grouping2018(object):
	#sig_changeGrouping = QtCore.Signal(object)
	def __init__(self, grid):
		self._grid = grid
		self._savedSettings = grid.savedSettings
		self.groupConf18 = self._savedSettings.grouping2018
		self._dialog = None

# trash from GridPreferences
##		self.appliedDefaultGrouping = 0
##		self.sort2016 = sort2016
##		self.grouping2016 = grouping2016
##		self.defaultGrouping = defaultGrouping
##		self.defaultSorting = defaultSorting

##		if not self.grouping2016 \
##		   and self.defaultGrouping\
##		   and not self.appliedDefaultGrouping:
##			self.grouping2016 = self.defaultGrouping
##		self.appliedDefaultGrouping = 1
##
##		if self.grouping2016 \
##		   and isinstance(self.grouping2016, basestring):
##			self.grouping2016 = [{'column': self.grouping2016,
##				                  'sortGroups': [['x','asc']],
##				                  'sortRows': [['x','asc'], ['y','desc']]}]
##
##		if not self.sort2016 \
##		   and self.defaultSorting\
##		   and not self.appliedDefaultGrouping:
##			self.sort2016 = self.defaultSorting
##
##		if self.sort2016 \
##		   and isinstance(self.sort2016, basestring):
##			self.sort2016 = [{'direction': 0,
##			                  'name': self.sort2016}]
##
##		#self._log('Read settings in %s seconds' % round(time.time()-tm, 3))

	def setGrouping2018(self, groupConf18, caller=''):
		# FIXME: Seems this is getting called more than once during startup
		if groupConf18 == [{'column': u'false', 'groupSort': [], 'rowSort': []}]:
			# some bug with preference saving
			qshot.RAISE_HELL('Saved grouping has wrongness in it')
			return

		if caller not in ('gridView.signal','toolbar.menu.sig_setGrouping', 'setTaskGrouping'):
			warn('_setgroupConf18 - Unknown calller %s' % caller)

##		if groupConf18 is False:
##			qshot.RAISE_HELL('Pass None to clear grouping')
##			self.groupConf18 = 'turnOffMotherFucker'
		if groupConf18 in (None, False, '', [],{},[{}],'turnOffMotherFucker'):
			raise qshot.ArgumentError('group what?')
			return

		groupConf18 = self._validateAndClean(groupConf18)

		# Check that column exists and deal with task columns and so on
		##if colName not in self._grid.COLUMNS:
		##	if colName.startswith('task:') and '/' in colName:
		##		if colName.split('/')[0] not in self._grid.COLUMNS:
		##			warn("Trying to group by none existing key: '%s'" % groupConf18[0]['column'])
		##			groupConf18 = None
		##			self.groupConf18 = groupConf18
		##		else:
		##			self.groupConf18 = groupConf18
		##	else:
		##		# Stupid bugfix which should be fixed upstairs:
		##		# Group column does not exist. This usually happens when a column has
		##		# been removed from the columnCOnfig, but it is specified as group column
		##		# in saved settings. Just cancel grouping and move on.
		##		warn("Trying to group by none existing key: '%s'" % groupConf18[0]['column'])
		##		groupConf18 = None
		##		self.groupConf18 = groupConf18
		##else:
		##	self.groupConf18 = groupConf18
		##return self.groupConf18
		self.groupConf18 = groupConf18
		self._doSetGrouping(groupConf18)

	def _validateAndClean(self, groupConf18):
		if isinstance(groupConf18, dict):
			groupConf18 = [groupConf18]
		if isinstance(groupConf18, basestring):
			groupConf18 = 	[{'column': groupConf18, 'groupSort': [], 'rowSort': []}]
		elif isinstance(groupConf18, (list, tuple)):
			confClean = []
			for c in groupConf18:
				if isinstance(c, basestring):
					confClean.append({'column': c, 'groupSort': [],
				                       'rowSort': [], 'collapse': False})
				elif isinstance(c, dict):
					assert 'column' in c, KeyError(c)
					# temp bug fix 2018-04-02
					if isinstance(c['column'], dict):
						c['column'] = c['column']['column']
					c.setdefault('groupSort', [])
					c.setdefault('rowSort', [])
					c.setdefault('collapse', False)
					assert len(c) == 4
					confClean.append(c)
				else:
					raise TypeError('groupConf18 must be list of dicts')
			groupConf18 = confClean
		else:
			raise TypeError('groupConf18 must be list of dicts')
		if len(groupConf18)>3:
			groupConf18 = groupConf18[:2]
		return groupConf18

	def _doSetGrouping(self, groupConf18):
		# This belongs on Controller, but keeping it here for a while
		if self._savedSettings.grouping2018 != groupConf18:
			self._savedSettings.grouping2018 = groupConf18
		if groupConf18 is None:
			self._grid.MODEL.setGrouping(None)
			self._grid.gridView.setGroupingOff2(secretArgument=2383823)
			self._grid.updateView(self._grid.sourceData(), emit_layout_changed=False)
		else:
			self._grid.MODEL.setGrouping(groupConf18, caller='')
			self._grid.gridView.setGrouping(groupConf18, secretArgument=2383823)
			if self._savedSettings.autoCollapseGroups:
				self._grid.gridView.collapseAll()

	def clearGrouping(self):
		self.groupConf18 = None
		self._doSetGrouping(None)

	def setAutoCollapseGroups(self, state=None):
		"""Sets auto collapse, or toggles existing value if `state` is None"""
		# Cheap fix, should be implemented through signals on the controller/view
		if state is None:
			state = not self.autoCollapseGroups
		self.autoCollapseGroups = state
		if self.autoCollapseGroups:
			self._grid.VIEW.collapseAll()

	def showAdvancedGroupingDialog(self):
		self._dialog = GroupingDialog(self._grid.gridView,
		                              self._grid.appGrid, self._grid)
		self._dialog.mainWidget.groupingChanged(self.groupConf18)
		self._dialog.setWindowIcon(qicons.view.grouping.QIcon)
		self._dialog.setWindowTitle('Grouping')
		self._dialog.show()
_SAVE = False

def CONTROLLER_setGrouping2018(self, grouping2017, caller):

	if hasattr(self.MODEL, 'GROUPING_2015'):
		qshot.RAISE_HELL('self.MODEL.GROUPING_2015')

	if not self.gridView:
		# This may be called by viewManager while gui is being built, at which point
		# view doesnt exist yet
		return
	if self.viewManager.currentViewType in ('cardView', 'boxView'):
		return

	elif grouping2017:
		grouping2017 = self.grouping2018.setGrouping2018(grouping2017, caller)
		if grouping2017:
			self.MODEL.setGrouping(grouping2017, caller='')
			self.gridView.setGrouping(grouping2017, secretArgument=2383823)
			if _SAVE and self._savedSettings.autoCollapseGroups:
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
			self._savedSettings['grouping2'] = None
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
	removeGroup = QtCore.Signal()

	def __init__(self, parent, app, grid):
		super(GroupingRow, self).__init__(parent)
		self.app18 = qshot.connect_app2018(self, app)
		self._grid = grid
		self.build()

	def build(self):
		with qtw2.HBoxLayout(self, spacing=1, contentsMargins=(0,0,0,0)) as self.mainLayout:
			self.setLayout(self.mainLayout)
			self.menu = qgrid_menus.GroupingMenu(self, self.app18, self._grid.COLUMNS,
				                            view = self._grid.viewManager.gridView)
			self.menuButton = qtw2.PushButton(self, fixedSize=(100,25),
				                              menu = self.menu)
			# Sorting buttons
			self.downButton = qtw2.PushButton(self, fixedSize=(20,25),
				                              icon=qicons.arrow.thin_down_8)
			self.upButton = qtw2.PushButton(self, fixedSize=(20,25),
				                            icon=qicons.arrow.thin_up_8)
			self.downButton.hide()
			self.upButton.hide()

			# Clear button
			self.removeButton = qtw2.PushButton(self, fixedSize=(15,25),
			                                    flat=True, icon=qicons.actions.clear_small,
			                                    clicked = lambda: self.removeGroup.emit())
			self.menu.sig_setGrouping.connect(self.menuChanged)
			#    lambda col, b=groupButt, level=i: tryToGetMultiGroupingToWork(b, level, col))

class GroupingControl(QtGui.QWidget):
	def __init__(self, parent, app, grid, showDebugButtons=False):
		super(GroupingControl, self).__init__(parent)
		#tGui.setObjectName2018(objectName2018)
		self.app18 = qshot.connect_app2018(self, app)
		isinstance(self.app18, qshot.core.Application)
		self._grid = grid
		grid.signal_groupingChanged.connect(self.groupingChanged)
		self.rows = []
		self.build(showDebugButtons)

	def build(self, showDebugButtons=False):
		with qtw2.VBoxLayout(self) as self.mainLayout:
			self.setLayout(self.mainLayout)

			for i in range(3):
				row = GroupingRow(self, self.app18, self._grid)
				row.setFixedHeight(30)
				self.mainLayout.addWidget(row) #
				self.rows.append(row)

				row.menuChanged.connect(
				    lambda colname, level=i: self.setGrouping(level, colname))
				row.removeGroup.connect(
				    lambda level=i: self.removeGroup(level))

			self.clearButton = qtw2.PushButton(self, 'Clear Grouping',
			                                   clicked = self.clearGrouping,
			                                   parentLayout=self.mainLayout)

			if showDebugButtons:
				from qshot.lib.debug import build_reload_button, build_wing_button
				with qtw2.HBoxLayout() as self.buttonLayout:
					self.buttonLayout.addItem(QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Expanding,
						                                       QtGui.QSizePolicy.Fixed))
					self.setMaximumWidth(190)

					qtw2.PushButton(self, flat = True,
						            fixedSize = (18, 18),
						            icon = qicons.actions.duplicate_window.getQIcon(),
						            clicked = self._startNew)

					qtw2.PushButton(self, fixedSize=(20,29), flat = True,
						            icon = qicons.actions.save_grey,
						            clicked = self.app18.preferences2018.save)
					qtw2.PushButton(self, fixedSize=(20,29), flat = True,
						            icon = qicons.actions.undo_grey_16,
						            clicked = self._grid.restoreDefaults)
					build_reload_button(self, self.buttonLayout)
					build_wing_button(self, self.buttonLayout)

		self.mainLayout.addItem(
	        QtGui.QSpacerItem(1, 1, QtGui.QSizePolicy.Fixed,
	                          QtGui.QSizePolicy.Expanding))

	def setGrouping(self, level, colname):
		self._grid._setMultiGrouping(level, colname)

	def removeGroup(self, level):
		# very hacky
		conf = self._grid.grouping2018.groupConf18
		conf.pop(level)
		self._grid.setGroupingNEW(conf)

	def clearGrouping(self):
		self._grid.setGroupingNEW('turnOffMotherFucker')

	def groupingChanged(self, groupConf18):
		groupConf18 = groupConf18 or []
		for i, row in enumerate(self.rows):
			row.menuButton.setEnabled(i <= len(groupConf18))
			row.menuButton.setText('')
			row.downButton.setDisabled(True)
			row.upButton.setDisabled(True)
			row.removeButton.setDisabled(True)
		for i, entry in enumerate(groupConf18):
			row = self.rows[i]
			#row.menuButton.setDisabled(i+1 > len(groupConf18))
			row.menuButton.setText(entry['column'])
			row.downButton.setDisabled(False)
			row.upButton.setDisabled(False)
			row.removeButton.setDisabled(False)
		if not groupConf18:
			self.rows[0].menuButton.setEnabled(True)

	def _startNew(self):
		import subprocess
		command = r'%s %s\qgrid2\demos\demo_grouping.pyw' % (qshot.PYTHONW, qshot.ROOT)
		print command
		subprocess.Popen(command)

class GroupingDialog(QtGui.QDialog):
	def __init__(self, parent, app, grid, showDebugButtons=False):
		super(GroupingDialog, self).__init__(parent)
		self.mainWidget = GroupingControl(self, app, grid, showDebugButtons)
		self.setLayout(self.mainWidget.mainLayout)


##def _advancedGroupingButtons(toolbar, app, grid, parentLayout=None):
##	import menus as qgrid_menus
##	if parentLayout is None:
##		parentLayout = toolbar
##
##	#columns = config_columns.ColumnConfig()
##	toolbar.groupingButtons = []
##	for i in range(3):
##		groupButt = QtGui.QPushButton('Group %i' % (i+1))
##		menu = qgrid_menus.GroupingMenu(toolbar, app, grid.COLUMNS,
##	                                    view = grid.viewManager.gridView)
##		groupButt.setMenu(menu)
##		toolbar.groupingButtons.append(groupButt)
##		parentLayout.addWidget(groupButt)
##
##	import qshot.qt.qtwidgets as qtwidgets
##	def clearPriority():
##		grid.setGroupingNEW('turnOffMotherFucker')
##		for i,w in enumerate(toolbar.groupingButtons):
##			w.setText('Group %i' % (i+1))
##
##	removeGrouping = \
##            qtwidgets.FlatHoverButt2(toolbar, text='x',
##                                     parentLayout = parentLayout,
##                                     fixedSize = (20,20),
##                                     clicked=clearPriority)
##
##
##
##
##class GroupingDialog(q.QDialog):
##	def __init__(self, parent, view):
##		super(GroupingDialog, self).__init__(parent)
##		self.mainLayout = q.QVBoxLayout(self)
##		self.setLayout(self.mainLayout)
##		self.view = view
##		self.build()
##
##	def build(self):
##		for x in ('svik', 'pikk', 'fitte'):
##			#row = q.QWidget()
##			lay = q.QHBoxLayout()
##			butt = GroupingMenuButton(self, self.view)
##			butt.signal_value_changed
##			butt.setMinimumWidth(90)
##			lay.addWidget(butt)
##
##			actionGroup = q.QButtonGroup(self)
##			sortAZ = q.QPushButton('A-Z')
##			sortAZ.setCheckable(True)
##			sortAZ.setChecked(True)
##			#sortAZ.setEnabled(False)
##			#sortAZ.setAutoExclusive(True)
##			actionGroup.addButton(sortAZ)
##			lay.addWidget(sortAZ)
##
##			sortZA = q.QPushButton('Z-A')
##			sortZA.setCheckable(True)
##			sortZA.setAutoExclusive(True)
##			actionGroup.addButton(sortZA)
##			lay.addWidget(sortZA)
##
##			for b in (sortAZ,sortZA):
##				b.setStyleSheet("""
##QPushButton {
##	padding: 5px;
##	font-weight: bold;
##    background: transparent;
##    color: rgb(200,200,200);
##    border: solid 1px #20538D;
##    border-radius: 4px;
## }
##QPushButton::hover {
##    background: rgb(73,73,73);
##	color: white;
## }
##QPushButton::checked {
##    background: rgb(90,90,90);
##	color: white;
## }
##QPushButton::disabled {
##    background:  transparent;
##	color:  rgb(88,88,88);
## }
##QPushButton::checked:disabled {
##    background:  rgb(40,40,40);
##	color:  rgb(88,88,88);
## }""")
##
##			self.mainLayout.addLayout(lay)


##class MultiGroupingButtons(QtGui.QWidget):
##	def __init__(self, parent):
##		super(MultiGroupingButtons, self).__init__(parent)
##		lay = QtGui.QHBoxLayout(self)
##		self.setLayout(lay)
##
##		def tryToGetMultiGroupingToWork(button, level, code):
##			button.setText('%s: %s' % (level+1, code))
##			self.view_controller.setMultiGrouping(level, code)
##		#columns = config_columns.ColumnConfig()
##		self.groupingButtons = []
##		for i in range(3):
##			groupButt = QtGui.QPushButton('Group %i' % (i+1), self)
##			menu = qgrid_menus.GroupingMenu(parent,
##			                                parent.APP,
##			                                parent.view_controller.COLUMNS,
##		                                    view = parent.view_controller.viewManager.gridView)
##			menu.sig_setGrouping.connect(
##		        lambda col, b=groupButt, level=i: tryToGetMultiGroupingToWork(b, level, col))
##			groupButt.setMenu(menu)
##			lay.addWidget(groupButt)
##			self.groupingButtons.append(groupButt)
##
##		import qshot.qt.qtwidgets as qtwidgets
##		def clearPriority():
##			self.view_controller.setGroupingNEW('turnOffMotherFucker')
##			for i,w in enumerate(self.groupingButtons):
##				w.setText('Group %i' % (i+1))
##
##		removeGrouping = \
##	        qtwidgets.FlatHoverButt2(self, text='x',
##	                                 parentLayout = self,
##	                                 fixedSize = (20,20),
##	                                 clicked=clearPriority)
##		self.add_spacer(1,1,True)