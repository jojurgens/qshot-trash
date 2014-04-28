import os
import qshot
from qshot.qt import QtCore, QtGui, Qt
import qshot.qt.icons as qicons
import qshot.loggers
from qshot.lib.qpath import Path # blehrrrgggh
import qshot.qgrid._dependencies.darkscheme as darkscheme
#from _import_modules import *
#import _import_modules as fitte

	#def _view_IcOnS(self):
icondir = qshot.rootdir + '/qgrid/icons/10/'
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

##def sig_restoreDefaultsAction(menu, callback):
##	action = menu.action_sig_restoreDefaultsAction = QtGui.QAction(menu)
##	action.setText("Restore Defaults")
##	action.triggered[bool].connect(lambda c: callback.emit())
##	menu.addAction(action)
##
##	icon = QtGui.QIcon()
##	icon.addPixmap(QtGui.QPixmap(
##        "S:/pipeline/qscripts/qscripts_jj/qscripts/packages/qshot/qshot_1_5/qshot/qgrid/ui/icons/sanscons-undo.png"),
##        QtGui.QIcon.Normal, QtGui.QIcon.Off)
##	action.setIcon(icon)

_icons = os.path.dirname(__file__) + '/ui/icons/'



class BaseMenu(QtGui.QMenu):
	'''Menu with modified palette, where disabled actions only have dimmed text,
	 not dark background'''
	def __init__(self, parent, *args, **kwargs):
		super(BaseMenu, self).__init__(parent)
		palette = QtGui.QPalette()

		# get current palette's background color
		try:
			bg = self.palette().background().color()
			brush = QtGui.QBrush(QtGui.QColor(bg.red(),bg.green(),bg.blue()))
			brush.setStyle(Qt.SolidPattern)
			palette.setBrush(QtGui.QPalette.Disabled, QtGui.QPalette.Window, brush)
			self.setPalette(palette)
		except Exception as err:
			print 'pyside error',393931, err



class ViewMenu(BaseMenu):
	'''Menu with commands for hiding and showing columns, turning grouping on
	and off, and restoring defaults.

	By default, shows up when right clicking the view header.
	'''

	sig_setViewLayout_grid = QtCore.pyqtSignal()
	sig_setViewLayout_box = QtCore.pyqtSignal()
	sig_setViewLayout_card = QtCore.pyqtSignal()

	sig_showHideColumn = QtCore.pyqtSignal(str)
	sig_sortTaskColumn = QtCore.pyqtSignal(str, str)
	sig_setGrouping = QtCore.pyqtSignal(str)
	sig_setTaskGrouping = QtCore.pyqtSignal(str, str)
	sig_setGroupingOff = QtCore.pyqtSignal()
	sig_expandGroups = QtCore.pyqtSignal()
	sig_collapseGroups = QtCore.pyqtSignal()
	sig_restoreDefaults = QtCore.pyqtSignal()

	__logname = 'qshot.qgrid.menus.ViewMenu'
	__debug = qshot.loggers.register_logger(__logname).debug

	def __init__(self, parent, view, columns, gridConfig=None, tearOff=True):
		self.__debug('')
		self.DICT = self.__dict__
		super(ViewMenu, self).__init__(parent)
		self.setTitle('View')
		self.setTearOffEnabled(tearOff)

		self.actions = {'hideColumn': None, 'groupBy': None}
		self.VIEW = view
		self.COLUMNS = columns
		self.gridConfig = gridConfig



	def emit_signal(self, what, *args):
		self.__debug('emit %s%s' % (what, args))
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
		elif what=='setTaskGrouping':
			self.sig_setTaskGrouping.emit(*args)
		elif what=='sortTaskColumn':
			self.sig_sortTaskColumn.emit(*args)
		elif what=='setGroupingOff':
			self.sig_setGroupingOff.emit(*args)
		elif what=='expandGroups':
			self.sig_expandGroups.emit(*args)
		elif what=='collapseGroups':
			self.sig_collapseGroups.emit(*args)
		else:
			raise ValueError('unknown signal: '+what)


	def setupMenu(self, clicked_column_name):
		# todo: buildthis once, them get clicked column in another way
		columnConfig = clicked_column_name and self.COLUMNS[clicked_column_name] or {}
		icons = _view_IcOnS

		is_grouped = self.VIEW.groupBy not in ('', None)

		# add grid view subMenu
		action = makeAction(self, 'Grid View',
				           lambda x: self.emit_signal('setViewLayout_grid'),
		                   icon = _view_IcOnS['columns'])
		action = makeAction(self, 'Box View',
				           lambda x: self.emit_signal('setViewLayout_box'),
		                   icon = _view_IcOnS['thumbnails'])

		# fix config_page passing

		if self.gridConfig['hasCards']:#.config_page.get('viewLayout_card'):
			action = makeAction(self, 'Card View',
				           lambda x: self.emit_signal('setViewLayout_card'),
		                   icon = _view_IcOnS['cards'])

		self.addSeparator()


		# Colummn visibility subMenu
		action = self.columnsMenu()
		action.sig_showHideColumn.connect(
		        lambda code: self.emit_signal('showHideColumn', code))
		action.setIcon(icons['columnVisibility'].getQIcon())

		if clicked_column_name:
			makeAction(self, 'Hide '+columnConfig['nicename'],
			           lambda x: self.emit_signal('showHideColumn', clicked_column_name),
			           )#icons['columnVisibility'])

		self.addSeparator()

		# Task sorting
		if columnConfig.get('datatype') in ('task','task2'):
			makeAction(self, 'Sort by Artist',
		               lambda x: self.emit_signal('sortTaskColumn',
		                                          columnConfig['step'],
			                                      'artist'),
		               icon = qicons.actions.sort_az)
			makeAction(self, 'Sort by Status',
		               lambda x: self.emit_signal('sortTaskColumn',
		                                          columnConfig['step'],
			                                      'status'),
		               icon = qicons.actions.sort_az)
			self.addSeparator()

		# Grouping
		if self.gridConfig['groupable']:
			action = self.groupingMenu()
			action.setIcon(icons['grouping'].getQIcon())
			action.sig_setGrouping.connect(
				lambda n: self.emit_signal('setGrouping', n))

			if clicked_column_name:
				if columnConfig['datatype'] in ('task','task2'):
					makeAction(self, 'Group by Artist',
						       lambda x: self.emit_signal('setTaskGrouping',
						                                  columnConfig['step'],
					                                      'artist'),
						       icon = qicons.shotgun.HumanUser
						       )
					makeAction(self, 'Group by Status',
						       lambda x: self.emit_signal('setTaskGrouping',
						                                  columnConfig['step'],
					                                      'status'),
						       icon = qicons.shotgun.Task
						       )

				elif columnConfig['grouping']:
					self.actions['groupBy'] = \
						makeAction(self, 'Group By '+columnConfig['nicename'],
						           lambda x: self.emit_signal('setGrouping',
						                                      clicked_column_name))

			self.addSeparator()

