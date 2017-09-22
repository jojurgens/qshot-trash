class Grid:


##		def modelSorted(*x):
##			# not sure what this does, something that happens after grouping
##			if hasattr(self._DADDY.widget, 'model_sorted'):
##				print DeprecationWarning("self._DADDY.widget.model_sorted.emit(*x) # does nothing")
##		self.CONTROLLER.signal_modelSorted.connect(modelSorted)

##		if CONFIG.TASK_TOTAL:
##			self.CONTROLLER.signal_reload_no_limit_for_fucks_sake.connect(
##			    lambda *x: self.reload())


	def _on_data_edited(self, column, rowdata, value, bugfixwhore=None,
	                    MULTI_SAVE=False, highlight=False):
		self._onDataChanged(column.code, [rowdata], value, highlight)


##	def _on_data_edited(self, column, rowdata, value, bugfixwhore=None,
##	                    MULTI_SAVE=False, highlight=False):
##		# TODO: Merge entity_grid._on_data_edited / entity_grid.inject_update_records

##		if bugfixwhore and bugfixwhore in self.RECEIVED:
##			# are we still using bugfixwhore?
##			self.__info('_on_data_edited bugfixwhore - already received, abort')
##			self.RECEIVED.append(bugfixwhore)
##			# breakpoint!
##			return
##		self.RECEIVED.append(bugfixwhore)
##
##		# Always call App.validator when setting values, although its only used on Asset.code now.
##		if not self.appx.validate(self.page_type, column, value, rowdata):
##			# Just reload whole grid, so updated value is removed.
##			# Of course this should be done in a  better way
##			self.reload()
##			return
##
##		if isinstance(rowdata, dict):
##			# Appearently, this is called with list when saving multiple rows,
##			# and just single row otherwise. Clean up later
##			rowdata = [rowdata]
##
##		self.appx.window.setCursor(Qt.BusyCursor)
##
##		# TAKE HACK
##		if isinstance(rowdata, list):
##			print '#bug 38939: rowdata type 1: list' # breakpoint 2015-03-30
##			# wtf, is this SOMETIMES passed as list and sometimes as dict or whaaaat
##			if rowdata[0]['entity_type'] == 'Take'\
##			   and (column=='status'\
##			        or isinstance(column, dict) and column.get('code')=='status'):
##				#228b status
##				import qshot.programs.dragon.commands as take_commands
##				changed = []
##				for row in rowdata:
##					changed_status = take_commands.set_take_status(row, value, widget=self.view2())
##					if not changed_status:
##						return
##
##		# sloppy coding - sometimes we get a list and sometimes just one entity
##		import qshot.api as api # lazy import
##		if isinstance(rowdata, api.Entity):
##			rowdata = [rowdata]
##
##		changed_records = self.appx.set_value(rowdata[0]['entity_type'],
##	                                         [d['id'] for d in rowdata],
##	                                         column['code'],
##	                                         value)
##
##		self._after_data_changed(column['code'], value, changed_records,
##			                     highlight=highlight)
##
##		self.appx.window.setCursor(Qt.ArrowCursor)



class GridInject:



