class StatusGrid(Controller):


	#{'nicename': 'Percent\nframes',             'code': 'percent_frames', 'datatype': 'int',  'delegate': 'ProgressBar'},
	##{'nicename': 'Done last\nWeek',    'code': 'change_week',    'datatype': 'int',  'delegate': 'ProgressBar'},
	##{'nicename': 'Week\n8',                     'code': 'week_8',         'datatype': 'str',  'align': 'right'},
	##{'nicename': 'Week\n7',                     'code': 'week_7',         'datatype': 'str',  'align': 'right'},
	#{'nicename': 'Percent Shots',               'code': 'percent_shots',  'datatype': 'str',  'delegate': 'ProgressBar', 'hidden': True},

	##{'name': 'Bid Days\nBETA',              'code': 'bid_days',       'datatype': 'float'},
	##{'name': 'Days Adjust\nBETA',           'code': 'days_adjust',    'datatype': 'float'},
	##{'name': 'Worked\nBETA',                'code': 'worked',         'datatype': 'float'},
	##{'name': 'Too Much\nBETA',              'code': 'too_much',       'datatype': 'float'},

	#{'nicename': 'Shots',                       'code': 'entities',       'datatype': 'int'},
	#{'nicename': 'Frames',                                                'datatype': 'int'},
	#{'nicename': 'Duration',                                              'datatype': 'str',  'align': 'right'},
	#{'nicename': 'Shot Ids',                    'code': 'entity_ids',     'datatype': 'str',  'hidden': True},
	#{'nicename': 'Sequences',                                             'datatype': 'str'},
	#{'nicename': 'entity_type',                                           'datatype': 'str',  'hidden': True, 'private': True},
	#{'nicename': 'id',                                                    'datatype': 'str',  'hidden': True, 'private': True},
	###{'name': 'Sequences','datatype': 'str', 'width': 80}


	def setDefaultGrouping(self):
		#...

		if QSHOT_3:
 			if self._collapsedGroups:
			if '-light' not in item.groupKey and '-render' not in item.groupKey:
				self.VIEW.collapse(index)
		else:
			text = index.internalPointer().itemData[0]['value'].lower()
			if 'light' not in text and 'render' not in text:
				self.VIEW.collapse(index)




def _gridGroupColSummary(columnNames, ROWDATA, columnList=None):
	return {}
##	result = {}
##	if len(ROWDATA) < 2:
##		return {}
##	sourcedata = ROWDATA[0]['id']._rowSourceData
##
##	sum_columns = ['bid_days','days_adjust','worked',
##	               'too_much','frames', 'entities']
##	result.update(dict((x,0) for x in sum_columns))
##	for k in sum_columns:
##		if k in ROWDATA[0]:
##			numbers = [row[k].value for row in ROWDATA
##			           if row[k].value and row['status'].value not in ('NONE','WORK','DONE')]
##			value = sum(numbers)
##			#if (value > 99.5 and value < 100) or (value > 100 and value < 101):
##			#	value = 100
##			if value != 0:
##				result[k] = tsconfig._float_to_int(value)
##
####	count_columns = ['entity_ids']
####	result.update(dict((x,0) for x in count_columns))
####	for k in count_columns:
####		if k in ROWDATA[0]:
####			result[k] = k
##	return result



# gui
##ignore_types = [item.code for item in self._toolBar.ignore_types_combo.getCheckedData()]
##self.data = shot_status.shotcount(self._entity_type, self._projectname,
##			              ignore=ignore, ignore_types=ignore_types)


# App
##		from qshot.qt import QtCore, QtWebKit
##		self.webview = QtWebKit.QWebView(window)
##		self.webview.setUrl(QtCore.QUrl('file:///N:/elias/.config/statistics/qube_pivot.html'))
##		window.tabWidget.insertTab(1, self.webview, 'Elias Render')