##		# grouping commands
##		makeAction(self, 'Turn off Grouping',
##		           lambda x: self.emit_signal('setGroupingOff'),
##		           enabled=is_grouped)#icon = icons['grouping'])
##		makeAction(self, 'Expand Groups',
##		           lambda x: self.emit_signal('expandGroups'),
##		           enabled=is_grouped)#icon = icons['grouping'])
##		makeAction(self, 'Collapse Groups',
##		           lambda x: self.emit_signal('collapseGroups'),
##		           enabled=is_grouped)#icon = icons['grouping'])

##		# restore
##		self.actions['restoreDefaults'] = makeAction(self, 'Restore Defaults',
##		                                            lambda x: self.sig_restoreDefaults.emit(),
##		                                            "S:/pipeline/qscripts/qscripts_jj/qscripts/packages/qshot/qshot_1_5/qshot/qgrid/ui/icons/sanscons-undo.png")


		self.addSeparator()
		if columnConfig.get('datatype') in ('task','task2'):
			menu = QtGui.QMenu(self)
			self.addAction(menu.menuAction())
			cmd = self.set_task_display_option
			menu.setTitle("Task Display Options")
			makeAction(menu, 'Show Assigned Waiting',   lambda: cmd('show_assigned_waiting'))
			makeAction(menu, 'Show Unassigned Waiting', lambda: cmd('show_unassigned_waiting'))
			makeAction(menu, 'Show Assigned Omit',      lambda: cmd('show_assigned_omit'))
			makeAction(menu, 'Show Unassigned Omitted', lambda: cmd('show_unassigned_omit'))
			makeAction(menu, 'Limit to Time Range',     lambda: cmd('show_time_range'))


	def set_task_display_option(self, what):
		# This doesnt belong here at all if we're supposed to write kosher
		# object oriented coe. But let's just get it done, m'kay?
		import qshot.entities.task.page.task_cell as task_cell
		if what == 'show_assigned_waiting':
			task_cell.SHOW_ASSIGNED_WAITING = not task_cell.SHOW_ASSIGNED_WAITING
		if what == 'show_unassigned_waiting':
			task_cell.SHOW_UNASSIGNED_WAITING = not task_cell.SHOW_UNASSIGNED_WAITING
		if what == 'show_assigned_omit':
			task_cell.SHOW_ASSIGNED_OMIT = not task_cell.SHOW_ASSIGNED_OMIT
		if what == 'show_unassigned_omit':
			task_cell.SHOW_UNASSIGNED_OMIT = not task_cell.SHOW_UNASSIGNED_OMIT
		if what == 'show_time_range':
			task_cell.SHOW_TIME_RANGE = not task_cell.SHOW_TIME_RANGE


	def columnsMenu(self):
		menu = ColumnsMenu(self, self.COLUMNS)#, columnsOnly=True)
		self.addAction(menu.menuAction())

		menu.setTitle("Columns")
		icon = qicons.icon(_icons+"columns-dark.png")
		menu.setIcon(icon)
		return menu


	def groupingMenu(self):
		menu = GroupingMenu(self, self.COLUMNS, columnsOnly=True, view=self.VIEW)
		self.addAction(menu.menuAction())
		menu.sig_setGrouping.connect(lambda n: self.emit_signal('setGrouping', n))
		menu.sig_setTaskGrouping.connect(lambda step, what: \
		                    self.emit_signal('setTaskGrouping', step, what))

		menu.setTitle("Grouping")
		icon = qicons.icon(_icons+"grouping-dark.png")
		menu.setIcon(icon)
		return menu


