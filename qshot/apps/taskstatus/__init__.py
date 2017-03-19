
# deprecated stuff:
##
##
##	def save_csv(self):
##		headers = ['date','step','status','frames', 'percent_frames', 'shotcount']
##		csv_rows = []
##		CHART_CACHE = []
##		CHART_LIGHT = []
##		CHART_RENDER = []
##		for date in sorted(self.data):
##			data = self.data[date]
##			CHART_LIGHT.append(['', date, '', date])
##			CHART_RENDER.append(['', date, '', date])
##			CHART_CACHE.append(['', date, '', date])
##			for row in data:
##				#if row.get('_PLACEHOLDER')
##				csv_rows.append([row.get(x) for x in ('_STEP','_STATUS','status_frames',
##				                                      'status_percent_frames',
##				                                      'status_entity_count')])
##				csv_rows[-1].insert(0, date)
##
##
##				if row['_STEP'] == 'cache_anim':
##					if row['_STATUS'] == 'WORK':
##						CHART_CACHE[-1][0] = row['status_entity_count']
##					if row['_STATUS'] == 'DONE':
##						CHART_CACHE[-1][2] = row['status_entity_count']
##
##
##				if row['_STEP'] == 'light':
##					if row['_STATUS'] == 'WORK':
##						CHART_LIGHT[-1][0] = row['status_entity_count']
##					if row['_STATUS'] == 'DONE':
##						CHART_LIGHT[-1][2] = row['status_entity_count']
##
##
##				if row['_STEP'] == 'render':
##					if row['_STATUS'] == 'WORK':
##						CHART_RENDER[-1][0] = row['status_entity_count']
##					if row['_STATUS'] == 'DONE':
##						CHART_RENDER[-1][2] = row['status_entity_count']
##
##
##		print 'CACHE_ANIM'
##		for x in CHART_CACHE:
##			print '\t'.join(map(str,x))
##
##		print 'LIGHT'
##		for x in CHART_LIGHT:
##			print '\t'.join(map(str,x))
##
##		print 'RENDER'
##		for x in CHART_RENDER:
##			print '\t'.join(map(str,x))






##class StepEntry(object):
##	def __init__(self, data):
##		self.__dict__ = data
##
##	def __repr__(self):
##		return "<StepEntry(%s) at {address}>" % self._STEP
##
##class StatusEntry(StepEntry):
##	def __init__(self, data):
##		self.__dict__ = data
##
##	def __repr__(self):
##		return "<StatusEntry(%s/%s) at {address}>" % (self._STATUS, self._STEP)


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