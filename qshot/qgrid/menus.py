import os, time
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.qthelpers as qth
import qshot.icons2 as qicons
import qshot.loggers
import qshot.config as QCONFIG
#from _import_modules import *

icondir = qshot.ROOT + '/qgrid/icons/10/'
_view_IcOnS = {
    'sidebar': icondir+'sidebar.png',
    'columns': icondir+'columns-darkbg.png',
    'thumbnails': icondir+'thumbnails-darkbg.png',
    'columnVisibility': icondir+'columnVisibility-darkbg.png',
    'columnVisibilityOff': icondir+'columnVisibility-darkbg-disabled.png',
    'grouping': icondir+'grouping-darkbg.png',
    'groupingOff': icondir+'grouping-darkbg-disabled.png',
    'cards': icondir+'cards_darkbg.png'
}
for k,v in _view_IcOnS.items():
	_view_IcOnS[k] = qicons.Icon(v)


_icons = os.path.dirname(__file__) + '/ui/icons/'



#import qshot.qt.darkscheme as scheme
class BaseMenu(QtGui.QMenu):
	'''Menu with modified palette, where disabled actions only have dimmed text,
	 not dark background'''
	def __init__(self, parent, APP_HACK=None):
		super(BaseMenu, self).__init__(parent)
		self.APP_HACK = APP_HACK
		self.setTearOffEnabled(True)
		self.setSeparatorsCollapsible(True)
		#palette = QtGui.QPalette()

		# get current palette's background color
		#scheme.applyMenuPalette(self)
##		try:
##			bg = self.palette().background().color()
##			brush = QtGui.QBrush(QtGui.QColor(1,256,bg.blue()))
##			brush.setStyle(Qt.SolidPattern)
##			palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
##			self.setPalette(palette)
##		except Exception as err:
##			print 'pyside error',393931, err



class ViewMenu(BaseMenu):
	'''Menu with commands for hiding and showing columns, turning grouping on
	and off, and restoring defaults.

	By default, shows up when right clicking the view header.
	'''
	sig_setViewLayout_grid = QtCore.pyqtSignal()
	sig_setViewLayout_box = QtCore.pyqtSignal()
	sig_setViewLayout_card = QtCore.pyqtSignal()

	sig_showHideColumn = QtCore.pyqtSignal(str)
	sig_showHideMultipleColumns = QtCore.pyqtSignal(str, list)
	sig_sortTaskColumn = QtCore.pyqtSignal(str, str)

	sig_setGrouping = QtCore.pyqtSignal(str)
	sig_setTaskGrouping = QtCore.pyqtSignal(str, str)
	sig_setGroupingOff = QtCore.pyqtSignal()
	sig_expandGroups = QtCore.pyqtSignal()
	sig_collapseGroups = QtCore.pyqtSignal()

	__logname = 'qgrid.menus.ViewMenu'
	_debug = qshot.loggers.register_logger(__logname).debug

	TIMING = qshot.loggers.MAIN_TIMING['menu']

	def __init__(self, parent, APP_HACK, view, columns, gridConfig=None,
				 tearOff=True, itemAt=None):
		tm = time.time()
		self._debug('')
		self.DICT = self.__dict__
		super(ViewMenu, self).__init__(parent, APP_HACK)
		self.setTitle('View')

		self.actions = {'hideColumn': None, 'groupBy': None}
		self.VIEW = view
		self.COLUMNS = columns
		self.gridConfig = gridConfig
		self._itemAt = itemAt
		self.CONTROLLER = view.CONTROLLER
		self.TIMING['init'] = round(time.time()-tm, 3)

	def emit_signal(self, what, *args):
		self._debug('emit %s%s' % (what, args))
		if what=='setViewLayout_grid':
			self.sig_setViewLayout_grid.emit(*args)
		elif what=='setViewLayout_box':
			self.sig_setViewLayout_box.emit(*args)
		elif what=='setViewLayout_card':
			self.sig_setViewLayout_card.emit(*args)
		elif what=='showHideColumn':
			self.sig_showHideColumn.emit(*args)
		elif what=='setGrouping':
			self.sig_setGrouping.emit(*args)
