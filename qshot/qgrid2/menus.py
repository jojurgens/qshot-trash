from __future__ import print_function, absolute_import

# Column/grouping menus receive Controller and/or Controller.gridConfig.
# GroupingMenu calls methods on Controller directly. This is because I'm a
# lazy bastard who can't be bothered to hook up signals correctly. Signals are
# passed up to parent menu OR toolbar buttons in truly clunky ways.
# Should clean this up before 2027

__all__ = ['ViewMenu', 'ColumnsMenu', 'GroupingMenu', 'ViewContextMenu']

import os, time
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.config as QCONFIG
import qshot.qt.spyder.icon_manager as ima

from qshot import loggers

_iconDir = qshot.ROOT + '/qgrid2/icons/10/'
_viewIcons = {
    'sidebar': _iconDir+'sidebar.png',
    'columns': _iconDir+'columns-darkbg.png',
    'thumbnails': _iconDir+'thumbnails-darkbg.png',
    'columnVisibility': _iconDir+'columnVisibility-darkbg.png',
    'columnVisibilityOff': _iconDir+'columnVisibility-darkbg-disabled.png',
    'grouping': _iconDir+'grouping-darkbg.png',
    'groupingOff': _iconDir+'grouping-darkbg-disabled.png',
    'cards': _iconDir+'cards_darkbg.png'
}
for _k,_v in _viewIcons.items():
	_viewIcons[_k] = qicons.Icon(_v)

_icons = os.path.dirname(__file__) + '/ui/icons/'

class _BaseMenu(QtGui.QMenu):
	def __init__(self, parent, appGrid):
		super(_BaseMenu, self).__init__(parent)
		if appGrid:
			# Passing app all the way down here is just laziness and crappy coding
			# This is rebuilt every time it's shown, so don't connect to App
			self.appGrid = qshot.core.connect_to_app2(self, appGrid, self.__class__.__name__,
			                                           persistent=False)
		else:
			self.appGrid = None

		self.setTearOffEnabled(True)
		self.setSeparatorsCollapsible(True)
		self.DICT = self.__dict__