# App
##		if not self._summary_statuses:
##			statuses = Config.find(Config.category=='task_summary_status')
##			if not statuses:
##				st_none = Config(code='shot_none', category='task_summary_status',
##					             value=','.join(tsconfig.SUMMARY_STATUSES['NONE']))
##				st_work = Config(code='shot_work', category='task_summary_status',
##					             value=','.join(tsconfig.SUMMARY_STATUSES['WORK']))
##				st_done = Config(code='shot_work', category='task_summary_status',
##					             value=','.join(tsconfig.SUMMARY_STATUSES['DONE']))
##				[x.add_to_session() for x in [st_none,st_work,st_done]]
##				Config.commit()
##				statuses = Config.find(Config.category=='task_summary_status')
##
##			self._summary_statuses = dict((x.code.split('_')[1].upper(), x.value.split(','))
##			                              for x in statuses)
##		return self._summary_statuses



# Reader
##		self._reduce_cachesize_hack(cachepath, snapshot)
##		return snapshot
##
##	def _reduce_cachesize_hack(self, cachepath, data):
##		if 'tasks' in get_status(data, 'anim', 'ip'):
##			tasks = {}
##			for step, stepdata in data['tasks_by_step'].items():
##				for status, statusdata in stepdata['tasks_by_status'].items():
##					#if 'tasks' in statusdata:
##					tasks[(step,status)] = statusdata.pop('tasks',None)
##		Path(cachepath.replace('taskstatus','reduced')).write(data, pickle=True)
##		Path(cachepath.replace('taskstatus','taskdata')).write(tasks, pickle=True)

# Reader.flatten
"""
	def flatten(self, sourcedata):
		self._log.debug('')
		import qshot.config_tasks as config_tasks
		...
		for stepcode in stepcodes:
			...
			for st in statusdata.keys():
				if st not in statuscodes:# and st != 'wish':
					warnings.warn('Unkown status: %s' % st)

##				if tsconfig.COUNT_TOTAL_FRAMES:
##					total_frames = self._cachedData['total_frames']
##				else:
				# Only use movie's current framecount to calculate percentages
##				if self.options['use_current_shitcount']:
##					total_frames = self._cachedData['total_frames']
##				else:
##					# wont work w display data just yet
##					raise Exception("total_frames = sourcedata['total_frames']")

			total_frames = tsconfig.TOTAL_FRAMES[self._projectname]
			for statuscode in statuscodes:
				# The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
				# this is just a cheap hack to ensure correct sorting, since Qshot is
				# stupid and always defaults to sorting by the code value
##				code_sort_hack = self._sortcolumn_hack(statuscode, stepcode, statusWeights, step_config),

				status_entry = statusdata.get(statuscode)
				if not status_entry:
					flattened.append(
						self._placeholder_row(stepcode, statuscode))
				else:
					status_entry = status_entry.copy()
					percent_frames = 100 * status_entry['status_frames'] / total_frames
					status_entry['status_percent_frames'] = percent_frames

# Added Dec 2017, but then commented out:
##					percent_frames = 100 * status_entry['status_frames'] / self._cachedData['total_frames']
##					status_entry['status_percent_frames'] = percent_frames
##
##					percent_frames2 = 100 * status_entry['status_frames'] / tsconfig.TOTAL_FRAMES[self._projectname]
##					status_entry['status_percent_frames2'] = percent_frames2
"""



if Reader:
##	called from App.get_db_data:
##		if insert_snapshot_data_DEPR:
##			# deprecate this?
##			self._insert_snapshot_data_DEPR(data, summary_statuses)

	def _insert_snapshot_data_DEPR(self, currentdata, summary_statuses, weeks=None):
		"""Insert `percent_frames` numbers for previous weeks for which snapshots have been saved"""
		# DEPRECATED
		total_frames = self._cachedData['total_frames']
		if self._projectname=='elias':
			snapshots = dict((x[0], x)
				             for x in tsconfig.DATABASE_SNAPSHOTS[self._projectname] if x[2]=='Tuesday')
		else:
			snapshots = dict((x[0], x)
				             for x in tsconfig.DATABASE_SNAPSHOTS_WEEKLY[self._projectname] if x[2]=='Tuesday')
		weeknums = sorted(snapshots.keys())
		weeknums.reverse()

		for weeknum in (8,7):
			(weeknum, date, label, snapshot_filename) = snapshots[weeknum]

			snapshot = self.get_data(snapshot_filename, flatten=False,
			                         summary_statuses=summary_statuses)

			for step, stepdata in snapshot['tasks_by_step'].items():
				for status, snapshot_statusdata in stepdata['tasks_by_status'].items():
					current_status_entry = currentdata['tasks_by_step'][step]['tasks_by_status'].get(status)
					if current_status_entry:
						current_status_entry['_snapshot_week%i' % weeknum] = snapshot_statusdata
						week_percent = 100 * snapshot_statusdata['status_frames'] / total_frames
						snapshot_statusdata['status_frames_percent'] = week_percent


