#weekly_qshot4_2017-01-01
import time

import MySQLdb
import MySQLdb.cursors
import database_config

import qshot
from qshot import sdict, odict
from qshot.config_tasks import get_steps3, get_statuses

DEFAULT_IGNORE = {'elias': {'Shot': ['q501.0', 'q504.0', 'q505.0', 'q666.6', 'q701.0',
                                     'q901.0', 'q902.0', 'q903.0', 'xAnimatic 1'],
                            'shot_steps': ['animatic', 'editorial'],
                            }
                  }
TOTAL_FRAMES = 107014 # elias debug




def _timing(func):
	def wrapper(*args, **kwargs):
		name = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		print '%s: %s seconds' % (name, round(time.time()-tm, 3))
		return result
	return wrapper

class ShotStatus(object):
	def __init__(self, projectname, total_frames=None, ignore=None,
	             ignore_types=None, ignore_steps=None, assume_length=None,
	             database = ''):

		tm = time.time()
		self._query = ShotQuery(projectname, database)
		print 'ShotStatus query: %s sec, %s tasks/%i linked entities' \
			  % ( round(time.time()-tm, 3), len(self._query.tasks), len(self._query.entities))

		self._steps = self._get_steps(projectname)
##		tasks_by_step = odict()
##		for step in self._steps:
##			tasks_by_step[step] = StepEntry(self._make_dict('step'))
##			tasks_by_step[step]._STEP = step

		RESULT = dict(tasks_by_step = dict((st, self._make_dict('step')) for st in self._steps),
		              total_frames = 0,
		              total_bid_days = 0,
		              total_days_adjust = 0,
		              total_worked = 0)
		self.__dict__.update(RESULT)

		self.error_messages = []
		self._projectname = projectname

		self._tasks_by_entity_id = dict((e['id'], {'entity': e, 'tasks': {}})
	                              for e in self._query.entities)
		for t in self._query.tasks:
			self._tasks_by_entity_id[t['entity_id']]['tasks'][t['step']] = t


		# Set tasks with no status to 'wtg' and create placeholders for missing tasks
		self._cleanup_tasks()

		self._rearrange_dict()
		self._final_calculations()

		self.result = RESULT
		self.total_entity_count = len(self._query.entities)

	def __getitem__(self, key):
		return self.__dict__[key]
	def __setitem__(self, key, value):
		self.__dict__[key] = value


	@_timing
	def _cleanup_tasks(self):
		"""Set tasks with no status to 'wtg' and create placeholders for missing tasks"""
		for t in self._query.tasks:
			if t['status'] in (None,''):
				# pretend that status on tasks with *no* status is 'wtg'
				t['status'] = 'wtg'

		for ent_id, data in self._tasks_by_entity_id.items():
			for step in self._steps:
				if step not in data['tasks'].keys():
					placeholder = data['entity'].copy()
					placeholder['entity_id'] = placeholder.pop('id')
					placeholder.update({'step': step, 'status': 'wtg', 'placeholder': True})
					data['tasks'][step] = placeholder


	@_timing
	def _rearrange_dict(self):
		RESULT = self
		for shot_id, data in self._tasks_by_entity_id.items():
			for step, task in data['tasks'].items():
				step_entry = RESULT['tasks_by_step'][step]
				step_entry['_STEP'] = step
				step_entry['_step_shots'].append(data['entity'])
				step_entry['step_frames1'] += data['entity']['cut_duration']
				RESULT['total_frames'] += data['entity']['cut_duration']

				status = task['status']
				if status not in RESULT['tasks_by_step'][step]['tasks_by_status']:
					step_entry['tasks_by_status'][status] =  self._make_dict('status')

				status_entry = step_entry['tasks_by_status'][status]
				status_entry['_STEP'] = step
				status_entry['_STATUS'] = status
				status_entry['tasks'].append(task)
				status_entry['_status_shots'].append(data['entity'])

				seqname = data['entity']['seqname']
				status_entry['_status_sequences'].setdefault(seqname, {'seq_worked':[],
			                                                          'seq_days_adjust':[],
			                                                          'seq_bid_days':[]})
				# fuck, cant just add up values omn shost - must go through seqs
				seq_entry = status_entry['_status_sequences'][seqname]
				for k in ('cut_duration', 'bid_days', 'days_adjust', 'worked'):
					if task.get(k) is not None:
						if k=='cut_duration':
							status_entry['status_frames'] += task['cut_duration']
						else:
							# this is ugly, but have to be prepared for different values
							seq_entry['seq_'+k].append(task[k])
			#RESULT['total_frames'] += task['cut_duration']

		# Just checking to see if we get the correct framenumber
		RESULT['total_frames'] = RESULT['total_frames'] / 11