class ViewMenu(_BaseMenu):
	'''Menu with commands for hiding and showing columns, turning grouping on
	and off, and restoring defaults.

	By default, shows up when right clicking the view header.
	'''
	sig_setGlobalGridOption = QtCore.Signal(dict)
	sig_setViewLayout_grid = QtCore.pyqtSignal()
	sig_setViewLayout_box = QtCore.pyqtSignal()
	sig_setViewLayout_card = QtCore.pyqtSignal()

	sig_showHideColumns = QtCore.pyqtSignal(str, list)
	sig_sortTaskColumn = QtCore.pyqtSignal(str, str)

	sig_setGrouping = QtCore.pyqtSignal(str)
	sig_showAdvancedGrouping = QtCore.Signal()
	sig_setTaskGrouping = QtCore.pyqtSignal(str, str)
	sig_setGroupingOff = QtCore.pyqtSignal()
	sig_expandGroups = QtCore.pyqtSignal()
	sig_collapseGroups = QtCore.pyqtSignal()
	sig_addCustomColumn = QtCore.Signal()

	TIMING = loggers.MAIN_TIMING['menu']
	_log = loggers.getLogger(__name__+'.ViewMenu')

	def __init__(self, parent, appGrid, view, columns, gridConfig=None,
				 tearOff=True, itemAt=None):
		tm = time.time()
		self._log.debug('')
		super(ViewMenu, self).__init__(parent, appGrid)
		self.setTitle('View')

		self.actions = {'hideColumn': None, 'groupBy': None}
		self.VIEW = view
		self.COLUMNS = columns
		self.gridConfig = gridConfig
		self._itemAt = itemAt
		self.CONTROLLER = view.CONTROLLER
		self.TIMING['init'] = round(time.time()-tm, 3)

	def emit_signal(self, what, *args):
		self._log.debug2('emit %s%s' % (what, args))
		if what=='setViewLayout_grid':
			self.sig_setViewLayout_grid.emit(*args)
		elif what=='setViewLayout_box':
			self.sig_setViewLayout_box.emit(*args)
		elif what=='setViewLayout_card':
			self.sig_setViewLayout_card.emit(*args)
		elif what=='setGrouping':
			self.sig_setGrouping.emit(*args)
		elif what=='setGroupingOff':
			self.sig_setGroupingOff.emit(*args)
		elif what=='expandGroups':
			self.sig_expandGroups.emit(*args)
		elif what=='collapseGroups':
			self.sig_collapseGroups.emit(*args)
		elif what=='restoreGridDefaults':
			self.sig_restoreGridDefaults.emit()
		else:
			raise ValueError('unknown signal: '+what)

	def setupMenu(self, userClickedColumn):
		self._log.nag('userClickedColum=%s' % userClickedColumn)
		self.TIMING['build'] = time.time()
		self.TIMING['calls'] += 1
		# todo: buildthis once, them get clicked column in another way
		columnConfig = userClickedColumn and self.COLUMNS[userClickedColumn] or {}
		icons = _viewIcons
		if self.appGrid and hasattr(self.appGrid, 'global_config'):
			settings = (self.appGrid.global_config.savedQsettings.get('qgrid',{})\
				        if self.appGrid else {})
		else:
			settings = {}

		if hasattr(columnConfig,'_customHeaderActions'):
			columnConfig._customHeaderActions(self)

		# add grid view subMenu
		action = qth.makeAction(self, 'Grid View',
		                        lambda *x: self.emit_signal('setViewLayout_grid'),
		                        icon = _viewIcons['columns'])
		action = qth.makeAction(self, 'Box View',
		                        lambda x: self.emit_signal('setViewLayout_box'),
		                        icon = _viewIcons['thumbnails'])
		action = qth.makeAction(self, 'Card View',
	                            lambda x: self.emit_signal('setViewLayout_card'),
	                            icon = _viewIcons['cards'])

		self.addSeparator()

		# Colummn visibility subMenu
		action = self.columnsMenu()
		action.sig_showHideColumns.connect(lambda *x: self.sig_showHideColumns.emit(*x))
		action.sig_addCustomColumn.connect(lambda: self.sig_addCustomColumn.emit())
		action.setIcon(icons['columnVisibility'].getQIcon())

		if userClickedColumn:
			qth.makeAction(self, 'Hide '+columnConfig['nicename'],
			               lambda: self.sig_showHideColumns.emit('hide', [userClickedColumn]))

		self.addSeparator()

		# Task sorting
		if columnConfig.get('datatype') =='task2':
			qshot.RAISE_HELL('task2')
		if columnConfig.get('datatype') == 'task':
			qth.makeAction(self, 'Sort by Artist',
		               lambda x: self.sig_sortTaskColumn.emit(
			                                    columnConfig['step'], 'usernames'),
		               icon = qicons.actions.sort_az)
			qth.makeAction(self, 'Sort by Status',
		               lambda x: self.sig_sortTaskColumn.emit(
			                                    columnConfig['step'], 'status'),
		               icon = qicons.actions.sort_az)
			self.addSeparator()

		# Grouping
		if isinstance(self.parent().parent(), QtGui.QTreeView):
			action = self.buildGroupingMenu()
			action.setIcon(icons['grouping'].getQIcon())
			action.sig_setGrouping.connect(
				lambda n: self.emit_signal('setGrouping', n))
			_groupingCommands(self, userClickedColumn, columnConfig)

		actionGroup_click = QtGui.QActionGroup(self)
		actionGroup_click.setExclusive(True)

		emit = self.sig_setGlobalGridOption.emit
		qth.makeAction(self, 'Single Click to Edit',
		               lambda: emit({'singleClickEdit': True}),
		               actionGroup = actionGroup_click,
		               checkable = True, enabled = False,
		               checked = settings.get('singleClickEdit', False))
		qth.makeAction(self, 'Double Click to Edit',
		               lambda: emit({'singleClickEdit': False}),
		               actionGroup = actionGroup_click,
		               checkable = True, enabled = False,
		               checked = not settings.get('singleClickEdit', True))

		if columnConfig.get('datatype') == 'task':
			ac2 = qth.makeAction(self, 'Edit Task Column Colors...',
				                 self.editColumnColors,
			                     icon=qicons.icons.colorwheel)

		self.addSeparator()

		# BUG #37371 Task display options are broken (show_all_tasks etc)
		if qshot.DEV:
			if hasattr(self.appGrid, 'global_config'):
				menu = DebugMenu(self, self.appGrid.global_config.savedQsettings['qgrid'])
				menu.setTitle('Thumbnail Debug')
				menu.setTearOffEnabled(True)
				self.addAction(menu.menuAction())

				menu = TaskDisplayMenu(self)
				menu.setTitle('Task Display')
				menu.setTearOffEnabled(True)
				self.addAction(menu.menuAction())

		qth.makeAction(self, "Drag'n Drop...",
		           lambda: self.showDragnDropOptions(),
		           qicons.icons.hand)


	def showDragnDropOptions(self, *x):
		self._log.debug('')
		import qshot.gui.pages.qgrid_dragdrop as dnd
		self._dragDropDialog = dnd.DragDropOptionsDialog(self)
		self._dragDropDialog.show()

	def editColumnColors(self):
		self._log.debug('')
		import qshot.qt.style.config.editors as ed
		self._colorEditor = ed.ColorEditor(self,
	                                       self.appGrid.page().project['id'],
		                                   qshot.LoggedInUser.id)
		self._colorEditor.show()

	def showEvent(self, event):
		self._log.debug('')
		self.TIMING['build'] = round(time.time()-self.TIMING['build'], 3)
		qth.makeAction(self, 'init: {init}, build: {build}, calls: {calls}'.format(**self.TIMING))
		super(ViewMenu, self).showEvent(event)

	def columnsMenu(self):
		menu = ColumnsMenu(self, self.appGrid, self.COLUMNS,
		                   gridConfig2019=self.CONTROLLER.gridConfig)#, columnsOnly=True)
		self.addAction(menu.menuAction())

		menu.setTitle("Columns")
		icon = qicons.icon(_icons+"columns-dark.png")
		menu.setIcon(icon)
		return menu


	def buildGroupingMenu(self):
		gmenu = GroupingMenu(self, self.appGrid, self.COLUMNS,
		                     columnsOnly=True, view=self.VIEW)
		self.addAction(gmenu.menuAction())

		gmenu.sig_setGrouping.connect(    lambda x:  self.sig_setGrouping.emit(x))
		gmenu.sig_setGroupingOff.connect( lambda:    self.sig_setGroupingOff.emit())
		gmenu.sig_setTaskGrouping.connect(lambda *x: self.sig_setTaskGrouping.emit(*x))
		gmenu.sig_expandGroups.connect(   lambda:    self.sig_expandGroups.emit())
		gmenu.sig_collapseGroups.connect( lambda:    self.sig_collapseGroups.emit())

		gmenu.setTitle("Grouping")
		icon = qicons.icon(_icons+"grouping-dark.png")
		gmenu.setIcon(icon)
		self.groupingMenu = gmenu
		return gmenu