##class ColumnVisibility_Grouping_basemenu(BaseMenu):
##	#changed = QtCore.pyqtSignal(str)
##	sig_restoreDefaults = QtCore.pyqtSignal()
##	#viewMenuItemClicked = QtCore.pyqtSignal(str)
##
##	def __init__(self, parent, columns, title='', showRestoreAction=True):
##		QtGui.QMenu.__init__(self, parent)
##
##		self.columns = columns
##
##		if title:
##			self.setTitle(title)
##
##	def addItems(self):
##		self.aboutToShow.connect(self.onShow)
##
##		columns = self.columns.getColumns(hidden=True)
##		#sorted(self.columns.getColumns(hidden=True),
##		#                 key=lambda col: col['code'])
##
##		for col in columns:
##			if col.get('private'):
##				continue
##
##			action = QtGui.QAction(self)
##			action.triggered[bool].connect(
##			    lambda c, n=col['code']: self.viewMenuItemClicked.emit(str(n)))
##			action.setText(col['nicename'])
##			action.setCheckable(True)
##			if col.get('headerIcon') is not None:
##				action.setIcon(QtGui.QIcon(col['headerIcon']))
##			self.addAction(action)
##			self.actions[col['code']] = action


class ColumnsMenu(BaseMenu):
	__logname = 'qshot.qgrid.menus.ColumnsMenu'
	__debug = qshot.loggers.register_logger(__logname).debug

	sig_showHideColumn = QtCore.pyqtSignal(str)

	def __init__(self, parent, columns, title='', showRestoreAction=True):
		super(ColumnsMenu, self).__init__(parent)
		self.setTearOffEnabled(True)
		self.setSeparatorsCollapsible(True)
		self.actions = {}
		self.columns = columns

		self.addItems()

##		if showRestoreAction:
##			self.addSeparator()
##			makeAction(self, 'Restore Defaults',
##			           lambda x: self.sig_restoreDefaults.emit(),
##			           ("S:/pipeline/qscripts/qscripts_jj/qscripts/packages/qshot/"
##			            "qshot_1_5/qshot/qgrid/ui/icons/sanscons-undo.png"))

	def addItems(self):
		self.aboutToShow.connect(self.onShow)

		columns = self.columns.getColumns(hidden=True)

		def on_action(*x):
			x
##		action = QtGui.QAction(self)
##		action.triggered[bool].connect(on_action)
##		action.setText('action bool')
##		self.addAction(action)
##
##		action = QtGui.QAction(self)
##		action.triggered[bool].connect(on_action)
##		action.setText('action')
##		self.addAction(action)

		for col in columns:
			if col.get('private'):
				continue

			action = QtGui.QAction(self)
			action.triggered[bool].connect(
			    lambda x, n=col['code']: self.sig_showHideColumn.emit(n))
			action.setText(col['nicename'])
			action.setCheckable(True)
			if col.get('headerIcon') is not None:
				action.setIcon(QtGui.QIcon(col['headerIcon']))
			self.addAction(action)
			self.actions[col['code']] = action

	def onShow(self):
		self.__debug('')
		visible = [c['code'] for c in self.columns.getVisible()]
		for name, action in self.actions.items():
			action.setChecked(name in visible)