##		elif what=='setTaskGrouping':
##			self.sig_setTaskGrouping.emit(*args)
##		elif what=='sortTaskColumn':
##			self.sig_sortTaskColumn.emit(*args)
		elif what=='setGroupingOff':
			self.sig_setGroupingOff.emit(*args)
		elif what=='expandGroups':
			self.sig_expandGroups.emit(*args)
		elif what=='collapseGroups':
			self.sig_collapseGroups.emit(*args)
		else:
			raise ValueError('unknown signal: '+what)


	def setupMenu(self, clicked_column_name):
		self.TIMING['build'] = time.time()
		self.TIMING['calls'] += 1
		# todo: buildthis once, them get clicked column in another way
		columnConfig = clicked_column_name and self.COLUMNS[clicked_column_name] or {}
		icons = _view_IcOnS

		columnConfig._customHeaderActions(self)

		if hasattr(self.VIEW, 'groupBy'):
			is_grouped = self.VIEW.groupBy not in ('', None)
		else:
			is_grouped = False
		# add grid view subMenu
		action = qth.makeAction(self, 'Grid View',
				           lambda *x: self.emit_signal('setViewLayout_grid'),
		                   icon = _view_IcOnS['columns'])
		action = qth.makeAction(self, 'Box View',
				           lambda x: self.emit_signal('setViewLayout_box'),
		                   icon = _view_IcOnS['thumbnails'])

		# fix config_page passing

		if self.gridConfig['hasCards']:#.config_page.get('viewLayout_card'):
			action = qth.makeAction(self, 'Card View',
				           lambda x: self.emit_signal('setViewLayout_card'),
		                   icon = _view_IcOnS['cards'])

		self.addSeparator()

		# Colummn visibility subMenu
		action = self.columnsMenu()
		action.sig_showHideColumn.connect(
		        lambda code: self.emit_signal('showHideColumn', code))
		action.sig_showHideMultipleColumns.connect(
		        lambda *x: self.sig_showHideMultipleColumns.emit(*x))
		action.setIcon(icons['columnVisibility'].getQIcon())

		if clicked_column_name:
			qth.makeAction(self, 'Hide '+columnConfig['nicename'],
			           lambda x: self.emit_signal('showHideColumn', clicked_column_name),
			           )#icons['columnVisibility'])

		self.addSeparator()

		# Task sorting
		if columnConfig.get('datatype') in ('task','task2'):
			qth.makeAction(self, 'Sort by Artist',
		               lambda x: self.sig_sortTaskColumn.emit(
			                                    columnConfig['step'], 'artist'),
		               icon = qicons.actions.sort_az)
			qth.makeAction(self, 'Sort by Status',
		               lambda x: self.sig_sortTaskColumn.emit(
			                                    columnConfig['step'], 'status'),
		               icon = qicons.actions.sort_az)
			self.addSeparator()

		# Grouping
		if self.gridConfig['enableGrouping']\
		   and isinstance(self.parent().parent(), QtGui.QTreeView):
			action = self.buildGroupingMenu()
			action.setIcon(icons['grouping'].getQIcon())
			action.sig_setGrouping.connect(
				lambda n: self.emit_signal('setGrouping', n))

			if clicked_column_name:
				if columnConfig['datatype'] in ('task','task2'):
					qth.makeAction(self, 'Group by Artist',
						       lambda x: self.sig_setTaskGrouping.emit(
					                             columnConfig['step'], 'artist'),
						       icon = qicons.shotgun.HumanUser)
					qth.makeAction(self, 'Group by Status',
						       lambda x: self.sig_setTaskGrouping.emit(
					                             columnConfig['step'], 'status'),
						       icon = qicons.shotgun.Task)

				elif columnConfig['grouping'] and columnConfig['code'] != 'thumbnail':
					self.actions['groupBy'] = \
						qth.makeAction(self, 'Group By '+columnConfig['nicename'],
						           lambda x: self.emit_signal('setGrouping',
						                                      clicked_column_name))