class ColumnsMenu(_BaseMenu):
	_log = loggers.getLogger(__name__+'.ColumnsMenu')

	sig_showHideColumns = QtCore.Signal(str, list)
	sig_addCustomColumn = QtCore.Signal()

	def __init__(self, parent, APP_HACK, columns, title='',
	             showRestoreAction=True, gridConfig2019=None):
		super(ColumnsMenu, self).__init__(parent, APP_HACK)
		self.DICT = self.__dict__
		self.actions = {}
		self._allActions = {}
		self._allTaskActions = {}
		self.columns = columns
		self.columnGroupMenus = {}
		self.gridConfig2019 = gridConfig2019
		self.addItems()

	def addItems(self):
		self.aboutToShow.connect(self.onShow)
		columns = self.columns.getColumns(hidden=True)


		members = []
		self._MEMBERS = []
		self.showHideAllMenu(self)

		if any([col.get('columnGroup') for col in columns]):
			self._buildAllMenu(columns)

		for col in columns:
			if col.get('private') or col['code']==' ':
				continue

			columnGroups = {'main': []}
			if col.get('columnGroup') not in (None, 'Main'):
				colgroup = col.columnGroup
				columnGroups.setdefault(colgroup, {})
				columnGroups[colgroup][col.code] = col
				if colgroup not in self.columnGroupMenus:
					menu = QtGui.QMenu(colgroup)
					menu._MEMBERS = []
					menu.setIcon(qicons.arrow.thin_right_8.getQIcon())
					menu.setTearOffEnabled(True)
					self.addAction(menu.menuAction())
					self.columnGroupMenus[colgroup] = menu
					self.showHideAllMenu(menu, colgroup)

				menu = self.columnGroupMenus[colgroup]
			else:
				menu = self
				columnGroups['main'].append(col)

			action = QtGui.QAction(menu)
			action.triggered[bool].connect(
		        lambda x, n=col['code']: self.sig_showHideColumns.emit('toggle', [n]))

			action.setText(col['nicename'])
			action.setCheckable(True)
			if col.get('headerIcon') is not None:
				action.setIcon(QtGui.QIcon(col['headerIcon']))
			members.append((menu, action))
			if menu is not self:
				self._MEMBERS.append(col.code)
			menu._MEMBERS.append(col.code)
			self.actions[col['code']] = action

		for menu,action in members:
			menu.addAction(action)

		#cnt = self.parent().CONTROLLER
		if self.gridConfig2019['addCustomColumns']:
			self.addSeparator()
			qth.makeAction(self, 'Add Custom Column...',
				           lambda: self.sig_addCustomColumn.emit())

		if QCONFIG.debug['show_menu_labels']:
			self.addAction('m-7133')

	def _buildAllMenu(self, columns):
		self._allMenu = QtGui.QMenu('All')
		self._allMenu.setStyleSheet("""QMenu::separator {
		margin:5px;
		background-color: #505F69;
		}""")
		self.addAction(self._allMenu.menuAction())
		allMenuActions = {'main': [], 'auditing': [], 'task': []}
		for col in sorted(columns, key=lambda x: x.nicename.lower()):
			if col['nicename'].strip() not in ('', '.'):
				action = QtGui.QAction(self._allMenu)
				action.setText(col['nicename'])
				action.setCheckable(True)
				self._allActions[col['code']] = action
				if col.get('columnGroup')=='Tasks':
					allMenuActions['task'].append(action)
				elif col.get('columnGroup')=='Auditing':
					allMenuActions['auditing'].append(action)
				else:
					allMenuActions['main'].append(action)
				action.triggered[bool].connect(
					lambda x, n=col['code']: self.sig_showHideColumns.emit('toggle', [n]))

			for i, category in enumerate(('main', 'auditing', 'task')):
				if allMenuActions[category]:
					for ac in allMenuActions[category]:
						self._allMenu.addAction(ac)
					#if i < len(allMenuActions)-1:
					self._allMenu.addSeparator()
					#self._allMenu.addAction('')
		return self

	def onShow(self):
		self._log.debug('')
		visible = [c['code'] for c in self.columns.getVisible()]
		for name, action in self.actions.items():
			action.setChecked(name in visible)
			if name in self._allActions:
				self._allActions[name].setChecked(name in visible)

	def showHideAllMenu(self, menu, colgroup=''):
		def emit(what, columns):
			self._log.debug('emit %s' % what)
			self.sig_showHideColumns.emit(what, columns)
		action1 = QtGui.QAction(menu)
		action2 = QtGui.QAction(menu)
		action1.setText('Show All')
		action2.setText('Hide All')
		action1.triggered[bool].connect(
	        lambda x, m=menu._MEMBERS: emit('show', m))
		action2.triggered[bool].connect(
	        lambda x, m=menu._MEMBERS: emit('hide', m))
		menu.addAction(action1)
		menu.addAction(action2)
		menu.addSeparator()

		if colgroup=='Editorial' and 'cut_in' in self.columns:
			self._editorialCommands(menu, emit)

	def _editorialCommands(self, menu, emit):
		def showOnlySummary(*x):
			emit('hide', [x for x in menu._MEMBERS if x!='edit_summary'])
			emit('show', ['edit_summary'])

		ac = qth.makeAction(menu, 'Show Summary Only', showOnlySummary)
		menu.addSeparator()

		fnumbers = ['cut_in','cut_out','edit_in','edit_out']
		tcodes = [x+'_tc' for x in fnumbers]
		ac = qth.makeAction(menu, 'Show Frame Numbers',
	                        lambda x: emit('show', fnumbers))
		ac = qth.makeAction(menu, 'Hide Frame Numbers',
	                        lambda x: emit('hide', fnumbers))
		if not self.columns.get('cut_in_tc', {}).get('private'):
			menu.addSeparator()
			ac = qth.makeAction(menu, 'Show TimeCodes',
		                        lambda x: emit('show', tcodes))
			ac = qth.makeAction(menu, 'Hide TimeCodes',
		                        lambda x: emit('hide', tcodes))
		menu.addSeparator()