class GroupingMenu(BaseMenu):
	sig_expandGroups = QtCore.pyqtSignal()
	sig_collapseGroups = QtCore.pyqtSignal()
	sig_setTaskGrouping = QtCore.pyqtSignal(str, str)
	sig_setGrouping = QtCore.pyqtSignal(str)
	sig_setGroupingOff = QtCore.pyqtSignal()

	__logname = 'qshot.qgrid.menus.ColumnsMenu'
	__debug = qshot.loggers.register_logger(__logname).debug

	def __init__(self, parent, columns, title='', view=None, columnsOnly=False):
		super(GroupingMenu, self).__init__(parent)

		self.VIEW = view
		self.columnsOnly = columnsOnly
		self.columns = columns
		self.actions = {}
		self.addItems()
		#ColumnVisibility_Grouping_basemenu.__init__(self, parent, columns, title,
		#                                            showRestoreAction=(not columnsOnly))

	def addItems(self, ):
		if not self.columnsOnly:
			makeAction(self, 'Expand All', lambda x: self.sig_expandGroups.emit())
			makeAction(self, 'Collapse All', lambda x: self.sig_collapseGroups.emit())
			makeAction(self, 'Turn off Grouping', lambda x: self.sig_setGroupingOff.emit())
			self.addSeparator()

		self.aboutToShow.connect(self.onShow)

		#columns = sorted(self.columns.getColumns(hidden=True),
		#                 key=lambda col: col['code'])
		columns = self.columns.getColumns(hidden=True)
		taskColumns = []

		for col in columns:
			if col.get('private'):
				continue
			if not col['grouping']:
				continue
			if col['datatype'] in ('task','task2'):
				taskColumns.append(col)
				continue

			action = QtGui.QAction(self)
			action.triggered[bool].connect(
			    lambda c, n=col['code']: self.sig_setGrouping.emit(str(n)))
			action.setText(col['nicename'])
			action.setCheckable(True)
			#if col.get('headerIcon') is not None:
			#	action.setIcon(QtGui.QIcon(col['headerIcon']))
			self.addAction(action)
			#self.actions[col['code']] = action

		if taskColumns:
			self.addSeparator()

			for col in taskColumns:
				for x in ('Artist', 'Status'):
					action = QtGui.QAction(self)
					action.triggered[bool].connect(
						lambda c, s=col['step'], n=col['code']: \
					    self.sig_setTaskGrouping.emit(s,n))
					action.setText('%s %s' % (col['nicename'],x))
					action.setCheckable(True)
					if col.get('headerIcon') is not None:
						action.setIcon(QtGui.QIcon(col['headerIcon']))
					self.addAction(action)
					self.actions[col['code']] = action
				self.addSeparator()


	def onShow(self):
		self.__debug('')
		for act in self.actions.values():
			act.setChecked(False)
		if self.VIEW.groupBy and self.VIEW.groupBy in self.actions:
			self.actions[self.VIEW.groupBy].setChecked(True)




def makeAction(parent, label, callback=None, icon='', tooltip='', enabled=True,
               checkable=False, checked=False):
	action = QtGui.QAction(parent)

	action.setText(label)

	if callback:
		action.triggered[bool].connect(callback)

	if icon:
		qicon = QtGui.QIcon()
		qicon.addPixmap(QtGui.QPixmap(icon), QtGui.QIcon.Normal, QtGui.QIcon.Off)
		action.setIcon(qicon)

	if tooltip:
		action.setToolTip(tooltip)
		action.setStatusTip(tooltip)

	if not enabled:
		action.setDisabled(True)

	#if checkable or checked:
	action.setCheckable(checkable)
	if checked:
		action.setChecked(True)

	parent.addAction(action)


class ViewContextMenu(QtGui.QMenu):
	__logname = 'qshot.qgrid.menus.ViewContextMenu'
	__debug = qshot.loggers.register_logger(__logname).debug
	__signal = qshot.loggers.register_logger(__logname+'.signals').warn

	signal__reload_data = QtCore.pyqtSignal()

	def __init__(self, parent, position_DECREPATED):
		super(ViewContextMenu, self).__init__(parent)
		self.__debug('')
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
		reload(thumbnail)
		entities = [x['sourcedata'] for x in self.selected]
		thumbnail.photoshop_jalla_balla(entities)
		self.signal__reload_data.emit()


	def setup_menu(self):
		self.__debug('')

		self.makeAction('Reload Data',
		                lambda: self.signal__reload_data.emit(),
		                qicons.actions.refresh)


	def makeAction(self, *args, **kwargs):
		self.__debug('')
		return makeAction(self, *args, **kwargs)

	def makeAction2(self, parent, *args, **kwargs):
		self.__debug('')
		return makeAction(parent, *args, **kwargs)
