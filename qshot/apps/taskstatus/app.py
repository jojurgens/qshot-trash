import time

import MySQLdb
import MySQLdb.cursors
import database_config

import qshot
from qshot import sdict
from qshot.config_tasks import get_steps3

DEFAULT_IGNORE = {'elias': {'Shot': ['q501.0', 'q504.0', 'q505.0', 'q666.6', 'q701.0',
                                     'q901.0', 'q902.0', 'q903.0', 'xAnimatic 1'],
                            'shot_steps': ['animatic', 'editorial', 'layout'],
                            }
                  }
TOTAL_FRAMES = 107014 # elias debug

class EntityData(sdict):
	pass

def get_steps(entity_type, projectname):
	steps = get_steps3(entity_type, projectname)
	ignore = DEFAULT_IGNORE.get(projectname,{}).get(entity_type.lower()+'_steps',[])
	#steps = [st for st in steps if st.code not in ignore]
	steps = sorted(steps, key=lambda st: st.weight)
	return [st.code for st in steps]


def shotcount(entity_type, projectname, total_frames=None, ignore=None,
              ignore_types=None, ignore_steps=None):
	steps = get_steps(entity_type, projectname)

	# sqlalchemy fucks this up cause of SELECT... FROM Shot, Task
	tm = time.time()
	if entity_type=='Asset':
		query = AssetQuery(projectname)
	else:
		# Get shots and shot tasks
		query = ShotQuery(projectname)
	print 'shotcount query: %s sec, %s tasks/%i linked entities' \
	      % ( round(time.time()-tm, 3), len(query.tasks), len(query.entities))

##	shots_and_steps, all_known_steps, row = {}, [], None
##	for row in query.entities:
##		shots_and_steps.setdefault(row['code'], {'shot': row, 'steps': []})
##		#if row['step'] not in ('FIST','FUCK'):
##		shots_and_steps[row['code']]['steps'].append(row['step'])
##		all_known_steps.append(row['step'])
##	del(row)
##	all_known_steps = list(set(all_known_steps))

	# For each entity, create placeholders for tasks that dont exist
	#fake_tasks = []
	#shot, default_step, tiss = None, None, None

	tasks_by_entity_id = dict((e['id'], {'entity': e, 'tasks': {}}) for e in query.entities)
	for t in query.tasks:
		if t['status'] in (None,''):
			# pretend that status on tasks with *no* status is 'wtg'
			t['status'] = 'wtg'
		tasks_by_entity_id[t['entity_id']]['tasks'][t['step']] = t
	del(t)

	for ent_id, data in tasks_by_entity_id.items():
		for step in steps:
			if step not in data['tasks'].keys():
				# make a placeholder task for required step
				placeholder = data['entity'].copy()
				placeholder['entity_id'] = placeholder.pop('id')
				placeholder.update({'step': step, 'status': 'wtg', 'placeholder': True})
				data['tasks'][step] = placeholder
				del(placeholder)
		del(step)
	del(ent_id, data)