class SortingMenu(ColumnsMenu):
	sig_setSorting = QtCore.Signal(str, int)
	sig_setSortOrder = QtCore.Signal(int)
	_log = loggers.getLogger(__name__+'.SortingMenu')

	icons = [qicons.actions.sort_az,
	         qicons.actions.sort_za]

	def __init__(self, *args, **kwargs):
		self.bloodyButtonhack = kwargs.pop('bloodyButtonhack')
		super(SortingMenu, self).__init__(*args, **kwargs)
		self._direction = 0
		self.bloodyButtonhack.setIcon(self.icons[0].QIcon)

	def setDirection(self, direction):
		buttonWidget = self.parent()
		self.bloodyButtonhack.setIcon(self.icons[direction].QIcon)
		if direction != self._direction:
			self.sig_setSortOrder.emit(direction)
		self._direction = direction

	def addItems(self):
		# direction 0/asc: A-Z, 1/desc: Z-A
		sortAscAction = QtGui.QAction(self)
		sortAscAction.setText('Sort Forwards')#A to Z, 1 to 100, Old to New')
		sortAscAction.triggered[bool].connect(lambda *x: self.setDirection(0))
		sortAscAction.setIcon(qicons.actions.sort_az.QIcon)
		self.addAction(sortAscAction)

		sortDescAction = QtGui.QAction(self)
		sortDescAction.setText('Sort Backwards')#Z to A, 100 to 1, New to Old')
		sortDescAction.triggered[bool].connect(lambda *x: self.setDirection(1))
		sortDescAction.setIcon(qicons.actions.sort_za.QIcon)
		self.addAction(sortDescAction)
		self.addSeparator()

		columns = self.columns.getColumns(hidden=True)
		members = []
		self._MEMBERS = []
		#self.showHideAllMenu(self)

		for col in columns:
			if col.get('private') or col['code']==' ':
				continue

			columnGroups = {'main': []}
			if col.get('columnGroup') not in (None, 'Main', 'Tasks'):
				colgroup = col.columnGroup
				columnGroups.setdefault(colgroup, {})
				columnGroups[colgroup][col.code] = col
				if colgroup not in self.columnGroupMenus:
					menu = QtGui.QMenu(colgroup)
					menu._MEMBERS = []
					menu.setIcon(qicons.arrow.thin_right_8.getQIcon())
					menu.setTearOffEnabled(True)
					self.addAction(menu.menuAction())
					self.columnGroupMenus[colgroup] = menu
					#self.showHideAllMenu(menu, colgroup)

				menu = self.columnGroupMenus[colgroup]
			else:
				menu = self
				columnGroups['main'].append(col)

			action = QtGui.QAction(menu)
			action.triggered[bool].connect(
		        lambda x, n=col['code']: self.sig_setSorting.emit(n, self._direction))

			action.setText(col['nicename'])
			#action.setCheckable(True)
			if col.get('headerIcon') is not None:
				action.setIcon(QtGui.QIcon(col['headerIcon']))
			members.append((menu, action))
			if menu is not self:
				self._MEMBERS.append(col.code)
			menu._MEMBERS.append(col.code)
			self.actions[col['code']] = action

		for menu,action in members:
			menu.addAction(action)


