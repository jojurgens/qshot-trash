from qshot.qt import QtGui, QtCore, Qt
import qshot.config as QCONFIG

def groupingMenu_addItems(self):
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
		   or col['code'] in ('id thumbnail code name title audio_offset description '
		                      'version_latest movie_date sm_notes sm_anim').split(' '):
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

	if QCONFIG.debug['show_menu_labels']:
		self.addAction('m-7132')


def LinkedTakesTab__load(self, data):
	import qshot.reader2 as r2
	reload(r2)
	import qshot.api.query as api_query
	fancyfilters = ['shots>Shot.id', 'is', [s['id'] for s in data]]
	takes = find_takes(fancyfilters)

	#api_query = api_query.QuerySet('Take', fancyfilters=fancyfilters)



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