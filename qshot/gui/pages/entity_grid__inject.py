import qshot._config as CONFIG
# craeted 2015-07-12 - No idea if this is needed
class GridInject(object):
	__debug = register_logger(get_logname(__file__)+'.GridInject').debug

	def INJECT_PROJECT_CHANGES_LALALA(self, changed):
		pass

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
		if 1:
			if key not in ('version_latest','tasks'):
				key # breakpoint
			entities_by_id = dict((int(e['id']),e) for e in self.ENTITY_LIST2)
	##		id = entities_by_id.keys()[0]
	##		assert entities_by_id[id]
			rows_by_id = {}
			gridData = self.data()
			gridRows = gridData.rows

			SO_FAR = []
			for i, row in enumerate(gridRows):
				id = row._sourceData['id']
				rows_by_id[id] = row

			DeBuG_bAnG_BoinG = {'ENTITY_LIST2':   [len(self.ENTITY_LIST2), [x['id'] for x in self.ENTITY_LIST2], self.ENTITY_LIST2],
				                'gridRows':       [len(gridRows),          [x._sourceData['id'] for x in gridRows], gridRows],
				                'rows_by_id':     [len(rows_by_id),        rows_by_id.keys(), rows_by_id],
				                'entities_by_id': [len(entities_by_id),    entities_by_id.keys(), entities_by_id],
				                'injectData':     [len(injectData),        injectData.keys(), injectData],}
			DeBuG_bAnG_BoinG

	##= dict((int(e['id']['value']),e) for e in self.data())
	##		print len(entities_by_id), len(rows_by_id), len(self.ENTITY_LIST2)
			for e in self.ENTITY_LIST2:
				# inject into sourcedata
				ID = e['id']
				e[key] = injectData.get(ID, [])
				# get corresponding qgrid sourcedata row
				row = rows_by_id[ID]

				# get cell in qgrid row (may not exist yet, if lazy loading rows)
				# row.growGetCell() will return placeholder dict if row is still lazy
				#cell = rows_by_id[ID].getCellXXX(key)
				cell = rows_by_id[ID].get(key)

				# Not sure why this is here
				if 0:
					row_values = [v for v in row.values() if v and not isinstance(v, basestring)]
					if not row.values()[0] or isinstance(row.values()[0], basestring):
						# todo 2.4 - why is row.values()[0] suddenly None on Asset page
						print 'Asset 2.4 fuck'
					if row_values[0]._rowSourceData is not e:
						print 'injectData mismatch 3930'

					if load_id and load_id != self.LOAD_ID:
						print 'load_id mismatch 3930'

				if CONFIG.VIEW_GROUPING and key=='version_latest' \
				   and e['entity_type'] != 'Take':
					# grouping trouble #4934
					version = injectData.get(ID, [])
					cell.inject(version)
					if CONFIG.VERSIONS_IN_SHOTLIST:
						self._inject_versiondata(row, version)
				elif e['entity_type'] == 'Take':
					# THIS IS BROKEN - or is it?
					cell.inject_take_shitbang(injectData.get(ID, []))
				else:
					__current_value = row.rowGet(key)
					value = injectData.get(ID, [])
					row[key] = value

				if key=='tasks':
					# With tasks is shot/seq/asset lists, the injectData is added to
					# LALALAL
					# Inject the task values into each task cell. The display_value
					# will only be set when requested by a delegate, but we need to
					# set the value, in order for the sorting and grouping to work
					for task in row['tasks']:
						row['--inject_column>task'] = []
						taskcell = row.rowGet('task:'+task['step'], None)
						if taskcell:
							import qshot.lib.helpers as h
							address = h.address(taskcell)
							#print h.address(taskcell), task['code']
							row['--inject_column>task'].append((task['step'], address))
							row['--inject_column>task>setCellData'] = address
							taskcell.__dict__['inject_column>task>setCellData'] = address
							taskcell.setCellData(task)
						else:
							row['--inject_column>task'].append((task['step'], ''))

			self._emit_layoutChanged()
			if injectData == []:
				injectData = {} # breakpoint 2015-07-20
				print '.CONTROLLER.signal_injectedColumn 2015-02-06'
			self.CONTROLLER.signal_injectedColumn.emit(key, injectData)