class GroupingMenu(_BaseMenu):
	sig_showAdvancedGrouping = QtCore.Signal()
	sig_setGrouping     = QtCore.pyqtSignal(str)
	sig_setGrouping_emitColumn     = QtCore.pyqtSignal(object)
	sig_setGroupingOff  = QtCore.pyqtSignal()
	sig_setTaskGrouping = QtCore.pyqtSignal(str, str)
	sig_expandGroups    = QtCore.pyqtSignal()
	sig_collapseGroups  = QtCore.pyqtSignal()

	_log = loggers.getLogger(__name__+'.GroupingMenu')

	def __init__(self, parent, appGrid, columns, title='', view=None,
	             columnsOnly=False, addNoneValue=False, forceShowGroupingCommands=False):
		assert parent is not None
		super(GroupingMenu, self).__init__(parent, appGrid)
		self.DICT = self.__dict__
		self.VIEW = view
		self.columnsOnly = columnsOnly
		self.columns = columns
		self.columnGroupMenus = {}
		self.actions = {}
		self.actionGroup = QtGui.QActionGroup(self)
		self.addItems(addNoneValue, forceShowGroupingCommands)

	def addItems(self, addNoneValue=False, forceShowGroupingCommands=False):
		if not self.columnsOnly:
			_groupingCommands(self, '', self.columns, forceShowGroupingCommands)
		#if not self.columnsOnly:
		#	qth.makeAction(self, 'Expand All',        lambda *x: self.sig_expandGroups.emit())
		#	qth.makeAction(self, 'Collapse All',      lambda *x: self.sig_collapseGroups.emit())
		#	qth.makeAction(self, 'Turn off Grouping', lambda *x: self.sig_setGroupingOff.emit())
		#	##	# Group by Artist/Group by Status Auto Collapse Groups
		#	##	_groupingCommands(self, self, '', self.columns)
		#	##	#_groupingCommands(menu, subMenu, userClickedColumn, columnConfig)
		#	self.addSeparator()
        #
		#	qth.makeAction(self, 'Advanced Grouping...',
		#				   lambda *x: showGroupingDialog(self, self.VIEW))
		#	self.addSeparator()

		self.aboutToShow.connect(self.onShow)

		columns = self.columns.getColumns(hidden=True)
		taskColumns = []

		if addNoneValue:
			action = QtGui.QAction(self)
			action.setText('none')
			action.triggered[bool].connect(lambda *x: self.sig_setGrouping.emit(''))
			action.triggered[bool].connect(lambda *x: self.sig_setGrouping_emitColumn.emit(''))
			self.actionGroup.addAction(action)
			self.addAction(action)

		for col in columns:
			if col.get('private') or col['code'] == ' '\
			   or col['code'] in ('id thumbnail '
				                  'version_latest movie_date').split(' '):
				continue
			if not col['grouping']:
				continue

			if col['datatype'] in ('task','task2'):
				if 'Tasks' not in self.columnGroupMenus:
					menu = QtGui.QMenu('Tasks')
					menu.setTearOffEnabled(True)
					menu.setIcon(qicons.arrow.thin_right_8.getQIcon())
					self.addAction(menu.menuAction())
					self.columnGroupMenus['Tasks'] = menu
				taskColumns.append(col)
				continue

			if col.get('columnGroup') not in (None, 'Main'):
				colgroup = col.columnGroup
				if colgroup not in self.columnGroupMenus:
					menu = QtGui.QMenu(colgroup)
					menu.setTearOffEnabled(True)
					menu.setIcon(qicons.arrow.thin_right_8.getQIcon())
					self.addAction(menu.menuAction())
					self.columnGroupMenus[colgroup] = menu
				menu = self.columnGroupMenus[colgroup]
			else:
				menu = self

			action = QtGui.QAction(menu)
			action.triggered[bool].connect(
				lambda c, n=col['code']: self.sig_setGrouping.emit(str(n)))
			action.triggered[bool].connect(
				lambda checked, col=col: self.sig_setGrouping_emitColumn.emit(col))
			action.setText(col['nicename'])
			action.setCheckable(True)
			self.actionGroup.addAction(action)
			#if col.get('headerIcon') is not None:
			#	action.setIcon(QtGui.QIcon(col['headerIcon']))
			menu.addAction(action)
			self.actions[col['code']] = action

		if taskColumns:
			self.addSeparator()
			taskMenu = self.columnGroupMenus['Tasks']

			for col in taskColumns:
				for x in ('Artist', 'Status'):
					action = QtGui.QAction(taskMenu)
					step, what = col['step'], x.lower()
					action.triggered[bool].connect(lambda c, s=step, w=what: \
						                    self.sig_setTaskGrouping.emit(s,w))
					action.setText('%s %s' % (col['nicename'],x))
					action.setCheckable(True)
					if col.get('headerIcon') is not None:
						action.setIcon(QtGui.QIcon(col['headerIcon']))
					taskMenu.addAction(action)
					self.actions[col['code']] = action
				self.addSeparator()

		if QCONFIG.debug['show_menu_labels']:
			self.addAction('m-7132')

	def onShow(self):
		self._log.debug('')
		for act in self.actions.values():
			act.setChecked(False)
		if self.VIEW.CONTROLLER.gridGrouping():
			groupEntries = self.VIEW.CONTROLLER.grouping2018.groupConf18
			if isinstance(groupEntries, basestring):
				# yeah whatev, bug
				groupEntries = [{'column': groupEntries}]

			for groupEntry in groupEntries:
				if groupEntry['column'] in self.actions.values():
					self.actions[groupEntry['column']].setChecked(True)



