from qshot.qt import QtGui, QtCore, Qt
import qshot.config as QCONFIG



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

def groupingMenu_addItems(self):

	if not self.columnsOnly:
		makeAction(self, 'Expand All', lambda x: self.sig_expandGroups.emit())
		makeAction(self, 'Collapse All', lambda x: self.sig_collapseGroups.emit())
		makeAction(self, 'Turn off Grouping', lambda x: self.sig_setGroupingOff.emit())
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
				self.addAction(menu.menuAction())
				self.columnGroupMenus['Tasks'] = menu
			taskColumns.append(col)
			continue

		if col.get('columnGroup') not in (None, 'Main'):
			colgroup = col.columnGroup
			if colgroup not in self.columnGroupMenus:
				menu = QtGui.QMenu(colgroup)
				menu.setTearOffEnabled(True)
				self.addAction(menu.menuAction())
				self.columnGroupMenus[colgroup] = menu
			menu = self.columnGroupMenus[colgroup]
		else:
			menu = self

		action = QtGui.QAction(menu)
		action.triggered[bool].connect(
	        lambda c, n=col['code']: self.sig_setGrouping.emit(str(n)))
		action.setText(col['nicename'])
		action.setCheckable(True)
		#if col.get('headerIcon') is not None:
		#	action.setIcon(QtGui.QIcon(col['headerIcon']))
		menu.addAction(action)
		#self.actions[col['code']] = action

	if taskColumns:
		self.addSeparator()
		taskMenu = self.columnGroupMenus['Tasks']
		for col in taskColumns:
			for x in ('Artist', 'Status'):
				action = QtGui.QAction(taskMenu)
				action.triggered[bool].connect(
			        lambda c, s=col['step'], n=col['code']: \
			        self.sig_setTaskGrouping.emit(s,n))
				action.setText('%s %s' % (col['nicename'],x))
				action.setCheckable(True)
				if col.get('headerIcon') is not None:
					action.setIcon(QtGui.QIcon(col['headerIcon']))
				taskMenu.addAction(action)
				self.actions[col['code']] = action
			self.addSeparator()

	if QCONFIG.debug['show_menu_labels']:
		self.addAction('m-7132')


def LinkedTakesTab__load(self, data):
	import qshot.reader2 as r2
	reload(r2)
	import qshot.api.query as api_query
	fancyfilters = ['shots>Shot.id', 'is', [s['id'] for s in data]]
	takes = find_takes(fancyfilters)

	self.content.GRID._on_data_loaded(takes)

	# hacky banana
	self.content.GRID._current_filters = {'fancyfilters': fancyfilters}


def find_takes(fancyfilters, text_search='', joinedload=None):
	import qshot.api.query as api_query
	query = api_query.QuerySet('Take',
	                           fancyfilters = fancyfilters,
	                           joinedload = joinedload)

	takes = query.extract()
	for t in takes:
		if not t['shotname']:
			t['shotname'] = t['code'][:13]

	#versions = add_master_version('Take', takes,
	#                              kwargs.get('step', 'shoot'), inject=True)
	return takes