#		assert RESULT['total_frames'] == TOTAL_FRAMES

		# The total_frames calculation broke when we ommited steps we dont want
		# Deal with later
		del(self.tasks_by_step['animatic'], self.tasks_by_step['editorial'])

	@_timing
	def _final_calculations(self):
		RESULT = self
		# Get total frame number by summing up shots
		total_frames = sum([x['cut_duration'] for x in self._query.entities if x['cut_duration']])

		# Compare the result when summing task entries, just to be on the safe side
		assert RESULT['total_frames'] == total_frames, "total_frames"

		sum_per_step_status = dict((x[4:],{}) for x in self._make_dict('sum').keys())
		for step, step_entry in RESULT['tasks_by_step'].items():
			assert step_entry['step_frames1'] == total_frames, "total_frames"

			for status, status_entry in step_entry['tasks_by_status'].items():
				# bid/adjust/worked is stored by sequence, with one number
				# for each shot. This must be combined into a single value, since
				# we're calculating on a per seq basis. In the future, we'll
				# do somethimg smarter
				self._set_status_numbers_per_seq(status_entry)

				# Now that we have calculated totals per seq, combine that
				# to get the totals for this step
				for seqname, seqnumbers in status_entry['_status_sequences'].items():
					for k in ['bid_days', 'days_adjust', 'worked']:
						status_entry['status_'+k] += seqnumbers['total_values']['seq_'+k]

				# Make list of shortened seqnames
				status_entry['_status_seqnames']      =  sorted(status_entry['_status_sequences'].keys())
				status_entry['status_seqnames_short'] =  map(shorten_seqname, status_entry['_status_seqnames'])
				status_entry['status_entity_count']   =  len(status_entry['_status_shots'])
				status_entry['status_entity_ids']     =  [x['id'] for x in status_entry['_status_shots']]

				# Add status values to step entry. This will give us the total values per step
				step_entry['step_entity_count']  += status_entry['status_entity_count']
				step_entry['step_bid_days']       += status_entry['status_bid_days']
				step_entry['step_days_adjust']    += status_entry['status_days_adjust']
				step_entry['step_frames2']        += status_entry['status_frames']
				step_entry['step_entity_ids']     += status_entry['status_entity_ids']

##			step_entry[status+'2'] = StatusEntry(status_entry)
##			RESULT['tasks_by_step'][step] = StepEntry(step_entry)