class ViewContextMenu(QtGui.QMenu):
	signal_showDialog = QtCore.pyqtSignal()
	_log = loggers.getLogger(__name__+'.ViewContextMenu')

	def __init__(self, parent, *x, **xx):
		assert parent is not None
		super(ViewContextMenu, self).__init__(parent)
		self._log.debug('')
		self.DICT = self.__dict__
		#self.type = entity_type

		self.selected = parent.getSelected()
		self.single = len(self.selected)==1
		self.first = self.selected and self.selected[0] or {}

		if self.first: # hack
			self.data = self.first.sourcedata
		else:
			self.data = {}
		self.setup_menu()

	def photoshop_jalla_balla(self):
		import qshot.gui.thumbnail as thumbnail
		entities = [x['sourcedata'] for x in self.selected]
		thumbnail.photoshop_jalla_balla(entities)
		self.signal_showDialog.emit()

	def setup_menu(self):
		self._log.debug('')
		qth.makeAction(self, 'Reload Data',
		           lambda: self.signal_showDialog.emit(),
		           qicons.actions.refresh)


def _groupingCommands(menu, userClickedColumn, columnConfig, forceShowGroupingCommands=False):
	controller = getattr(menu, 'CONTROLLER', getattr(menu.VIEW, 'CONTROLLER', None))

	if userClickedColumn:
		# User clicked a column, so show "Group by <clicked column>"
		##if columnConfig.get('datatype') == 'task':
		##	qth.makeAction(menu, 'Group by Artist',
		##               lambda x: menu.sig_setTaskGrouping.emit(
		##                                 columnConfig['step'], 'artist'),
		##               enabled = False,
		##               icon = qicons.shotgun.HumanUser)
		##	qth.makeAction(menu, 'Group by Status',
		##               lambda x: menu.sig_setTaskGrouping.emit(
		##                                 columnConfig['step'], 'status'),
		##               enabled = False,
		##               icon = qicons.shotgun.Task)
       ##
		if columnConfig['grouping'] and columnConfig['code'] != 'thumbnail':
			#self.actions['groupBy'] = \
			qth.makeAction(menu, 'Group By '+columnConfig['nicename'],
		               lambda x: menu.emit_signal('setGrouping',
		                                          userClickedColumn),
		               _viewIcons['grouping'].QIcon)

	qth.makeAction(menu, 'Advanced Grouping...',
                       lambda *x: showGroupingDialog(menu, menu.VIEW))
	menu.addSeparator()

	if controller.grouping2018.groupConf18 or forceShowGroupingCommands:
		qth.makeAction(menu, 'Turn off Grouping',
			           lambda: menu.sig_setGroupingOff.emit(),
			           icon = ima.icon2('fa.ban'))
		qth.makeAction(menu, 'Expand All',
			           lambda: menu.sig_expandGroups.emit(),
			           icon = ima.icon2('fa.angle-down'))
		qth.makeAction(menu, 'Collapse All',
			           lambda: menu.sig_collapseGroups.emit(),
			           icon = ima.icon2('fa.angle-up'))

		qth.makeAction(menu, 'Auto Collapse Groups',
			           controller.grouping2018.setAutoCollapseGroups,
			           checkable = True,
			           checked = controller.savedSettings.autoCollapseGroups)
		menu.addSeparator()