##	for ent in query.entities:
##		shot_steps = shots_and_steps[shot]
##		if len(shot_steps['steps']) != len(all_known_steps):
##			for default_step in all_known_steps:
##				if default_step not in shot_steps['steps']:
##					tiss =  shot_steps['shot'].copy()
##					tiss['step'] = default_step
##					tiss['status'] = 'wtg'
##					fake_tasks.append(tiss)
##	del(shot, default_step)
##	result.extend(fake_tasks)

	def make_dict(prefix):
		dct = {
		       '_' + prefix + '_shots': [],
		       '_' + prefix + '_sequences': {},
		       prefix + '_frames': 0,
		       prefix + '_bid_days': 0,
		       prefix + '_days_adjust': 0,
		       prefix + '_worked': 0,
		       prefix + '_percent_status': 0,
		       prefix + '_percent_bid': 0,
		       prefix + '_percent_worked': 0,
		       prefix + '_percent_frames': 0,}
		if prefix=='step':
			dct['tasks_by_status'] = {}
		else:
			dct['tasks'] = []
		return dct

	RESULT = {'tasks_by_step': dict((st, make_dict('step')) for st in steps),
	          'total_frames': 0,
	          'total_bid_days': 0,
	          'total_days_adjust': 0,
	          'total_worked': 0,}

	def rearrange_dict():
		for shot_id, data in tasks_by_entity_id.items():
			for step, task in data['tasks'].items():
				step_entry = RESULT['tasks_by_step'][step]
				step_entry['_STEP'] = step
				step_entry['_step_shots'].append(data['entity'])
				step_entry['step_frames'] += data['entity']['cut_duration']
				RESULT['total_frames']  += data['entity']['cut_duration']

				status = task['status']
				if status not in RESULT['tasks_by_step'][step]['tasks_by_status']:
					step_entry['tasks_by_status'][status] =  make_dict('status')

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
		RESULT['total_frames'] = RESULT['total_frames'] / 11
		assert RESULT['total_frames'] == TOTAL_FRAMES
	rearrange_dict()
	rearrange_dict

	"""
##	import sys
##	sys.path.append(r'C:\qvisten_pipeline\qshot\external')
##	sys.path.append(r'C:\qvisten_pipeline\qshot-dev\external')
##	from objbrowser import browse
##	browse(RESULT)


##	data = {}
##	shots = {}
##	found_tasks_on = []
##	tmx = time.time()
##	for row in result:
##		row['id'] = int(row['id'])
##		step, status = row['step'].lower(), row['status']
##		if not status:
##			status = 'wtg'
##		data.setdefault(step, {})
##		data[step].setdefault(status, {'entities':[], 'frames':0})
##		data[step][status]['entities'].append(row)
##		if entity_type=='Shot' and row['cut_duration']:
##			row['cut_duration'] = int(row['cut_duration'])
##			data[step][status]['frames'] += row['cut_duration']
##		found_tasks_on.append((step, row['id']))
##		shots[row['code']] = row
##	print 'shotcount A', round(time.time()-tmx, 3)

##	total_shots = len(all_records)
	"""


	error_messages = []
	def final_calculations(RESULT):
		# Get total frame number by summing up shots
		total_frames = sum([x['cut_duration'] for x in query.entities if x['cut_duration']])

		# Compare the result when summing task entries, just to be on the safe side
		assert RESULT['total_frames'] == total_frames, "total_frames"

		sum_per_step_status = dict((x[4:],{}) for x in make_dict('sum').keys())
		for step, stepdata in RESULT['tasks_by_step'].items():
			assert stepdata['step_frames'] == total_frames, "total_frames"
			for status, status_data in stepdata['tasks_by_status'].items():

				def _set_status_numbers_per_seq(status_data):
					"""
					Hello, next person who has to do this. See if you can figure out
					what I'm doing here (hint: its's all because the shots all have
					the SAME bid/adjust/worked values as the sequence)"""

					status_data
					for seqname, seqnumbers in status_data['_status_sequences'].items():
						# bid/adjust/worked is stored by se2quence, with one number
						# for each sho. This must be combined into a single value, since
						# we're calculating on a per seq basis. In the future, we'll
						# do somethimg smarter
						seqnumbers['total_values'] = seqnumbers.copy()
						for k in ['seq_bid_days', 'seq_days_adjust', 'seq_worked']:
							if len(set(seqnumbers[k])) > 1:
								seqnumbers_sorted = sorted(set(seqnumbers[k]))
								seqnumbers_str = ', '.join(map(str, seqnumbers_sorted))

								msg = ("Multiple '%s' values on %s/%s/%s: %s" \
									   % (k, seqname, step, status, seqnumbers_str))
								error_messages.append(msg)
								print msg

								# For days_adjust and bid_days, use the lowest none-zero value.
								# For worked, use highest value. It's better to get wrong numbers
								# that make it look like we're overdue than the other way around.
								if k=='seq_days_worked':
									seqnumbers['total_values'][k] = seqnumbers_sorted[-1]
								else:
									seqnumbers['total_values'][k] = [x for x in seqnumbers_sorted if x != 0][0]
							else:
								seqnumbers['total_values'][k] = seqnumbers[k][0] if seqnumbers[k] else 0

					# Now that we have calulated totals per seq, combine that
					# to get the totals for this step
					for seqname, seqnumbers in status_data['_status_sequences'].items():
						for k in ['bid_days', 'days_adjust', 'worked']:
							status_data['status_'+k] += seqnumbers['total_values']['seq_'+k]

					# Make list of shortened seqnames
					status_data['_seqnames'] =  sorted(status_data['_status_sequences'].keys())
					status_data['_seqnames_short'] =  map(shorten_seqname, status_data['_seqnames'])
					seqnames

				def _set_combined_status_numbers(status_data):
					status_data

				# bid/adjust/worked is stored for each sequence, and then for each shot.
				# The shot values need to be combined into a single value per seq,
				# since we're calculating on a per seq basis
				_set_status_numbers_per_seq(status_data)

				_set_combined_status_numbers(status_data)
		total_frames
	final_calculations(RESULT)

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

	# Calculate percentages per step




	#for step, status_entry in RESULT.items():

	if entity_type=='Shot':

		counts = {}
		for step, by_status in data.items():
			frames = sum([x['frames'] for x in by_status.values()])
			counts[step] = frames
			for status, entry in by_status.items():
				entry['percent'] =  round((100.0 * float(entry['frames'])/float(total_frames)), 2)
				seqs = [s['seqname'] for s in entry['entities']]
				entry['sequences'] = sorted(set(seqs))
		print 'shotcount C', round(time.time()-tmx, 3)

	elif entity_type=='Asset':
		counts = {}
		for step, by_status in data.items():
			#frames = sum([x['frames'] for x in by_status.values()])
			#counts[step] = frames
			for status, entry in by_status.items():
				entry['percent'] =  round((100.0 * len(entry['entities'])/total_shots), 2)
				types = {}
				for e in entry['entities']:
					types.setdefault(e['type'], [])
					types[e['type']].append(e)
				entry['asset_types'] = types

	if entity_type=='Shot':
		result = EntityData(data = data,
		                    looks_correct = all([c==counts.values()[0] for c in counts.values()]),
		                    total_shotfuckers = total_shots,
		                    total_framefuckers = total_frames)
	elif entity_type=='Asset':
		result = EntityData(data = data,
		                    total_shotfuckers = total_shots,
		                    total_framefuckers = 22)

	print 'shotcount total', round(time.time()-tm, 3)
	return result