##			if 'qshot-dev' in __file__:
##				self.addSeparator()
##				qth.makeAction(self, "gridConfig grouping",
##				           checkable = True,
##				           checked = self.gridConfig['grouping_NEW_CONFIG'] is not None,
##				           enabled = self.gridConfig['grouping_NEW_CONFIG'] is not None)
##				grouping = self.CONTROLLER.grouping()
##				if grouping:
##					qth.makeAction(self, "grouping: %s" % grouping['columns'][0],
##						       checkable = True,
##						       checked = grouping is not None,
##						       enabled = grouping is not None)
##				else:
##					qth.makeAction(self, "grouping off",
##						       checkable = True,
##						       checked = False,
##						       enabled = False)
##				self.addSeparator()

			if self.CONTROLLER.grouping():
				qth.makeAction(self, 'Turn off Grouping', lambda: self.sig_setGroupingOff.emit())
				qth.makeAction(self, 'Expand All',        lambda: self.sig_expandGroups.emit())
				qth.makeAction(self, 'Collapse All',      lambda: self.sig_collapseGroups.emit())

			def toggleAutoCollapse():
				savedSettings.autoCollapseGroups = not savedSettings.autoCollapseGroups
				if savedSettings.autoCollapseGroups:
					self.VIEW.collapseAll()

			qth.makeAction(self, 'Auto Collapse Groups',
		               toggleAutoCollapse,
		               checkable = True,
		               checked = savedSettings.autoCollapseGroups)
			self.addSeparator()

			self.addSeparator()

		self.addSeparator()

		# BUG #37371 Task display options are broken (show_all_tasks etc)

		if QCONFIG.debug['show_menu_labels']:
			qth.makeAction(self, 'm-7133')

		if 'qshot-dev' in __file__:
			qth.makeAction(self, 'debug',
			           lambda *x: self.parent().parent().CONTROLLER._debugarooni())

			menu = DebugMenu(self)
			menu.setTitle('Thumbnail Debug')
			menu.setTearOffEnabled(True)
			self.addAction(menu.menuAction())

		menu = TaskDisplayMenu(self)
		menu.setTitle('Task Display')
		menu.setTearOffEnabled(True)
		self.addAction(menu.menuAction())

		qth.makeAction(self, "Drag'n Drop...",
		           lambda: self.showDragnDropOptions(),
		           qicons.actions.hand)


	def showDragnDropOptions(self, *x):
		import qshot._compat.qgrid_dragdrop as qgrid_dragdrop
		dlg = qgrid_dragdrop.DragDropDialog(self)
		dlg.show()


##	def set_task_display_option(self, what):
##		# This doesnt belong here at all if we're supposed to write kosher
##		# object oriented coe. But let's just get it done, m'kay?
##		import qshot.entities.task.page.task_cell as task_cell
##		if what == 'show_all_tasks':
##			task_cell.SHOW_ALL_TASKS = not task_cell.SHOW_ALL_TASKS
##		if what == 'show_assigned_waiting':
##			task_cell.SHOW_ASSIGNED_WAITING = not task_cell.SHOW_ASSIGNED_WAITING
##		if what == 'show_unassigned_waiting':
##			task_cell.SHOW_UNASSIGNED_WAITING = not task_cell.SHOW_UNASSIGNED_WAITING
##		if what == 'show_assigned_omit':
##			task_cell.SHOW_ASSIGNED_OMIT = not task_cell.SHOW_ASSIGNED_OMIT
##		if what == 'show_unassigned_omit':
##			task_cell.SHOW_UNASSIGNED_OMIT = not task_cell.SHOW_UNASSIGNED_OMIT
##		if what == 'show_time_range':
##			task_cell.SHOW_TIME_RANGE = not task_cell.SHOW_TIME_RANGE
##		self.VIEW.model().layoutChanged.emit()

	#if 'qshot-dev' in __file__:
	def showEvent(self, event):
		qth.makeAction(self, 'debug',
	               lambda *x: self.parent().parent().CONTROLLER._debugarooni())
		self.TIMING['build'] = round(time.time()-self.TIMING['build'], 3)
		qth.makeAction(self, 'init: {init}, build: {build}, calls: {calls}'.format(**self.TIMING))
		super(ViewMenu, self).showEvent(event)

	def columnsMenu(self):
		menu = ColumnsMenu(self, self.APP_HACK, self.COLUMNS)#, columnsOnly=True)
		self.addAction(menu.menuAction())

		menu.setTitle("Columns")
		icon = qicons.icon(_icons+"columns-dark.png")
		menu.setIcon(icon)
		return menu


	def buildGroupingMenu(self):
		gmenu = GroupingMenu(self, self.APP_HACK, self.COLUMNS,
		                     columnsOnly=False, view=self.VIEW)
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


class ColumnsMenu(BaseMenu):
	__logname = 'qgrid.menus.ColumnsMenu'
	_debug = qshot.loggers.register_logger(__logname).debug

	sig_showHideColumn = QtCore.pyqtSignal(str)
	sig_showHideMultipleColumns = QtCore.pyqtSignal(str, list)

	def __init__(self, parent, APP_HACK, columns, title='', showRestoreAction=True):
		super(ColumnsMenu, self).__init__(parent, APP_HACK)
		self.DICT = self.__dict__
		self.actions = {}
		self.columns = columns
		self.columnGroupMenus = {}

		self.addItems()

	def addItems(self):
		# import scratch  reload(scratch)  scratch.columnMenu_addItems(self)
		self.aboutToShow.connect(self.onShow)
		columns = self.columns.getColumns(hidden=True)
		members = []
		self._MEMBERS = []
		self.showHideAllMenu(self)

		for col in columns:
			if col.get('private') or col['code']==' ':
				continue

			shitfuckers = {'main': []}
			if col.get('columnGroup') not in (None, 'Main'):
				colgroup = col.columnGroup
				shitfuckers.setdefault(colgroup, {})
				shitfuckers[colgroup][col.code] = col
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
				shitfuckers['main'].append(col)

			action = QtGui.QAction(menu)
			action.triggered[bool].connect(
		        lambda x, n=col['code']: self.sig_showHideColumn.emit(n))