##				def _set_combined_status_numbers(status_entry):
##					status_entry
##
##				# bid/adjust/worked is stored for each sequence, and then for each shot.
##				# The shot values need to be combined into a single value per seq,
##				# since we're calculating on a per seq basis
##				_set_status_numbers_per_seq(status_entry)
##
##				_set_combined_status_numbers(status_entry)

	def _set_status_numbers_per_seq(self, status_entry):
		"""
		The bid/adjust/worked values are stored by sequence, with one number
		for each shot. This must be combined into a single value, since
		we're calculating on a per-seq basis. In the future, we'll
		do something smarter"""

		status_entry
		for seqname, seqnumbers in status_entry['_status_sequences'].items():
			seqnumbers['total_values'] = seqnumbers.copy()
			for k in ['seq_bid_days', 'seq_days_adjust', 'seq_worked']:
				if len(set(seqnumbers[k])) > 1:
					seqnumbers_sorted = sorted(set(seqnumbers[k]))
					seqnumbers_str = ', '.join(map(str, seqnumbers_sorted))

					msg = ("Multiple '%s' values on %s/%s/%s: %s" \
				           % (k, seqname, status_entry['_STEP'], status_entry['_STATUS'], seqnumbers_str))
					self.error_messages.append(msg)
					print msg

					# For `days_adjust` and `bid_days`, use the lowest none-zero value.
					# For worked, use highest value. It's better to get wrong numbers
					# that make it look like we're overdue than the other way around.
					if k=='seq_days_worked':
						seqnumbers['total_values'][k] = seqnumbers_sorted[-1]
					else:
						seqnumbers['total_values'][k] = [x for x in seqnumbers_sorted if x != 0][0]
				else:
					seqnumbers['total_values'][k] = seqnumbers[k][0] if seqnumbers[k] else 0


	def _make_dict(self, prefix):
		dct = {
	           '_' + prefix + '_shots': [],
	           '_' + prefix + '_sequences': {},
	           '_' + prefix + '_seqnames': [],
	           prefix + '_seqnames_short': [],
	           prefix + '_entity_count': 0,
	           prefix + '_entity_ids': [],
	           prefix + '_bid_days': 0,
	           prefix + '_days_adjust': 0,
	           prefix + '_worked': 0,
	           prefix + '_percent_status': 0,
	           prefix + '_percent_bid': 0,
	           prefix + '_percent_worked': 0,
	           prefix + '_percent_frames': 0,}

		if prefix=='step':
			dct['tasks_by_status'] = {}
			dct['step_frames1'] = 0
			dct['step_frames2'] = 0
		else:
			dct['tasks'] = []
			dct['status_frames'] = 0
		return dct

##	def _make_placeholder(self, step, entity):
##		placeholder = entity.copy()
##		placeholder['entity_id'] = placeholder.pop('id')
##		placeholder.update({'step': step, 'status': 'wtg', 'placeholder': True})
##		return placeholder


	def _get_steps(self, projectname):
		steps = get_steps3('Shot', projectname)
		ignore = DEFAULT_IGNORE.get(projectname,{}).get('Shot'.lower()+'_steps',[])
		#steps = [st for st in steps if st.code not in ignore]
		steps = sorted(steps, key=lambda st: st.weight)
		return [st.code for st in steps]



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
"""
{'tasks_by_step': {'anim': {'step_bid_days': 0,
							'step_days_adjust': 0,
							'step_frames': 106994,
							'step_percent_bid': 0,
							'step_percent_frames': 0,
							'step_percent_status': 0,
							'step_percent_worked': 0,
							'step_sequences': {},
							'_step_shots': [{'cut_duration': 87,
											'id': 26651,
											'seqname': 'q040.0'},
											***
										  ],
							'step_worked': 0,
							'tasks_by_status': {'apr': {'status_bid_days': 0,
														'status_days_adjust': 0,
														'status_frames': 16932,
														'status_percent_bid': 0,
														'status_percent_frames': 0,
														'status_percent_status': 0,
														'status_percent_worked': 0,
														'_status_sequences': {'q002.0': {'seq_bid_days': [17.65, 17.65, 17.65, 17.65],
																						'seq_days_adjust': [0.0, 0.0, 7.0, 7.0],
																						'seq_worked': [24.15, 24.15, 24.15, 24.15]},
																						***
																			}
														 '_status_shots': [{'cut_duration': 67L, 'id': 26781L, 'seqname': 'q013.0'},
																			{'cut_duration': 157L, 'id': 26942L, 'seqname': 'q016.8'},
																		  ***
																		  ],
														'status_worked': 0,
														'tasks': [{'bid_days': 25.52,
																   'cut_duration': 67,
																   'days_adjust': None,
																   'entity_id': 26781,
																   'seqname': 'q013.0',
																   'shotname': 'q013.0_s035.0',
																   'status': 'apr',
																   'step': 'anim',
																   'worked': 12.27},
"""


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