##	def __INJECT_NEW_PROJECT_LALALA(self, new):
##		"""Egts all row data"""
##		self.__log.debug('__INJCT_NEW_PROJECT_LALALA; %i rows' % len(new))
##		if not isinstance(new, (list,tuple)):
##			raise TypeError('39238: Expected list')
##		self._afterLoad(new, inject=True,
##		                     caller='Grid.__INJCT_NEW_PROJECT_LALALA')
##		self._emit_layoutChanged()
##
##		rows = self.view().getRows()
##		new_rows = []
##
##		for row_index in rows:
##			item = row_index.internalPointer()
##			#print "   item.get('id')['value']", item.get('id')['value'], item
##			if isinstance(item.get('id')['value'], basestring):
##				print 'Warning: id is string'
##			if int(item.get('id')['value']) == int(new[0]['id']):
##				new_rows.append(row_index)
##		try:
##			self.view2().scrollTo(new_rows[0], QtGui.QAbstractItemView.EnsureVisible)
##		except Exception as err:
##			print err
##		self.view2().selectRows(new_rows)


	def inject2(self, changed, load_id=None):
		"""load_progressively inject thumbnail - ONLY INJECTS THUMBNAIL

		[[25776, 'thumbnail', u"{'filmstrip_sizes': '320',  ..."],
		 [25905, 'thumbnail', u"{'filmstrip_sizes': '320', ..."],

		"""
		self.__log.debug('inject2; %i rows' % len(changed))
		if changed and changed[0][1] not in ('thumbnail',):
			changed # breakpoint

		grids = [self]
		detailsTabGrid = None
		if hasattr(self._pageGui, 'tab_details') \
		   and hasattr(self._pageGui.tab_details, 'GRID'):
			# goddamn cheap bugfix for loading thumbnails in secondary grid
			grids.append(self._pageGui.tab_details.GRID)
			detailsTabGrid = grids[-1]

		for grid in grids:
			entities_by_id = dict((int(e['id']),e) for e in grid.ENTITY_LIST2)
			if CONFIG.FASTGRID:
				rows_by_id = dict((row.rowGetCellValue('id'), row) for row in grid.data())
			else:
				rows_by_id     = dict((int(e['id']['value']),e) for e in grid.data())

			log_inject = True
			for ID, key, value in changed:
				if not isinstance(ID, (int, long)):
					ID = ID['id']
				if ID not in entities_by_id:
					# this PROBABLY failed because grid has loaded new data,
					# so this call is obsolete
					print 'Grid.inject2: obsolete data'
					return
				row_sourceData = entities_by_id[ID]
				# thumbnail temp hack here
				if key=='thumbnail':
					row_sourceData['_thumbnail'] = value
				else:
					row_sourceData[key] = value

				row  = rows_by_id[int(ID)]
				cell = row.rowGetCell(key)
				if cell:
					if cell._columnConfig.code=='PLACEHOLDER':
						row.rowSetStillLazyValueHack(ID, key, value)
					else:
						if cell.cellInject is None:
							print cell, 'cellInject is None'
						else:
							cell.cellInject(value, self.model(), False, log_inject)
							log_inject = False

		if detailsTabGrid:
			# goddamn cheap bugfix for loading thumbnails in secondary grid
			detailsTabGrid.setThumbnail(None)

		self.CONTROLLER.signal_injectedColumn.emit('thumbnail', {})


	def _inject_versiondata(self, row, version, log_inject=False):
		if log_inject:
			self.__log.debug('_inject_versiondata')
		#try:
		if version:
			for k, cell in row.items():
				if k.startswith('Version>'):
					k = k.split('>')[1]
					cell.cellInject(version[k], None, None, log_inject)

		"""
##	def get_shackalalcka(self, id):
##		rows_by_id     = dict((int(ent['id']['value']), ent) for ent in self.data())
##		if id not in data.keys():
##			return None, None, None, None
##			value = data.get(ent['id'], [])
##			#ent[key]= data.get(ent['id'], [])
##			row     = rows_by_id[ent['id']]
##			cell    = row.rowGet(key)
		"""


		"""
##		if colname == 'tagstr':
##			txt = [x[colname] for x in records]
##			text = u', '.join(txt)
##			self.show_info_pXopup(text, closable=True)"""

	def __inject_column(self, key, data, load_id=None, highlight=False):
		# The old version of inject_column, which does not work with the 2019 refactor
		self.__log.debug('inject_column %s: %i rows' % (key, len(data)))
##		if key not in ('version_latest', 'tasks', 'assets', 'shot_count', 'location')\
##		   and not key.startswith('q'):
##			raise Exception('kaboohm')
		rows_by_id = dict((row.rowGetCellValue('id'), row) for row in self.data())

		log_inject = True
		for ent in self.ENTITY_LIST2:
			CODE, id =  ent['code'], ent['id']
			if qshot.QGRID_ENTITY:
				assert not isinstance(ent, dict)
			else:
				assert isinstance(ent, dict)

			if id not in data.keys():