##			KOLL = '[%s %s %s]' % (col.__class__.__name__, col.cellClass.__class__.__name__, col.delegate.__class__.__name__)
##			if col.cellClass:
##				KOLL = '[%s - %s]' % (col.cellClass.__class__.__name__, col.delegate.__class__.__name__)
##			else:
##				KOLL = '[%s]' % (col.delegate.__class__.__name__)
##			action.setText(col['nicename']+KOLL)
			action.setText(col['nicename'])
			action.setCheckable(True)
			if col.get('headerIcon') is not None:
				action.setIcon(QtGui.QIcon(col['headerIcon']))
			#menu.addAction(action)
			members.append((menu, action))
			if menu is not self:
				self._MEMBERS.append(col.code)
			menu._MEMBERS.append(col.code)
			self.actions[col['code']] = action

		for menu,action in members:
			menu.addAction(action)

		if QCONFIG.debug['show_menu_labels']:
			self.addAction('m-7133')

	def onShow(self):
		self._debug('')
		visible = [c['code'] for c in self.columns.getVisible()]
		for name, action in self.actions.items():
			action.setChecked(name in visible)


	def showHideAllMenu(self, menu, colgroup=''):
		#def emit(what, columns):
		emit = self.sig_showHideMultipleColumns.emit

		showAction = QtGui.QAction(menu)
		hideAction = QtGui.QAction(menu)
		showAction.setText('Show All')
		hideAction.setText('Hide All')
		showAction.triggered[bool].connect(
	        lambda x, m=menu._MEMBERS: emit('show', m))
		hideAction.triggered[bool].connect(
	        lambda x, m=menu._MEMBERS: emit('hide', m))
		menu.addAction(showAction)
		menu.addAction(hideAction)
		menu.addSeparator()
		#try:
		if colgroup=='Editorial' and 'cut_in' in self.columns:
			def showOnlySummary(*x):
				emit('hide', [x for x in menu._MEMBERS if x!='edit_summary'])
				emit('show', ['edit_summary'])

			ac = makeAction(menu, 'Show Summary Only', showOnlySummary)
			menu.addSeparator()

			fnumbers = ['cut_in','cut_out','edit_in','edit_out']
			tcodes = [x+'_tc' for x in fnumbers]
			ac = makeAction(menu, 'Show Frame Numbers',
		                    lambda x: emit('show', fnumbers))
			ac = makeAction(menu, 'Hide Frame Numbers',
		                    lambda x: emit('hide', fnumbers))
			if not self.columns.get('cut_in_tc', {}).get('private'):
				menu.addSeparator()
				ac = makeAction(menu, 'Show TimeCodes',
					            lambda x: emit('show', tcodes))
				ac = makeAction(menu, 'Hide TimeCodes',
					            lambda x: emit('hide', tcodes))
			menu.addSeparator()
		#except:
		#	pass


class SortingMenu(ColumnsMenu):
	sig_setSorting = QtCore.Signal(str, int)
	sig_setSortOrder = QtCore.Signal(int)

	__logname = 'qgrid.menus.SortingMenu'
	_debug = qshot.loggers.register_logger(__logname).debug
	icons = [qicons.actions.sort_az,
	         qicons.actions.sort_za]

	def __init__(self, *args, **kwargs):
		self.bloodyButtonhack = kwargs.pop('bloodyButtonhack')
		super(SortingMenu, self).__init__(*args, **kwargs)
		self._direction = 0
		self.bloodyButtonhack.setIcon(self.icons[0].QIcon)

	def setDirection(self, direction):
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

		#self.aboutToShow.connect(self.onShow)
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
			elif col.get('columnGroup') != 'Tasks':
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