class _Query(object):
	def __init__(self, projectname, ignore=qshot.NULL, lazy=False):
		self.projectname = projectname
		if ignore is qshot.NULL:
			self.ignore = DEFAULT_IGNORE.get(projectname,{}).get('Shot',[])
		else:
			self.ignore = ignore
		self.querystr_tasks, self.querystr_entities = self.get_queries(projectname)
		if not lazy:
			self.execute()

	def execute(self):
		self.entities = _execute_query(self.querystr_entities)
		self.tasks    = _execute_query(self.querystr_tasks)
		self.tits = self.tasks[:666] # debug, so that we can see contents in WingIDE Stack Data panel


def _execute_query(querystr):
	db = MySQLdb.connect(host = database_config.mysql_hostname,
                         port = database_config.mysql_port,
                         user = database_config.mysql_user,
                         passwd = database_config.mysql_password,
                         db = database_config.db_name,
                         cursorclass=MySQLdb.cursors.DictCursor)
	cursor = db.cursor()
	cursor.execute(querystr)
	result = cursor.fetchall()
	cursor.close()
	return list(result)


class ShotQuery(_Query):
	def get_queries(self, projectname):
		querystr_tasks = """
		    SELECT Shot.id AS entity_id, Shot.code AS shotname, Shot.seqname, Shot.cut_duration,
		           Task.step, Task.status, Task.bid_days, Task.days_adjust, Task.worked
	               FROM Shot
	               LEFT OUTER JOIN Task ON Shot.id = Task.shot_id
	               WHERE Shot.retired = 0
	                   AND (Shot.status !='omt' OR Shot.status IS NULL)
	                   AND Task.retired = 0
	                   AND Task.projectname = '%s'
	                   AND Task.link_type = 'Shot'
	                   AND Task.step NOT IN ('animatic','convert','editorial','stbrd_1','edit_1')
	                   GROUP BY Shot.id, Task.step, Task.status
	                   ORDER BY Shot.code, Task.step"""
		ignorestring = ''
		if self.ignore:
			ignores =  "', '".join(self.ignore)
			ignorestring += " AND Shot.seqname NOT IN ('%s') " % ignores
			querystr_tasks = querystr_tasks.replace('retired = 0',
			                                        'retired = 0 '+ignorestring)

		querystr_all = ("SELECT id, seqname, cut_duration from Shot where retired=0" +\
		                " AND (Shot.status !='omt' OR Shot.status IS NULL)"
		                " AND projectname='%s' ") % projectname
		return querystr_tasks % projectname, querystr_all



def _asset_query(ignore, ignore_types, projectname):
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


def _combo__get_entities(entity_type, projectname, ignore_asset_types):
	if entity_type=='Shot':
		entities = _execute_query(('SELECT code FROM Sequence where projectname="%s" '
		                          'AND retired=0 '
		                          'ORDER BY code') % projectname)
	else:
		if ignore_asset_types:
			entities = _execute_query(('SELECT type FROM Asset where projectname="%s" '
			                          'AND retired=0 GROUP BY type ORDER BY type') % projectname)
		else:
			entities = _execute_query(('SELECT code FROM Asset where projectname="%s" '
			                          'AND retired=0 ORDER BY code') % projectname)
	return entities



def READER_getShotRowCode(status, step, status_config, step_config):
	"""
	The `code` value is {step.weight}_{status.weight} - eg 12_02, 07_11
	this is just a cheap hack to ensure correct sorting, since Qshot is
	stupid and always defaults to sorting by the code value
	"""
	code = ''
	if step in (None,'-1') and status in (None,'-1'):
		code = '00_00'
	elif step in (None,'-1', ''):
		code = '00_%02d' % status_config[status]
	elif status in (None,'-1', ''):
		code = '%02d_00' % step_config[step]['weight']
	else:
		try:
			code = '%02d_%02d' % (step_config[step]['weight'],
		                          status_config[status])
		except KeyError:
			try:
				code = '%02d_666' % step_config[step]['weight']
			except:
				code = '666_666'
	return code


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

