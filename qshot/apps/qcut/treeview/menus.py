from qshot.qt import QtCore, QtGui
from _import_modules import *
dk = dictKeys

##class MenuDisplay(object):
##	def __init__(self, view, columns, parentLayout, parentMenu, columnMenu=None, groupingMenu=None):
##		self.displayMenuActions = {'Columns':{}, 'Grouping':{}}
##		#self.PARENT = PARENT
##		self.view = view
##		self.COLUMNS = columns
##		self.parentLayout = parentLayout
##		self.parentMenu = parentMenu
##
##		import view, columns
##		isinstance(self.view, view.TreeView) # wingide
##		isinstance(self.COLUMNS, columns.Columns)
##
##		action = QtGui.QAction(self.parentLayout)
##		action.triggered.connect(lambda x: self.view.setGrouping(None))
##		action.setText('Turn off grouping')
##		self.parentMenu.addAction(action)
##
##		# Add columns and grouping submenus
##		self.addItems('Columns', self.showHideCommand, columnMenu)
##		self.addItems('Grouping', self.groupCommand, groupingMenu)
##
##
##	def addItems(self, label, triggeredFunc, topSubMenu=None):
##		if not topSubMenu:
##			# craete top menu if they dont exxists in ui definition
##			topSubMenu = QtGui.QMenu(self.parentMenu)
##			topSubMenu.setTearOffEnabled(True)
##			topSubMenu.setTitle(label)
##			self.parentMenu.addAction(topSubMenu.menuAction())
##		topSubMenu.aboutToShow.connect(lambda l=label, m=topSubMenu: self.onShow(l,m))
##
##		submenus = {}
##		columns = sorted(self.COLUMNS.getColumns(hidden=True),
##				         key=lambda col: col['name'])
##
##		for col in columns:
##			self.PARENTMenu = topSubMenu
##			if '.' in col['name']:
##				submenuName = col['name'].split('.')[0]
##				if submenuName not in submenus:
##					sub = submenus[submenuName] = QtGui.QMenu(topSubMenu)
##					sub.setTearOffEnabled(True)
##					sub.setTitle(submenuName)
##					topSubMenu.addAction(sub.menuAction())
##					self.PARENTMenu = sub
##				else:
##					self.PARENTMenu = submenus[submenuName]
##
##			action = QtGui.QAction(self.parentLayout)
##			action.triggered.connect(lambda b, n=col['name']: triggeredFunc(n))
##			action.setText(col['name'])
##			action.setCheckable(True)
##			#action.setChecked(col['visible'])
##			self.PARENTMenu.addAction(action)
##			self.displayMenuActions[label][col['name']] = action
##
##	def onShow(self, label, menu):
##		menuItems = self.displayMenuActions['Columns']
##		if label=='Columns':
##			visibleCols = self.COLUMNS.getColumnNames(hidden=False)
##			for k, menuItem in menuItems.items():
##				menuItem.setChecked(k in visibleCols)
##		else:
##			groupedBy = self.view.groupBy
##			columns = self.COLUMNS.getColumnNames(hidden=True)
##			for k, menuItem in menuItems.items():
##				menuItem.setChecked(k==groupedBy)
##
##	def showHideCommand(self, colName):
##		print "MenuDisplay.showHideCommand('%s')" % colName
##		self.view.showHideColumn(colName)
##
##	def groupCommand(self, colName):
##		print "MenuDisplay.groupCommand('%s')" % colName
##		self.view.setGrouping(colName)
##
##
##def contextMenu(slef, position):
####		def menuEvent(what):
####			print what
####		def hideEvent(what):
####			print what
####		#menu.leaveEvent = lambda x: menuEvent('leaveEvent')
####		menu.hideEvent = lambda x: hideEvent(x)
####		#menu.mouseReleaseEvent = lambda x: menuEvent('mouseReleaseEvent')
##
##
##
##	def addMenuItem(slef, parentMenu, text, command=None):
##		action = QtGui.QAction(slef)
##		action.setText(text)
##		if command:
##			action.triggered.connect(command)
##		parentMenu.addAction(action)
##		return action
##
##
##	selectedRows = slef.getSelectedRows()
##
##	# Get currently selected column
##	column = slef.getSelectedColumn()
##
##	if not column:
##		# No row selected; dont build menu
##		return
##
##	menu = QtGui.QMenu()
##
##	if column['isGroupRow']:
##		# Grouping row, so dint show mmost of menu
##		addMenuItem(menu, 'Grouping row (%s)' % column['rowData'][0])
##		addMenuItem(menu, 'Turn off grouping',
##	                     lambda x: slef.setGrouping(None))
##		addMenuItem(menu, 'Expand All', slef.expandAll)
##		addMenuItem(menu, 'Collapse All', slef.collapseAll)
##		menu.exec_(slef.viewport().mapToGlobal(position))
##		return
##
##
##	if slef.groupBy and column['name']!='id':
##		assert column['name'] == column[GROUP_KEY], (column['name'],column[GROUP_KEY])
##
##
##	def makeAction(text, icon, triggered, enabled=True):
##		''' def addAction(QAction):
##		""" QMenu.addAction(QAction)
##		QMenu.addAction(QString) -> QAction
##		QMenu.addAction(QIcon, QString) -> QAction
##		QMenu.addAction(QString, QObject, SLOT(), QKeySequence shortcut=0) -> QAction
##		QMenu.addAction(QString, callable, QKeySequence shortcut=0) -> QAction
##		QMenu.addAction(QIcon, QString, QObject, SLOT(), QKeySequence shortcut=0) -> QAction
##		QMenu.addAction(QIcon, QString, callable, QKeySequence shortcut=0) -> QAction """
##		pass'''
##		action = QtGui.QAction(slef)
##		action.setText(text)
##		if triggered:
##			action.triggered.connect(triggered)
##		qicon = QtGui.QIcon()
##		qicon.addPixmap(QtGui.QPixmap(here+"/ui/icons/"+icon),
##	                    QtGui.QIcon.Normal, QtGui.QIcon.Off)
##		action.setIcon(qicon)
##		action.setEnabled(enabled)
##		menu.addAction(action)
##		return action
##
##	makeAction('Group by this field (%s)' % column['name'], 'firebug',
##               lambda b, n=column['name']: slef.setGrouping(n), True)
##	makeAction('Hide column (%s)' % (column['name']),
##               'webideatree--wysiwyg-tables-hide-col.png',
##               lambda b, num=column[dk['colNum']]: slef.hideColumn(num), True)
##
##	makeAction('Disable selected rows',
##               'webideatree--wysiwyg-tables-hide-row.png',
##               lambda b, selected=selectedRows: slef.disableRows(selected))
##
##	makeAction('Enable selected rows',
##               'webideatree--wysiwyg-tables-insert-row.png',
##               lambda b, selected=selectedRows: slef.enableRows(selected))
##
##
####		# If grouping, disable group commands on group rows
####		if slef.groupBy and not column[GROUP_KEY]:
####			action.setEnabled(False)
##
##	menu.addSeparator()
##
##	# list id of each selected row
##	try:
##		menu.addAction('row(s): %s' % ', '.join(map(str, [r[dk['rowNum']] for r in selectionAll])))
##
##		# list misc data for selected cell
##		for k in (dk['colNum'], 'key', 'level'):
##			menu.addAction('%s: %s' % (k, column[k]))
##			#makeAction('%s: %s' % (k, column[k]), 'firebug', None, False)
##
##		if column['columnData']:
##			menu.addAction('value: '+str(column['columnData']))
##	except:
##		pass
##
##	menu.exec_(slef.viewport().mapToGlobal(position))