def showGroupingDialog(parent, view):
	from . import grouping
	dlg = grouping.GroupingDialog(parent, qshot.core.get_app_from_parent(parent),
								  view, showDebugButtons=qshot.DEBUGMODE)
	dlg.show()


class TaskDisplayMenu(QtGui.QMenu):
	_log = loggers.getLogger(__name__+'.TaskDisplayMenu')

	def __init__(self, parent):
		super(TaskDisplayMenu, self).__init__(parent)
		from qshot.entities.task.page.task_summary import TASK_DISPLAY # avoid circular
		self.TASK_DISPLAY = TASK_DISPLAY

		qth.makeAction(self, 'This menu doesnt work. Sorry')
		self.addSeparator()
		for label, key in [('Show All Tasks',          'show_all_tasks'),
		                   ('Show Assigned Waiting',   'show_assigned_waiting'),
						   ('Show Unassigned Waiting', 'show_unassigned_waiting'),
						   ('Show Assigned Omit',      'show_assigned_omit'),
						   ('Show Unassigned Omitted', 'show_unassigned_omit'),
						   ('Limit to Time Range',     'show_time_range')]:
			if not label:
				self.addSeparator()
			else:
				qth.makeAction(self, label, lambda: self.setOption(key), enabled=False, checked=self.TASK_DISPLAY[key])

	def setOption(self, what):
		self.TASK_DISPLAY[what] = not self.TASK_DISPLAY[what]
		#if what == 'show_all_tasks' and TASK_DISPLAY[what]:
		#	TASK_DISPLAY.update({
		self.VIEW.model().layoutChanged.emit()