# deprecated stuff:


def save_csv(self):
	headers = ['date','step','status','frames', 'percent_frames', 'shotcount']
	csv_rows = []
	CHART_CACHE = []
	CHART_LIGHT = []
	CHART_RENDER = []
	for date in sorted(self.data):
		data = self.data[date]
		CHART_LIGHT.append(['', date, '', date])
		CHART_RENDER.append(['', date, '', date])
		CHART_CACHE.append(['', date, '', date])
		for row in data:
			#if row.get('_PLACEHOLDER')
			csv_rows.append([row.get(x) for x in ('_STEP','_STATUS','status_frames',
		                                          'status_percent_frames',
		                                          'status_entity_count')])
			csv_rows[-1].insert(0, date)


			if row['_STEP'] == 'cache_anim':
				if row['_STATUS'] == 'WORK':
					CHART_CACHE[-1][0] = row['status_entity_count']
				if row['_STATUS'] == 'DONE':
					CHART_CACHE[-1][2] = row['status_entity_count']


			if row['_STEP'] == 'light':
				if row['_STATUS'] == 'WORK':
					CHART_LIGHT[-1][0] = row['status_entity_count']
				if row['_STATUS'] == 'DONE':
					CHART_LIGHT[-1][2] = row['status_entity_count']


			if row['_STEP'] == 'render':
				if row['_STATUS'] == 'WORK':
					CHART_RENDER[-1][0] = row['status_entity_count']
				if row['_STATUS'] == 'DONE':
					CHART_RENDER[-1][2] = row['status_entity_count']


	print 'CACHE_ANIM'
	for x in CHART_CACHE:
		print '\t'.join(map(str,x))

	print 'LIGHT'
	for x in CHART_LIGHT:
		print '\t'.join(map(str,x))

	print 'RENDER'
	for x in CHART_RENDER:
		print '\t'.join(map(str,x))


# RESULT['tasks_by_step']['anim'].pop('_step_shots')
# RESULT['tasks_by_step']['anim']['tasks_by_status']['apr'].pop('_status_sequences')
# RESULT['tasks_by_step']['anim']['tasks_by_status']['apr'].pop('_status_shots')
# RESULT['tasks_by_step']['anim']['tasks_by_status']['apr'].pop('tasks')



##	if entity_type=='Shot':
##
##		counts = {}
##		for step, by_status in data.items():
##			frames = sum([x['frames'] for x in by_status.values()])
##			counts[step] = frames
##			for status, entry in by_status.items():
##				entry['percent'] =  round((100.0 * float(entry['frames'])/float(total_frames)), 2)
##				seqs = [s['seqname'] for s in entry['entities']]
##				entry['sequences'] = sorted(set(seqs))
##		print 'ShotStatus C', round(time.time()-tmx, 3)
##
##
##	result = EntityData(data = data,
##                        looks_correct = all([c==counts.values()[0] for c in counts.values()]),
##                        total_shotfuckers = total_shots,
##                        total_framefuckers = total_frames)

##	def _make_placeholder(self, step, entity):
##		placeholder = entity.copy()
##		placeholder['entity_id'] = placeholder.pop('id')
##		placeholder.update({'step': step, 'status': 'wtg', 'placeholder': True})
##		return placeholder