qg = QtGui
qc = QtCore
class ToolbarTop(object):
	def __init__(self, parent, main):
		self.parent = parent
		self.main = main

		toolBar = self.toolBar = qg.QToolBar(parent)
		parent.addToolBar(qc.Qt.TopToolBarArea, toolBar)
		self.toolBar.setMovable(False)
		self.toolBar.setFloatable(False)

	def makeIconButton(self, parent, layout, text, iconPath, slot=None,
		               flat=True, iconWidth=16, iconHeight=16, enabled=True):
		button = qg.QPushButton(parent)
		button.setText(text)
		button.setIcon(qg.QIcon(iconPath))
		button.setIconSize(qc.QSize(iconWidth, iconHeight))
		button.setFlat(flat)
		layout.addWidget(button)
		if slot:
			button.clicked.connect(slot)
		if not enabled:
			button.setDisabled(True)
		return button


	def happyButtons(self, enable, toolBar):
		makeButt = self.makeIconButton
		self.toolBarButtons = {
			'columns': makeButt(self.parent, toolBar,
		                        'Columns', '/icons/film/Play-grey.png'),

			'grouping': makeButt(self.parent, toolBar,
		                         'Play\nSelected', '/icons/film/Play-smallArrow.png')
		}

	def filterMenuButton(self, parent, toolBar):
		filterLabel = qg.QLabel(parent)
		filterLabel.setText('   Filters:   ')
		self.toolBar.addWidget(filterLabel)

		def makeWidgetMenu():
			menu = widgetMenu.WidgetMenu(parent, width=50)
			self.toolBar.addWidget(menu)
			icon = CONFIG.icons4 + '/filter.png'

			def addItem(title, icon, callback, main=False):
				menuWidget = widgetMenu.AuimdWidget(menu, title, icon, callback, main)
				menu.newWidget(menuWidget)
				return menuWidget

			w1 = addItem('Show All', icon, self.main.showAll)
			addItem('Duplicate Shot Names', icon, self.main.filterDuplicateNames)
			addItem('Unique Shot Names', icon, self.main.filterUniqueNames)
			menu.selectWidget(w1)
			menu.setDisabled(True)
			self.widgetMenu = menu

		makeWidgetMenu()