if False:
	# The following is a joke. The Swede thinks oneliners are bad

	# WRONG:
	count_str = ', '.join(sorted(set(map(str, count[k]))))

	#-----------------------------------------------------

	# Better, but still too condensed
	count_str = []
	float_to_string = map(str, count[k])
	remove_duplicates = set(float_to_string)
	sorted_values = sorted(remove_duplicates)
	count_str = ', '.join(sorted_values)

	#-----------------------------------------------------

	# Oficially approved Qvisten way
	float_to_string = []
	for floatvalue in count[k]:
		float_to_stringa.append(str(floatvalue))

	remove_duplicates = []
	for value in float_to_stringa:
		if value not in remove_duplicates:
			remove_duplicates.append(value)

	sorted_values = sorted(remove_duplicates)

	count_str = sorted_values[0]
	for value in sorted_values[1:]:
		count_str += ', '+value


def main():
	import qshot.lib.prettytable
	statuses = dict((x.code, x.name) for x in get_statuses('Task','elias'))
##	print statuses
	table = qshot.lib.prettytable.PrettyTable(
	    ['step','status','shot_count','frames','bid','adjust','worked'])
	for h in table._field_names:
		table.align[h] = 'r'

	piss = ShotStatus('elias')
	project_statuses = [x.code for x in get_statuses('Task', 'elias')]
	rows = []
	for step in piss._steps:
		if step not in ('anim','light','render'):
			continue
		stepdata = piss['tasks_by_step'].get(step)
		if stepdata:
			for status in project_statuses:
				if status in stepdata['tasks_by_status']:
					statusdata = stepdata['tasks_by_status'][status]
					#print ('{step:>10} / {status:<5} / frames: {frames:>6}'
					#       '  bid: {bid:>4}  adjust: {adjust:>4} '
					#	   ' worked: {worked:>4}').format(step=step, status=status,
					#                                   frames = statusdata['status_frames'],
					#                                   bid = round(statusdata['status_bid_days'],2),
					#                                   adjust = round(statusdata['status_days_adjust'],2),
					#                                   worked = round(statusdata['status_worked'],2))
					table.add_row([step, statuses[status],
					               statusdata['status_entity_count'],
					               statusdata['status_frames'],
					               round(statusdata['status_bid_days'],2),
					               round(statusdata['status_days_adjust'],2),
					               round(statusdata['status_worked'],2)])
				else:
					print 'status no',status
			table.add_row(['', '',
		                   stepdata['step_entity_count'],
		                   stepdata['step_frames1'],
		                   round(stepdata['step_bid_days'],2),
		                   round(stepdata['step_days_adjust'],2),
		                   round(stepdata['step_worked'],2)])
			table.add_row(['','','','','','',''])
	print table

	import pprint
	from qshot import Path
	outdir = r'c:\qvisten_pipeline\qshot-dev\qshot\apps\taskstatus'
	data = piss.__dict__.copy()
	del(data['_query'], data['_tasks_by_entity_id'], data['result'])
	for step, stepdata in data['tasks_by_step'].items():
		[stepdata.pop(k) for k in stepdata.keys() if k.startswith('_')]
		#del(stepdata['_step_shots'])
		for status, statusdata in stepdata['tasks_by_status'].items():
			[statusdata.pop(k) for k in statusdata.keys() if k.startswith('_')]
			##del(statusdata['tasks'])
			#del(statusdata['_status_sequences'], statusdatap['_status_shots'])

	cachefile = Path(outdir + r'\taskstatus.pcl')
	if database_config.db_name != 'qshot4':
		cachefile = Path(outdir + r'\taskstatus_%s.pcl' % database_config.db_name)
	cachefile.write(data, pickle=True)
	##Path(outdir + r'\taskstatus.py').write('TASKS=%s'%pprint.pformat(data))


if __name__=='__main__':
	main()