class DebugMenu(QtGui.QMenu):
	_log = loggers.getLogger(__name__+'.DebugMenu')

	def __init__(self, parent, config):
		super(DebugMenu, self).__init__(parent)
		self.config = config

		qth.makeAction(self, 'Thumbnail Threading',
		               lambda *x: self.setOption('pixmap_thread'),
		               checkable=True,
		               checked=config['pixmap_thread'])
		qth.makeAction(self, 'Local Cache',
		               lambda *x: self.setOption('local_cache'),
		               checkable=True,
		               checked=config['local_cache'])
		qth.makeAction(self, 'Show Filmstrip Overlay',
		               lambda *x: self.setOption('show_filmstrip_overlay'),
		               checkable=True,
		               checked=config['show_filmstrip_overlay'])

##		qth.makeAction(self, 'Thumbnail Threading - MouseDown',
##		               lambda *x: self.setOption('mouseDown', not TCNF['mouseDown']),
##		               checkable=True,
##		               checked=TCNF['mouseDown'])
##		qth.makeAction(self, 'Thumbnail Threading - ScrollWheel',
##		               lambda *x: self.setOption('scrollWheel', not TCNF['scrollWheel']),
##		               checkable=True,
##		               checked=TCNF['scrollWheel'])
##		self.addSeparator()
##
##		qth.makeAction(self, 'Debug Thumbnails: High Quality',
##		               lambda *x: self.setOption('quality', [Qt.IgnoreAspectRatio,
##		                                                     Qt.SmoothTransformation]),
##		               checkable=True, checked=len(TCNF['quality'])==2)
##		qth.makeAction(self, 'Debug Thumbnails: Low Quality',
##		               lambda *x: self.setOption('quality', [Qt.IgnoreAspectRatio]),
##		               checkable=True, checked=len(TCNF['quality'])==1)
##
##		qth.makeAction(self, 'Debug Thumbnails: Scale',
##		               lambda *x: self.setOption('scale', not TCNF['scale']),
##		               checkable=True, checked=TCNF['scale'])
##		self.addSeparator()
##		qth.makeAction(self, 'Debug Thumbnails: Test Image',
##		               lambda *x: self.setOption('testImage', not TCNF['testImage']),
##		               checkable=True, checked=TCNF['testImage'])
##		qth.makeAction(self, 'Debug Thumbnails: ToolTip',
##		               lambda *x: self.setOption('tooltip', not TCNF['tooltip']),
##		               checkable=True, checked=TCNF['tooltip'])

	def setOption(self, key, value=-1):
		if value==-1:
			value = not self.config[key]
		self.config[key] = value
		if key=='pixmap_thread' and value:
			# hack
			for d in self.parent().VIEW	.delegates.values():
				if hasattr(d, '_setupPixmapThread'):
					d._setupPixmapThread()


	def makeAction2(self, parent, *args, **kwargs):
		self._log.debug('')
		return qth.makeAction(parent, *args, **kwargs)