##				warnings.warn(u"Nothing to inject for '%s' on %s %s/%s"
##			                  % (key, ent['entity_type'], ent['id'], ent['code']))
				continue

			if id not in rows_by_id:
				# The entity we're supposed to inject into no longer exists
				# That's probably because the grid contents have changed in the
				# meantime, so just pretend like nothing happened and move on
				# breakpoint 2016-04-22
				continue

			# The column data that we're injecting - for example a list of assets if injecting into Shot.assets
			inject_data = data.get(id, [])

			# The QGrid row we'll be injecting into
			row   = rows_by_id[id]
			assert isinstance(row, qgrid_data.Row)

			# The row's cell. This has to be eager loaded for now - which sucks.
			# We use the rowGetCellEager() method, in order to make it easier to find all usess easier
			cell  = row.rowGetCell(key, eager=False,
			                       caller="inject_column('%s')" % key,
			                       _thisShouldntHaveToBeEager=True)

			"""
			Delete cell's values, which will force QGrid to run setData again

			2016-09-17 - Okay, so inject the new values into corresponding entities.
			Most of the time with asset, version and task loading, this is all we
			need, since the cell's setData method will be called until the data has
			been injected, at which point the cell's value attributes will be set
			"""
			if cell and cell not in ('deferred_load', 'deferred_asset')\
			   and cell.__class__.__name__ != 'PlaceHolder':
				#print 'CLEAR CELL', str(cell).split(' ')[-1][:-1], cell.value
				for k in ('value','value_display','value_sort','value_edit'):
					cell.__dict__.pop(k, None)
				for k in cell.__dict__.keys():
					if k.startswith('value_'):
						raise Exception(k)
			# ent is from self.ENTITY_LIST2. This should be the same as row._rowSourceData, so just checkin'
			sourcedata = row._rowSourceData
			assert sourcedata['id'] == ent['id']
			assert sourcedata is ent
			assert ent['id'] in data

			if key=='tasks':
				for task in inject_data:
					if qshot.QGRID_ENTITY:
						ent.set_relationship_attr(key, inject_data, use_list=False)
					else:
						ent[key] = inject_data
				continue
			elif key=='assets':
				# only inject into entity, not cell
				# Need inject into cell, not really
				if qshot.QGRID_ENTITY:
					ent.set_relationship_attr(key, inject_data, use_list=False)
				else:
					ent[key] = inject_data
				continue

			else:
				if key != 'tasks':
					#sourcedata = row._rowSourceData
					#assert sourcedata['id'] == ent.id
					#assert sourcedata is ent
					#print 'Placeholder cell for %s on %s' % (key,ent)
					# just inject into source entity
					if ent['id'] in data:
						# stupid relation temp hac - this is done in a very difficult way in
						# order to debug shit properly
						if cell:
							cell.value = data[id]
						ent[key] = data[id]
					continue


			if CONFIG.VIEW_GROUPING and key=='version_latest' \
			   and ent['entity_type'] != 'Take':
				# grouping trouble #4934
				version = data.get(id, [])
				cell.cellInject(value, self.model(), highlight, log_inject)
				if CONFIG.VERSIONS_IN_SHOTLIST:
					self._inject_versiondata(row, version, log_inject=log_inject)
			elif ent['entity_type'] == 'Take':
				# THIS IS BROKEN - or is it?
				cell.inject_take_shitbang(data.get(ID, []), log_inject=log_inject)

			# Normally logging only the first call to inject methods
			log_inject = False

		""" 2.6.6
				if key=='tasks':
				# inject the task values into each task cell. The display_value
				# will only be set when requested by a delegate, but we need to
				# set the value, in order for the sorting and grouping to work
				row['tasks'] = value
				for task in row['tasks']:
					taskcell = row.get('task:'+task['step'])
					if taskcell:
						if log_inject:
							self.__debug('inject task')
						taskcell.set_data(task)
			else:
				cell.cellInject(value, self.model(), highlight, log_inject)
		"""
		self._emit_layoutChanged()
		self.CONTROLLER.signal_injectedColumn.emit(key, data)



import qshot._config as CONFIG
# craeted 2015-07-12 - No idea if this is needed
class __STUPID_DUPE_GridInject_CLASS___this_is_such_a_mess(object):
	__debug = register_logger(get_logname(__file__)+'.GridInject').debug

	def INJECT_PROJECT_CHANGES_LALALA(self, changed):
		self

	def insertGridRows(self, rows, scrollTo=True):#, selectRows=False, highlight=0):
		# This really belongs to Controller, but various issues with grid having to
		# have loaded first and so on
		# Only used by ConfigPage, ProjectPage at this point
		self.__debug('')

	def inject_task(self, saved_tasks, step, key, value):
		"""Updates task cells after saving""" # todo: Merge w inset_column
		self.__debug('inject_task; %s %s %s (%s)' % (step, key, value, len(saved_tasks)))
		if any([isinstance(t, dict) for t in saved_tasks]):
			raise Exception('Shoulda gotten TaskEntity')


##	def get_shackalalcka(self, id):
##		rows_by_id     = dict((int(ent['id']['value']), ent) for ent in self.data())
##		if id not in data.keys():
##			return None, None, None, None
##			value = data.get(ent['id'], [])
##			#ent[key]= data.get(ent['id'], [])
##			row     = rows_by_id[ent['id']]
##			cell    = row.rowGet(key)
	def inject_column(self, key, injectData, load_id):
		"""
		Applies updated injectData on specific columns, for example task and version
		columns in shotlist.

		Used all the time by
		  * Shot.version_latest
		  * Task.version_latest
		  * Task summary cells
		"""
		# The old version of inject_column, which does not work with the 2019 refactor
		self.__log.debug('inject_column %s: %i rows' % (key, len(data)))
