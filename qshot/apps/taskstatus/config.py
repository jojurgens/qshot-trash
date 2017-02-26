DEFAULT_IGNORE = {'elias': {'Shot': ['q501.0', 'q504.0', 'q505.0', 'q666.6', 'q701.0',
                                     'q901.0', 'q902.0', 'q903.0', 'xAnimatic 1'],
                            'shot_steps': ['animatic', 'editorial'],
                            }
                  }
TOTAL_FRAMES = 107014 # elias debug

DATABASE_SNAPSHOTS = {
    8: 'Tuesday 2017-02-21',
    7: 'Tuesday 2017-02-14',
    5: 'Sunday 2017-02-05',
    4: 'Sunday 2017-01-29',
    3: 'Sunday 2017-01-22',
    2: 'Sunday 2017-01-15',
    1: 'Sunday 2017-01-08',
    0: 'Sunday 2017-01-01',
}

def _timing(func):
	def wrapper(*args, **kwargs):
		name = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		print '%s: %s seconds' % (name, round(time.time()-tm, 3))
		return result
	return wrapper



def _getShotRowCode(status, step, status_config, step_config):
	"""
	The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
	this is just a cheap hack to ensure correct sorting, since Qshot is
	stupid and always defaults to sorting by the code value
	"""
	code = ''
	if step in (None,'-1') and status in (None,'-1'):
		code = '00_000'
	elif step in (None,'-1', ''):
		code = '00_%03d' % status_config[status]['weight']
	elif status in (None,'-1', ''):
		code = '%02d_00' % step_config[step]['weight']
	else:
		try:
			code = '%02d_%03d' % (step_config[step]['weight'],
		                          status_config[status])
		except KeyError:
			try:
				code = '%02d_666' % step_config[step]['weight']
			except:
				code = '666_666'
	return code

def _get_status_weights(entity_type):
	import qshot.config_tasks as config_tasks
	step_config = config_tasks.STEPS3[entity_type]
	statusWeights = dict((st.code, st.weight) \
                         for st in config_tasks.get_statuses('Task', '',  ''))
	# tweak the status weights for better sorting in gui
	statusWeights.update({'omt':    0,
                          'wtg':    1,
                          'rdy':    2,
                          'ip':     2,
                          'rej':   90,
                          'view':  91,
                          'rev':  101,
                          'rej':  100,
                          'apr':  102,
                          'wish': 102,
                          'fin':  103,
                          'NONE': 113,
                          'WORK': 114,
                          'DONE': 115})
	return statusWeights


def shorten_seqname(seq):
	"""Hacky way of reducing seqname to int or float - eg q016.5 > 16.5"""
	if not seq or 'kill' in seq.lower() or 'delete' in seq.lower():
		return ''
	if seq=='08_a-team':
		return '8'
	if seq=='09_tree_trunk':
		return '9'
	if not seq.endswith('.0'):
		try:
			seq = float(seq[1:])
		except:
			print 'FAIL', seq
	else:
		seq = int(seq[1:4])
	return str(seq)


def __asset_query(ignore, ignore_types, projectname):
	query = """SELECT Asset.id, Asset.type, Asset.code, Task.step, Task.status
	           FROM Asset
	           LEFT OUTER JOIN Task ON Asset.id = Task.Asset_id
	           WHERE Asset.retired = 0
	               AND Task.retired = 0
	               AND Task.projectname = '%s'
	               AND Task.link_type = 'Asset'
	               GROUP BY Asset.id, Task.step, Task.status
	               ORDER BY Asset.code, Task.step"""

	ignorestring = ''
	if ignore:
		ignores =  "', '".join(ignore)
		ignorestring += " AND Asset.code NOT IN ('%s') " % ignores
		query = query.replace('retired = 0', 'retired = 0 '+ignorestring)

	ignoretypesstring = ''
	if ignore_types:
		ignores =  "', '".join(ignore_types)
		ignoretypesstring += " AND Asset.type NOT IN ('%s') " % ignores
		query = query.replace('retired = 0', 'retired = 0 '+ignoretypesstring)

	all_records = _execute_query(("SELECT id, type from Asset where retired=0 "+\
	                             ignorestring + ignoretypesstring+\
	                             "AND projectname='%s' ")% projectname)

	result = _execute_query(query  % projectname)
	return query, result, all_records



def doGroupColSummary(columnNames, ROWDATA, columnList=None):
	result = {}
	if len(ROWDATA) < 2:
		return {}
	sourcedata = ROWDATA[0]['id']._rowSourceData

	sum_columns = ['bid_days','days_adjust','worked',
	               'too_much','frames', 'entities']
	result.update(dict((x,0) for x in sum_columns))
	for k in sum_columns:
		if k in ROWDATA[0]:
			numbers = [row[k].value for row in ROWDATA
			           if row[k].value and row['status'].value not in ('NONE','WORK','DONE')]
			value = sum(numbers)
			#if (value > 99.5 and value < 100) or (value > 100 and value < 101):
			#	value = 100
			if value != 0:
				result[k] = _float_to_int(value)

##	count_columns = ['entity_ids']
##	result.update(dict((x,0) for x in count_columns))
##	for k in count_columns:
##		if k in ROWDATA[0]:
##			result[k] = k
	return result


def model_doGroupColSummary(columnNames, ROWDATA):
	result = {}
	if len(ROWDATA) < 2:
		return {}
	sourcedata = ROWDATA[0]['id']._rowSourceData
	# this is too hard. aassets are lazy
	if sourcedata['entity_type']=='Shot' and sourcedata['projectname']=='solan3':
		result = dict((x,0) for x in CONFIG.SOLAN3_PUPPET_COUNT)
		for k in result.keys():
			result[k] = len([k for row in ROWDATA if row[k].value])
			if not result[k]:
				result[k] = ''
	elif 'bid_days' in columnNames:
		for k in ('bid_days','days_adjust','worked','remaining'):
			result[k] = sum([x[k].value for x in ROWDATA if x[k ].value])
			result[k] = round(result[k], 1)
	return result



def _float_to_int(value, ndigits=1):
	"""If float is between 0 and 1 - or 99 and 100, return rounded float. Otherwise, return int"""
	#	if (value > 99.5 and value < 100) or (value > 100 and value < 101):
	#		value = 100
	if (value > 0 and value < 1)\
	   or (value > 99.5 and value < 100):
		return round(value, ndigits)
	return int(value)


# deprecated stuff:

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