##
##	tm_total = 0
##	time_A = 0
##	time_B = 0
##	loops_A = 0
##	loops_B = 0
##	DID_THE_DOODLE = {}
##	for step, stepdata in data.items():
##		DID_THE_DOODLE.setdefault(step, [])
##		loops_A += 1
##		if 'wtg' not in stepdata:
##			stepdata['wtg'] = {'entities':[], 'frames':0}
##		for s in all_records:
##			loops_B += 1
##			tm_B = time.time()
##			if (step, s['id']) not in found_tasks_on:
##				stepdata['wtg']['entities'].append(s)
##				DID_THE_DOODLE[step].append(s)
##				if entity_type == 'Shot':
##					if s['cut_duration']:
##						stepdata['wtg']['frames'] += s['cut_duration']
##			time_B += time.time()-tm_B
##	#print 'shotcount A', round(time.time()-tm_tits, 3), '- %i iterations'%loops_B
##	print 'shotcount B', round(time_B, 3), '- %i iterations'%loops_B
##	print 'len(found_tasks_on)', len(found_tasks_on)
####	print 'X:',Y
####	print 'Y:',Y
##	tmx = time.time()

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
		self.entities = self._execute_query(self.querystr_entities)
		self.tasks    = self._execute_query(self.querystr_tasks)
		self.tits = self.tasks[:666] # debug, so that we can see contents in WingIDE Stack Data panel


	def _execute_query(self, querystr):
		db = MySQLdb.connect(host = database_config.mysql_hostname,
	                         port = database_config.mysql_port,
	                         user = database_config.mysql_user,
	                         passwd = database_config.mysql_password,
	                         db = 'qshot4', # GODDAMN IDIOT - was using qshot3 db for shot count in TaskWindow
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
	                   AND Shot.status != 'omt'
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

		querystr_all = ("SELECT id, seqname, cut_duration from Shot where retired=0 " +\
		                ignorestring +\
		                "AND projectname='%s' ") % projectname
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

	all_records = execute_query(("SELECT id, type from Asset where retired=0 "+\
	                             ignorestring + ignoretypesstring+\
	                             "AND projectname='%s' ")% projectname)

	result = execute_query(query  % projectname)
	return query, result, all_records


def _combo__get_entities(entity_type, projectname, ignore_asset_types):
	if entity_type=='Shot':
		entities = execute_query(('SELECT code FROM Sequence where projectname="%s" '
		                          'AND retired=0 '
		                          'ORDER BY code') % projectname)
	else:
		if ignore_asset_types:
			entities = execute_query(('SELECT type FROM Asset where projectname="%s" '
			                          'AND retired=0 GROUP BY type ORDER BY type') % projectname)
		else:
			entities = execute_query(('SELECT code FROM Asset where projectname="%s" '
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
		code = '00_%02d' % status_config[status]['weight']
	elif status in (None,'-1', ''):
		code = '%02d_00' % step_config[step]['weight']
	else:
		try:
			code = '%02d_%02d' % (step_config[step]['weight'],
		                          status_config[status]['weight'])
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


if __name__=='__main__':
	piss = shotcount('Shot', 'elias')
	piss