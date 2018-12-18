import os, sys, imp, time
from warnings import warn
if __name__=='__main__': # Add Qshot to sys.path hack
	_x = os.path.dirname(__file__)
	while os.path.basename(_x) != 'qshot':
		_x = os.path.dirname(_x)
	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()
	del(_x, imp)

import database_config
import qshot
from qshot import Path
from qshot import sdict, odict
from qshot.config_tasks import get_steps3, get_statuses
import qshot.apps.taskstatus.config as tsconfig

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)

SNAPSHOT_DIR = r'N:\%s\.config\database_snapshots\weekly'
TOTAL_FRAMES_DEBUG = False
STEP_STATUS_CLASSES = True

class ShotStatus(object):
	"""
    ShotStatus contains data like this: ::

        {'tasks_by_step':
            {'anim': {
                'step_bid_days': 0,
                'step_days_adjust': 0,
                'step_frames': 106994,
                'step_percent_bid': 0,
                'step_percent_frames': 0,
                'step_percent_status': 0,
                'step_percent_worked': 0,
                'step_sequences': {},
                '_step_shots': [
				    {'cut_duration': 87, 'id': 26651, 'seqname': 'q040.0'},
					...
					],
                'step_worked': 0,
                'tasks_by_status': {
                    'apr': {
                        'status_bid_days': 0,
                        'status_days_adjust': 0,
                        'status_frames': 16932,
                        'status_percent_bid': 0,
                        'status_percent_frames': 0,
                        'status_percent_status': 0,
                        'status_percent_worked': 0,
                        '_status_sequences': {
                            'q002.0': {
							    'seq_bid_days': [17.65, 17.65, 17.65, 17.65],
								'seq_days_adjust': [0.0, 0.0, 7.0, 7.0],
								'seq_worked': [24.15, 24.15, 24.15, 24.15]},
								...
                        },
                        '_status_shots': [
                            {'cut_duration': 67L, 'id': 26781L, 'seqname': 'q013.0'},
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
	_log = _loggers.register_logger(_LOGNAME+'.ShotStatus')

	def __init__(self, projectname, summary_statuses = None,
				 ##total_frames=None, ignore=None,
	             ##ignore_types=None, ignore_steps=None, assume_length=None,
	             ):
		self._log.info('')
		if not summary_statuses:
			raise qshot.ArgumentError('summary_statuses is None')

		self.total_frames = 0
		self.total_bid_days = 0
		self.total_days_adjust = 0
		self.total_worked = 0
		self.error_messages = []
		self._projectname = projectname

		# Fetch all shots and tasks from db
		tm = time.time()
		self._query = ShotQuery(projectname)
		print __file__
		print 'ShotStatus query: %s sec, %s tasks/%i linked entities' \
			  % ( round(time.time()-tm, 3), len(self._query.tasks), len(self._query.entities))

		# Get all task steps for shots in current project, omitting those
		# specified in DEFAULT_IGNORE (usually animatic and editorial)
		self._steps = self._get_steps(projectname)

		#`tasks_by_step`:
		#
		#   Organize tasks into dict of `StepEntry` objects, keyed
		#   by step.  Each entry contains the total summmed up numbers for each step:
		#
		#   [_step_seqnames, _step_sequences, _step_shots, step_bid_days,
		#    step_days_adjust, step_entity_count, step_entity_ids, step_frames1,
		#    step_frames2, step_percent_bid, step_percent_frames, step_percent_status,
		#    step_percent_worked, step_seqnames_short, step_worked, tasks_by_status]
		## print ','.join(sorted(self.tasks_by_step.values()[0].keys()))
		if STEP_STATUS_CLASSES:
			self.tasks_by_step = dict((st, StepEntry(st))
				                      for st in self._steps)
		else:
			self.tasks_by_step = dict((st, self._make_dict('step', st, ''))
			                          for st in self._steps)

		# `summary_statuses`
		#  A list of status groups. For example...
		#
		#    {'DONE': [u'apr', u'wish', u'fin', u'rev', u'view', u'omt'],
		#     'NONE': [u'wtg', u'rdy'],
		#     'WORK': [u'ip', u'rej', u'tchk', u'tfix', u'hld', u'pend', u'run']}
		#
		#  We will assign all tasks to one of these later, depending on their status
		#  Fixme: I think this is only used by _do_combination_statuses(), so shouldn't
		#         be set as attribute on class
		self._summary_statuses = summary_statuses or tsconfig.summary_statuses()

		# Organize the query result (separate lists for shots and tasks) into
		# a temp dict keyed by entity id, with each entry containing one entity
		# and all its tasks. This is then reorganised into `self.tasks_by_step`
		# and is of no use after that
		entities_tasks_by_ent_id = self._organise_tasks_by_entity_id()

		# Create placeholders for missing tasks
		self._create_placeholders(entities_tasks_by_ent_id)

		self._make_step_status_dict(entities_tasks_by_ent_id)
		self._do_calculations()
		self._do_combination_statuses()
		self.total_entity_count = len(self._query.entities)

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	_DEFAULT = object
	def get(self, key, default=_DEFAULT):
		if key not in self.__dict__ and default!=self._DEFAULT:
			return default
		return self.__dict__(key)

	def _organise_tasks_by_entity_id(self):
		"""
		Organize the query result (separate lists for shots and tasks) into a
		temp dict keyed by entity id, with each entry containing one entity
		and all its tasks (keyed by step).

		Each dict entry is a subdict containing the entity and a `tasks` dict
		that will be filled by the entity's tasks, keyed by step.
		For example: ::

          {'entity': {'cut_duration': 1432, 'id': 26453, 'seqname': 'q001.0'},
           'tasks': {'anim': {'bid_days': 11.2579,
                              'cut_duration': 1432,
                              'days_adjust': 0.0,
                              'entity_id': 26453,
                              'seqname': 'q001.0',
                              'shotname': 'q001.0_s001.0',
                              'status': 'wtg',
                              'step': 'anim',
                              'worked': None},
                     'block': {'bid_days': None ...
          and so on

        This is then reorganised into `self.tasks_by_step` and is of no use after that.
		"""
		# ToDo: Figure out how to deal with multiple tasks per step in the future

		# Make dict with all entity ids as keys.
		tasks_by_entity_id = dict((e['id'], {'entity': e, 'tasks': {}})
			                                 for e in self._query.entities)

		# Fill the entity/task dicts
		for t in self._query.tasks:
			if t['entity_id'] in tasks_by_entity_id:
				tasks_by_entity_id[t['entity_id']]['tasks'][t['step']] = t
			else:
				print 'Unknown task:', t
		return tasks_by_entity_id

	def _create_placeholders(self, tasks_by_entity_id):
		"""For each entity, set tasks with no status to 'wtg' and create
		placeholders for missing tasks"""

		for ent_id, data in tasks_by_entity_id.items():
			for step in self._steps:
				if step not in data['tasks'].keys():
					# No task exists for this step/status. Create a placeholder
					# entry, so that the total task counts will be correct
					placeholder = data['entity'].copy()
					placeholder['entity_id'] = placeholder.pop('id')
					placeholder.update({'step': step, 'status': 'wtg', 'placeholder': True})
					data['tasks'][step] = placeholder

	def _make_step_status_dict(self, tasks_by_entity_id):
		"""
        STEP:
        {'_STEP': 'block',
        '_step_seqnames': [],
        '_step_sequences': {},
        '_step_shots': [{'seqname': 'q040.0', 'id': 26651L, 'cut_duration': 87L} ...],
        'step_bid_days': 0,
        'step_days_adjust': 0,
        'step_entity_count': 0,
        'step_entity_ids': [],
        'step_frames1': 106483L,
        'step_seqnames_short': [],
        'step_worked': 0,
        'tasks_by_status': {'status_bid_days': 0,
                            'status_days_adjust': 0,
                            'status_entity_count': 0,
                            'status_entity_ids': [],
                            'status_frames': 0,
                            'status_percent_bid': 0,
                            'status_seqnames_short': [],
                            'status_worked': 0,
                            'tasks': [...]}
                            ...

	   """
		for shot_id, data in tasks_by_entity_id.items():
			for step, task in data['tasks'].items():
				if step not in self.tasks_by_step:
					continue

				STEP = self.tasks_by_step[step]
				STEP['_STEP'] = step
				assert STEP['_STEP'] == STEP['_step']

				# _step_shots: All shots that have tasks for this step. In theory
				# this should be the same on all step entries. I dont think this is actually in use
				STEP['_step_shots'].append(data['entity'])

				# step_frames1: Sum of cut_duration on each entity
				# step_frames2: Sum of status_frames for each status
				STEP['step_frames1'] += data['entity']['cut_duration']

				# Add to the total amount of frames for whole project. This is done in
				# multiple places, by adding up the numbers for steps, statuses and the
				# shots themself. We do this in order to compare the numbers to assert
				# that everything is working correctly
				self.total_frames += data['entity']['cut_duration']

				status = task['status']
				assert self.tasks_by_step[step] is STEP
				if status not in self.tasks_by_step[step]['tasks_by_status']:
					"""
					Create the dict for each status (if that hasn't been done already) This
					dict contains frame count, bid/adjust-worked numbers, the individual
					tasks, etc for all tasks on current step of given status.

					  {'status_bid_days': 0,
					   'status_days_adjust': 0,
					   'status_entity_count': 0,
					   ...
					   'tasks': []}"""
					if STEP_STATUS_CLASSES:
						STEP['tasks_by_status'][status] =  StatusEntry(step, status)
					else:
						STEP['tasks_by_status'][status] =  self._make_dict('status', step, status)

				STATUS = STEP['tasks_by_status'][status]
				STATUS['_STEP'] = step # debug only?
				STATUS['_STATUS'] = status # debug only
				STATUS['_status_shots'].append(data['entity'])
				STATUS['status_tasks'].append(task)

				seqname = data['entity']['seqname']
				if seqname not in STATUS['_status_sequences']:
					STATUS['_status_sequences'][seqname] = StatusSeqEntry(seqname)

				# Can't just add up values on shots - must go through seqs
				seq_entry = STATUS['_status_sequences'][seqname]
				for k in ('cut_duration', 'bid_days', 'days_adjust', 'worked'):
					if task.get(k) is not None:
						if k=='cut_duration':
							STATUS['status_frames'] += task['cut_duration']
						else:
							# this is ugly, but have to be prepared for different values
							seq_entry['seq_'+k].append(task[k])

			# self.total_frames += task['cut_duration']

		##if TOTAL_FRAMES_DEBUG:
		##	# Just checking to see if we get the correct framenumber
		##	# This hould be NUMBER OF STEPS on project! Not jsut hard coded
		##	self.total_frames = self.total_frames / 11
		##	##assert self.total_frames == tsconfig.TOTAL_FRAMES

		# The total_frames calculation broke when we ommited steps we dont want
		# Deal with later
		self.tasks_by_step.pop('animatic', None)
		self.tasks_by_step.pop('editorial', None)

		# Some asserting
		length = self.tasks_by_step.values()[0].step_frames1
		if not all([stp.step_frames1==length for stp in self.tasks_by_step.values()]):
			warn('step_frames mismatch')


	def _do_calculations(self): # Go through each StatusEntry on each StepEntry
##		# Get total frame number by summing up shots
##		total_frames = sum([x['cut_duration']
##		                    for x in self._query.entities if x['cut_duration']])
##		total_frames = tsconfig.TOTAL_FRAMES[self._projectname]
##
##		# Compare the result when summing task entries, just to be on the safe side
##		# assert self.total_frames == total_frames, "total_frames"
##
##		# I really have NO idea..
####		if not STEP_STATUS_CLASSES:.
####			sum_per_step_status = dict((x[4:],{}) for x in self._make_dict('sum').keys())

		for _stp, STEP in self.tasks_by_step.items():
##			if TOTAL_FRAMES_DEBUG:
##				assert STEP['step_frames1'] == total_frames, "total_frames"

			for _stat, STATUS in STEP['tasks_by_status'].items():
				# Bid/adjust/worked is stored by sequence, with one number
				# for each shot. This must be combined into a single value, since
				# we're calculating on a per seq basis.
				#
				# We end up with:
				#  StatusEntry._status_sequences = [ StatusSeqEntry, StatusSeqEntry ...]
				#           StatusSeqEntry.seq_bid_days = [2.1, 2.1, 2.1]
				#           StatusSeqEntry.total_values.seq_bid_days = 2.1.
				self._set_status_numbers_per_seq(STATUS)
				self._set_status_numbers_per_seq2(STATUS)

				# Some fulthy refactor asserting...

				# Now that we have calculated totals per seq, combine that
				# to get the totals for this step
				for seqname, seqnumbers in STATUS['_status_sequences'].items():
					for k in ['bid_days', 'days_adjust', 'worked']:
						STATUS['status_'+k] += seqnumbers['total_values']['seq_'+k]

				# Make list of shortened seqnames
				STATUS['_status_seqnames']      =  sorted(STATUS['_status_sequences'].keys())
				STATUS['status_seqnames_short'] =  map(tsconfig.shorten_seqname, STATUS['_status_seqnames'])
				STATUS['status_entity_count']   =  len(STATUS['_status_shots'])
				STATUS['status_entity_ids']     =  [x['id'] for x in STATUS['_status_shots']]

				# Add status values to step entry. This will give us the total values per step
				STEP['step_entity_count']   += STATUS['status_entity_count']
				STEP['step_bid_days']       += STATUS['status_bid_days']
				STEP['step_days_adjust']    += STATUS['status_days_adjust']
				STEP['step_entity_ids']     += STATUS['status_entity_ids']

				# step_frames1: Sum of cut_duration on each entity
				# step_frames2: Sum of status_frames for each status
				STEP['step_frames2'] += STATUS['status_frames']


	def _do_combination_statuses(self):
		"""
##		def sum_statusdata(what, tasks_by_status):
##			statuses = self._summary_statuses[what]
##			sum_entry = self._make_dict('status')
##			for status in ('rev','apr','fin','wish'):
##				if status in tasks_by_status:
##					entry = tasks_by_status[status]
##					for k in ('bid_days', 'days_adjust', 'worked', 'entity_count', 'frames'):
##						sum_entry['status_'+k] += entry['status_'+k]
##					for k in ('_status_seqnames', '_status_shots',
##				              'status_entity_ids', 'status_seqnames_short'):
##						sum_entry[k].extend(entry[k])
##			for k in ('_status_seqnames', 'status_seqnames_short'): # 'status_entity_ids',  shouldnt be necessary, but do it later for testing
##				sum_entry[k] = sorted(set(sum_entry[k]))
##			assert len(sum_entry['status_entity_ids']) == len(set(sum_entry['status_entity_ids']))
##			return sum_entry
		"""
		for stepcode, STEP in self.tasks_by_step.items():
			for what in self._summary_statuses.keys():
				statuses = self._summary_statuses[what]
				sum_entry = self._make_dict('status', '', '')
				sum_entry.update({'_STEP': stepcode, '_STATUS': what})

				for status in self._summary_statuses[what]:
					if status in STEP['tasks_by_status']:
						entry = STEP['tasks_by_status'][status]
						for k in ('bid_days', 'days_adjust', 'worked', 'entity_count', 'frames'):
							sum_entry['status_'+k] += entry['status_'+k]
						for k in ('_status_seqnames', '_status_shots',
							      'status_entity_ids', 'status_seqnames_short'):
							sum_entry[k].extend(entry[k])

				for k in ('_status_seqnames', 'status_seqnames_short'): # 'status_entity_ids',  shouldnt be necessary, but do it later for testing
					sum_entry[k] = sorted(set(sum_entry[k]))

				assert len(sum_entry['status_entity_ids']) == len(set(sum_entry['status_entity_ids']))
				STEP['tasks_by_status'][what] = sum_entry


##				#STEP['tasks_by_status'][what] = sum_statusdata(what, STEP['tasks_by_status'])
##			#done = STEP['tasks_by_status']['DONE'] = \
##			#    sum_statusdata(STEP['tasks_by_status'], ['rev','apr','fin','wish'])
##
##		##ssert len(work['status_entity_ids']) == len(set(work['status_entity_ids']))
##		##ssert len(done['status_entity_ids']) == len(set(done['status_entity_ids']))
##		##work[k]['_status_shots'] = dict((x['id'],x) for x in work[k]['_status_shots']

	def _set_status_numbers_per_seq(self, status_entry):
		"""
        The bid/adjust/worked values are stored by sequence, with one number
        for each shot. This must be combined into a single value, since
        we're calculating on a per-seq basis. In the future, we'll
        do something smarter.

		This means that ...
		  StatusSeqEntry.seq_bid_days = [2.1, 2.1, 2.1]

		becomes
		  StatusSeqEntry.total_values.seq_bid_days = 2.1

		"""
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
					# - which make it look like we're overdue - than the other way around.
					if k=='seq_days_worked':
						seqnumbers['total_values'][k] = seqnumbers_sorted[-1]
					else:
						seqnumbers['total_values'][k] = [x for x in seqnumbers_sorted if x != 0][0]
				else:
					seqnumbers['total_values'][k] = seqnumbers[k][0] if seqnumbers[k] else 0

	def _set_status_numbers_per_seq2(self, status_entry):
		totals_per_step = {}
		for seqname, status_seq_entry in status_entry['_status_sequences'].items():
			total_values = {}#{'seq_bid_days': 0, 'seq_days_adjust', 'seq_worked'}
			for k in ['seq_bid_days', 'seq_days_adjust', 'seq_worked']:
				if len(set(status_seq_entry[k])) > 1:
					seqnumbers_sorted = sorted(set(status_seq_entry[k]))
					seqnumbers_str = ', '.join(map(str, seqnumbers_sorted))

					if k=='seq_days_worked':
						total_values[k] = seqnumbers_sorted[-1]
					else:
						total_values[k] = [x for x in seqnumbers_sorted if x != 0][0]
				else:
					total_values[k] = status_seq_entry[k][0] if status_seq_entry[k] else 0
			status_seq_entry.totallytotal = total_values

	def _get_steps(self, projectname):
		"""
		Get all task steps for shots in current project, omitting those specified
		in DEFAULT_IGNORE (usually animatic and editorial)
		"""
		steps = get_steps3('Shot', projectname)
		ignore = tsconfig.DEFAULT_IGNORE.get(projectname,{}).get('shot_steps',[])
		steps = [st for st in steps if st.code not in ignore]
		steps = sorted(steps, key=lambda st: st.weight)
		return [st.code for st in steps]

	def _make_dict(self, prefix, step, status):
		#if prefix == 'step':
		#	return StepEntry()
		#else:
		#	return StatusEntry()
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
	           prefix + '_percent_frames': 0,
	           '_step': step}

		if prefix=='step':
			dct['tasks_by_status'] = {}
			dct['step_frames1'] = 0
			dct['step_frames2'] = 0
		else:
			dct['_status'] = status
			dct['status_tasks'] = []
			dct['status_frames'] = 0
		return dct


class StepEntry(sdict):
	__track = []
	def __init__(self, step):
		# step_entity_count: Sum of entity counts for each status
		# step_bid_days: Sum of bid_days for each status
		# step_days_adjust: Sum of days_adjust for each status
		# step_entity_ids: List of all entity ids for each status

		# step_frames1: Sum of cut_duration on each entity
		# step_frames2: Sum of status_frames for each status
		self._step = step
		self._step_shots = []
		self.step_entity_count = 0
		self.step_entity_ids = []
		self.step_bid_days = 0
		self.step_days_adjust = 0
		self.step_worked = 0
		self.tasks_by_status = {}
		self.step_frames1 = 0
		self.step_frames2 = 0
		self.__track.append(self)

	def __repr__(self):
		return "<StepEntry for '%s' at %s>" % (self.__class__.__name__, self.step, hex(id(self)))

	def to_dict(self):
		data = self.__dict__.copy()
		[data.pop(k) for k in data.keys() if k.startswith('_')]
		data['_STEP'] = self._step # not sure if we need this
		for code, status in data['tasks_by_status'].items():
			if isinstance(status, StatusEntry):
				data['tasks_by_status'][code] = status.to_dict()
		return data


class StatusEntry(sdict):
	__track = []
	def __init__(self, step, status):
		self._step = step
		self._status = status
		self._status_shots = []
		self._status_sequences = {}
		self.status_tasks = []
		self.status_frames = 0
		self.status_bid_days = 0
		self.status_days_adjust = 0
		self.status_worked = 0
		self.__track.append(self)

	def __repr__(self):
		return "<StatusEntry for '%s/%s' at %s>" % (self._step, self._status, hex(id(self)))

	def __enter__(self, memo):
		self

	def copy(self):
		instance = StatusEntry('','')
		instance.__dict__ = self.__dict__.copy()
		return instance

	def to_dict(self):
		data = self.__dict__.copy()
		[data.pop(k) for k in data.keys()
		 if k.startswith('_') and k not in ('_STEP','_STATUS')]
		#data['_STEP'] = self._STEP # not sure if we need this
		#data['_STATUS'] = self._STATUS # not sure if we need this
		del data['status_tasks'] # We probably don't need this
		return data


class StatusSeqEntry(sdict):
	__track = []
	def __init__(self, seqname):
		self._seqname = seqname
		self.seq_worked = []
		self.seq_days_adjust = []
		self.seq_bid_days = []
		self.__track.append(self)

	def __repr__(self):
		return "<StatusSeqEntry for '%s' at %s>" % (self._seqname, hex(id(self)))

	def copy(self):
		instance = StatusSeqEntry('')
		instance.__dict__ = self.__dict__.copy()
		return instance


def _execute_query(querystr):
	import MySQLdb
	import MySQLdb.cursors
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
	print querystr
	return list(result)


class ShotQuery(object):
	_log = _loggers.register_logger(_LOGNAME+'.ShotStatus')

	def __init__(self, projectname, ignore_seqs=None, lazy=False):
		self._log.debug('')
		self.projectname = projectname
		self.ignore_seqs = (tsconfig.DEFAULT_IGNORE.get(projectname,{}).get('Sequence',[])
		                    if ignore_seqs is None else ignore_seqs)
		#self.ignore_shots = (tsconfig.DEFAULT_IGNORE.get(projectname,{}).get('Shot',[])
		#                    if ignore_shots is None else ignore_shots)

		self.querystr_tasks, self.querystr_entities = self.get_queries(projectname)
		if not lazy:
			self.execute()

	def execute(self):
		self._log.debug('')
		self.entities = _execute_query(self.querystr_entities)
		self.tasks    = _execute_query(self.querystr_tasks)
		self.tasks_debug = self.tasks[:111] # debug, so that we can see contents in WingIDE Stack Data panel

		# Pretend that tasks without status have status 'wtg'
		for t in self.tasks:
			if t['status'] in (None,''):
				t['status'] = 'wtg'

	def get_queries(self, projectname):
		self._log.debug('')

		# Pretty sure Shot.status is never set to NULL. Should doublecheck it
		# though, so using (Shot.status !='omt' OR Shot.status IS NULL) for now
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
	                   ORDER BY Shot.code, Task.step"""#.format(omit=omit)

		querystr_all = ("SELECT id, seqname, cut_duration from Shot\n"
		                " WHERE retired=0\n"
		                "  AND (Shot.status !='omt' OR Shot.status IS NULL)\n"
		                "  AND projectname='%s'") % projectname

		if self.ignore_seqs:
			ignores =  ",".join(map(str, self.ignore_seqs))
			ignorestring = "AND Shot.sequence_id NOT IN (%s) " % ignores
			querystr_tasks = querystr_tasks.replace('Shot.retired = 0',
			                                        'Shot.retired = 0 '+ignorestring)
			querystr_all += '\n  ' + ignorestring

		return querystr_tasks % projectname, querystr_all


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


def print_table(shotstatus, project_statuses, statuses, print_=True):
	import qshot.lib.prettytable
	table = qshot.lib.prettytable.PrettyTable(
	    ['step','status','shot_count','frames','bid','adjust','worked'])
	for h in table._field_names:
		table.align[h] = 'r'
	for step in shotstatus._steps:
		if step not in ('anim','light','render'):
			continue
		stepdata = shotstatus['tasks_by_step'].get(step)
		if stepdata:
			for status in project_statuses:
				if status in stepdata['tasks_by_status']:
					statusdata = stepdata['tasks_by_status'][status]
					table.add_row([step, statuses[status],
					               statusdata['status_entity_count'],
					               statusdata['status_frames'],
					               round(statusdata['status_bid_days'],2),
					               round(statusdata['status_days_adjust'],2),
					               round(statusdata['status_worked'],2)])
##				else:
##					print 'No data on %s/%s' % (step, status)
			table.add_row(['', '',
		                   stepdata['step_entity_count'],
		                   stepdata['step_frames1'],
		                   round(stepdata['step_bid_days'],2),
		                   round(stepdata['step_days_adjust'],2),
		                   round(stepdata['step_worked'],2)])
			table.add_row(['','','','','','',''])
	if print_:
		print table
	return table


def main(projectname, snapshot_dir='', print_=True, return_table=True):
	"""
	Get a `ShotStatus` instance for given project and save pickles. We will
	pickle both `data``, which contains the ShotStatus dict, with the following
	keys: ``(total_days_adjust, total_bid_days, _summary_statuses, total_entity_count,
	error_messages, _steps, total_worked, tasks_by_step, _projectname, total_frames)``.

	... and a dict of task summary entries, keyed by step and status: ::

	  {('anim','fin'): [
	      {'status': 'fin', 'entity_id': 26651, 'shotname': 'q040.0_s001.0', 'days_adjust': None, 'bid_days': 4.221, 'step': 'anim', 'worked': 2.53, 'cut_duration': 87}
		  {'status': 'fin', 'entity_id': 26788, 'shotname': 'q014.0_s005.0', 'days_adjust': None, 'bid_days': 18.85, 'step': 'anim', 'worked': 27.76, 'cut_duration': 111}
		  # etc
	"""
	# Get summary_statuses - a list of status groups. For example...
	#  {'DONE': [u'apr', u'wish', u'fin', u'rev', u'view', u'omt'],
	#   'NONE': [u'wtg', u'rdy'],
	#   'WORK': [u'ip', u'rej', u'tchk', u'tfix', u'hld', u'pend', u'run']}
	summary_statuses = tsconfig.summary_statuses()

	# Get the ShotStatus object. This is the main class that does all the funky stuff
	shotstatus = ShotStatus(projectname, summary_statuses=summary_statuses)

	rows = []
	if print_ or return_table:
		table = print_table(shotstatus,
			                project_statuses = [x.code for x in get_statuses('Task', projectname)],
			                statuses = dict((x.code, x.name) for x in get_statuses('Task', projectname)),
			                print_=print_)

	if snapshot_dir:
		# make a copy of ShotStatus' dict. This will be saved to a pickle
		data = shotstatus.__dict__.copy()
		tasks = {}
		del(data['_query'])

		for step, stepdata in data['tasks_by_step'].items():
			# Remove privates
			if isinstance(stepdata, StepEntry):
				data['tasks_by_step'][step] = stepdata.to_dict()
			else:
				[stepdata.pop(k) for k in stepdata.keys() if k.startswith('_')]

				for status, statusdata in stepdata['tasks_by_status'].items():
					[statusdata.pop(k) for k in statusdata.keys() if k.startswith('_')]
					tasks[(step, status)] = statusdata.pop('status_tasks')
					#del(statusdata['_status_sequences'], statusdatap['_status_shots'])

		if database_config.db_name != 'qshot4':
			# Looks like we're extracting data from a database snapshot, so save a
			# separate cache for that.
			cache_status = Path(r'%s\status_%s.pcl' % (snapshot_dir, database_config.db_name))
			cache_tasks  = Path(r'%s\tasks_%s.pcl'  % (snapshot_dir, database_config.db_name))
		else:
			# Save a snapshot for the status of everything at this moment.
			cache_status = Path(snapshot_dir + r'\status_snapshot.pcl').append_date(now=True)
			cache_tasks  = Path(snapshot_dir + r'\tasks_snapshot.pcl' ).append_date(now=True)

		cache_status.write(data, pickle=True)
		cache_tasks.write(tasks, pickle=True)
		print 'Saved cache:\n',cache_status,'\n',cache_tasks

	if return_table:
		return shotstatus, table
	else:
		return shotstatus

if __name__=='__main__':
	# -database qshot4_2018-06-26
	main('sabeltann', SNAPSHOT_DIR % 'sabeltann')