class GroupingMenu(BaseMenu):
	sig_setGrouping     = QtCore.pyqtSignal(str)
	sig_setGroupingOff  = QtCore.pyqtSignal()
	sig_setTaskGrouping = QtCore.pyqtSignal(str, str)
	sig_expandGroups    = QtCore.pyqtSignal()
	sig_collapseGroups  = QtCore.pyqtSignal()

	__logname = 'qgrid.menus.ColumnsMenu'
	_debug = qshot.loggers.register_logger(__logname).debug

	def __init__(self, parent, APP_HACK, columns, title='', view=None, columnsOnly=False):
		super(GroupingMenu, self).__init__(parent, APP_HACK)
		self.DICT = self.__dict__
		self.VIEW = view
		self.columnsOnly = columnsOnly
		self.columns = columns
		self.columnGroupMenus = {}
		self.actions = {}
		self.addItems()

	def addItems(self):
		if not self.columnsOnly:
			qth.makeAction(self, 'Expand All',        lambda *x: self.sig_expandGroups.emit())
			qth.makeAction(self, 'Collapse All',      lambda *x: self.sig_collapseGroups.emit())
			qth.makeAction(self, 'Turn off Grouping', lambda *x: self.sig_setGroupingOff.emit())
			self.addSeparator()

		self.aboutToShow.connect(self.onShow)

		columns = self.columns.getColumns(hidden=True)
		taskColumns = []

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
			action.setText(col['nicename'].replace('\n',' ').strip())
			action.setCheckable(True)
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
		self._debug('')
		for act in self.actions.values():
			act.setChecked(False)
		grouping = self.VIEW.CONTROLLER.savedSettings.grouping()
		if grouping:
			for entry in grouping: # grouping2017
				if entry['column'] in self.actions:
					self.actions[entry['column']].setChecked(True)


class ViewContextMenu(QtGui.QMenu):
	__logname = 'qgrid.menus.ViewContextMenu'
	_debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	signal__reload_data = QtCore.pyqtSignal()

	def __init__(self, parent, APPX, *x, **xx):
		super(ViewContextMenu, self).__init__(parent)
		self._debug('')
		self.DICT = self.__dict__
		self.appx = qshot.core.connect_to_app2(self, APPX, 'ViewContextMenu')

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
		reload(thumbnail)
		entities = [x['sourcedata'] for x in self.selected]
		thumbnail.photoshop_jalla_balla(entities)
		self.signal__reload_data.emit()


	def setup_menu(self):
		self._debug('')
		qth.makeAction(self, 'Reload Data',
		           lambda: self.signal__reload_data.emit(),
		           qicons.actions.refresh)



class TaskDisplayMenu(QtGui.QMenu):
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
	def __init__(self, parent):
		super(DebugMenu, self).__init__(parent)
		return
		from qshot.config import THUMBNAIL_CONFIG as TCNF

		qth.makeAction(self, 'Thumbnail Threading',
		               lambda *x: self.setOption('thread', not TCNF['thread']),
		               checkable=True,
		               checked=TCNF['thread'])
		qth.makeAction(self, 'Thumbnail Threading - MouseDown',
		               lambda *x: self.setOption('mouseDown', not TCNF['mouseDown']),
		               checkable=True,
		               checked=TCNF['mouseDown'])
		qth.makeAction(self, 'Thumbnail Threading - ScrollWheel',
		               lambda *x: self.setOption('scrollWheel', not TCNF['scrollWheel']),
		               checkable=True,
		               checked=TCNF['scrollWheel'])
		self.addSeparator()

		qth.makeAction(self, 'Debug Thumbnails: High Quality',
		               lambda *x: self.setOption('quality', [Qt.IgnoreAspectRatio,
		                                                     Qt.SmoothTransformation]),
		               checkable=True, checked=len(TCNF['quality'])==2)
		qth.makeAction(self, 'Debug Thumbnails: Low Quality',
		               lambda *x: self.setOption('quality', [Qt.IgnoreAspectRatio]),
		               checkable=True, checked=len(TCNF['quality'])==1)

		qth.makeAction(self, 'Debug Thumbnails: Scale',
		               lambda *x: self.setOption('scale', not TCNF['scale']),
		               checkable=True, checked=TCNF['scale'])
		self.addSeparator()
		qth.makeAction(self, 'Debug Thumbnails: Test Image',
		               lambda *x: self.setOption('testImage', not TCNF['testImage']),
		               checkable=True, checked=TCNF['testImage'])
		qth.makeAction(self, 'Debug Thumbnails: ToolTip',
		               lambda *x: self.setOption('tooltip', not TCNF['tooltip']),
		               checkable=True, checked=TCNF['tooltip'])

	def setOption(key, value):
		TCNF[key] = value
		if key=='testScaling' and value is True:
			TCNF['single'] = True

	def makeAction2(self, parent, *args, **kwargs):
		self.__debug('')
		return qth.makeAction(parent, *args, **kwargs)