##		if key not in ('version_latest', 'tasks', 'assets', 'shot_count', 'location')\
##		   and not key.startswith('q'):
##			raise Exception('kaboohm')
		rows_by_id = dict((row.rowGetCellValue('id'), row) for row in self.data())

		log_inject = True
		for ent in self.ENTITY_LIST2:
			CODE, id =  ent['code'], ent['id']
			if qshot.QGRID_ENTITY:
				assert not isinstance(ent, dict)
			else:
				assert isinstance(ent, dict)

			if id not in data.keys():
##				warnings.warn(u"Nothing to inject for '%s' on %s %s/%s"
##			                  % (key, ent['entity_type'], ent['id'], ent['code']))
				continue

			if id not in rows_by_id:
				# The entity we're supposed to inject into no longer exists
				# That's probably because the grid contents have changed in the
				# meantime, so just pretend like nothing happened and move on
				# breakpoint 2016-04-22
				continue

			# The column data that we're injecting - for example a list of assets if injecting into Shot.assets
			inject_data = data.get(id, [])

			# The QGrid row we'll be injecting into
			row   = rows_by_id[id]
			assert isinstance(row, qgrid_data.Row)

			# The row's cell. This has to be eager loaded for now - which sucks.
			# We use the rowGetCellEager() method, in order to make it easier to find all usess easier
			cell  = row.rowGetCell(key, eager=False,
			                       caller="inject_column('%s')" % key,
			                       _thisShouldntHaveToBeEager=True)

			"""
			Delete cell's values, which will force QGrid to run setData again

			2016-09-17 - Okay, so inject the new values into corresponding entities.
			Most of the time with asset, version and task loading, this is all we
			need, since the cell's setData method will be called until the data has
			been injected, at which point the cell's value attributes will be set
			"""
			if cell and cell not in ('deferred_load', 'deferred_asset')\
			   and cell.__class__.__name__ != 'PlaceHolder':
				#print 'CLEAR CELL', str(cell).split(' ')[-1][:-1], cell.value
				for k in ('value','value_display','value_sort','value_edit'):
					cell.__dict__.pop(k, None)
				for k in cell.__dict__.keys():
					if k.startswith('value_'):
						raise Exception(k)
			# ent is from self.ENTITY_LIST2. This should be the same as row._rowSourceData, so just checkin'
			sourcedata = row._rowSourceData
			assert sourcedata['id'] == ent['id']
			assert sourcedata is ent
			assert ent['id'] in data

			if key=='tasks':
				for task in inject_data:
					if qshot.QGRID_ENTITY:
						ent.set_relationship_attr(key, inject_data, use_list=False)
					else:
						ent[key] = inject_data
				continue
			elif key=='assets':
				# only inject into entity, not cell
				# Need inject into cell, not really
				if qshot.QGRID_ENTITY:
					ent.set_relationship_attr(key, inject_data, use_list=False)
				else:
					ent[key] = inject_data
				continue

			else:
				if key != 'tasks':
					#sourcedata = row._rowSourceData
					#assert sourcedata['id'] == ent.id
					#assert sourcedata is ent
					#print 'Placeholder cell for %s on %s' % (key,ent)
					# just inject into source entity
					if ent['id'] in data:
						# stupid relation temp hac - this is done in a very difficult way in
						# order to debug shit properly
						if cell:
							cell.value = data[id]
						ent[key] = data[id]
					continue


			if CONFIG.VIEW_GROUPING and key=='version_latest' \
			   and ent['entity_type'] != 'Take':
				# grouping trouble #4934
				version = data.get(id, [])
				cell.cellInject(value, self.model(), highlight, log_inject)
				if CONFIG.VERSIONS_IN_SHOTLIST:
					self._inject_versiondata(row, version, log_inject=log_inject)
			elif ent['entity_type'] == 'Take':
				# THIS IS BROKEN - or is it?
				cell.inject_take_shitbang(data.get(ID, []), log_inject=log_inject)

			# Normally logging only the first call to inject methods
			log_inject = False

		""" 2.6.6
				if key=='tasks':
				# inject the task values into each task cell. The display_value
				# will only be set when requested by a delegate, but we need to
				# set the value, in order for the sorting and grouping to work
				row['tasks'] = value
				for task in row['tasks']:
					taskcell = row.get('task:'+task['step'])
					if taskcell:
						if log_inject:
							self.__debug('inject task')
						taskcell.set_data(task)
			else:
				cell.cellInject(value, self.model(), highlight, log_inject)
		"""
		self._emit_layoutChanged()
		self.CONTROLLER.signal_injectedColumn.emit(key, data)