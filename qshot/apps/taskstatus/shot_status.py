from __future__ import print_function
from __future__ import division
import os, sys, imp, time

if __name__=='__main__': # Add Qshot to sys.path hack
	_x = os.path.dirname(__file__)
	while os.path.basename(_x) != 'qshot':
		_x = os.path.dirname(_x)
	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()
	del(_x, imp)

import qshot
from qshot.qsix import basestring, map2
from qshot import Path, api, sdict, odict, constants as c
from qshot.config.tasks import get_steps, get_statuses
import qshot.apps.taskstatus.config as tsconfig

from qshot import loggers

SNAPSHOT_DIR = r'N:\%s\.config\database_snapshots\weekly'
TOTAL_FRAMES_DEBUG = False
STEP_STATUS_CLASSES = True


class _TempTaskByEntityId(qshot.sdict):
	def __init__(self, data):
		self.__dict__ = data
	def __repr__(self):
		return '<_TempTaskByEntityId {shotname} {step}>'.format(**self.__dict__)

class ShotStatus(object):

	_log = loggers.getLogger(__name__+'.ShotStatus')

	def __init__(self, projectname, summary_statuses = None): # type: (str, dict) -> None
		self._log.info('')
		if not summary_statuses:
			raise qshot.exc.ArgumentError('summary_statuses is None')

		self.total_frames = 0
		self.error_messages = []
		self.projectname = projectname
		self._unknown_steps = [] # type: list[str]
		self._unknown_tasks = [] # type: list[dict]

		# Fetch all shots and tasks from db
		tm = time.time()
		self._query = ShotQuery(projectname)

		self._log.info(
			'ShotStatus query: %s sec, %s tasks/%i linked entities'
			% (round(time.time() - tm, 3), len(self._query.tasks), len(self._query.entities),
			)
		)

		# Get all task steps for shots in current project, omitting those
		# specified in DEFAULT_IGNORE (usually animatic and editorial)
		self._steps = self._get_steps(projectname)
		assert all([isinstance(st, basestring) for st in self._steps])

		# `tasks_by_step`: Organize tasks into dict of `StepEntry` objects, keyed
		# by step.  Each entry contains the total summmed up numbers for each step.
		## print ','.join(sorted(self.tasks_by_step.values()[0].keys()))
		self.tasks_by_step = {st: StepEntry(st) for st in self._steps}

		# Set summary_statuses - a list of status groups. For example...
        #
		# {'DONE': [<Status wish>, <Status apr>, <Status fin>, <Status omt>],
		#  'NONE': [<Status wtg>, <Status rdy>, ...],
		#  'WORK': [<Status ip>, <Status wait>, <Status rej>, ...]}
        #
		# We will organize all tasks into these, depending on their status
		self._summary_statuses = (
		    summary_statuses or tsconfig.summary_statuses()
		) # type: dict[str, list[str]]

		for sumstatus, statuses in self._summary_statuses.items():
			self._summary_statuses[sumstatus] = list(map(str, statuses))

		# ..............................................................................
		# Organize the query result (separate lists for shots and tasks) into
		# a temp dict keyed by entity id, with each entry containing one entity
		# and all its tasks. This is the reorganised into `self.tasks_by_step`
		# and is of no use after that
		entities_tasks_by_ent_id = self._initial_organize(
		    self._query.tasks, create_placeholders=True
		) # type: dict[int, dict[str, dict]]
		# ..............................................................................

		self._make_step_status_dict(entities_tasks_by_ent_id)
		del entities_tasks_by_ent_id

		if self._unknown_steps:
			print('Unknown steps: %s' % ', '.join(sorted(set(self._unknown_steps))))
		if self._unknown_tasks:
			print('Skipped %i unknown tasks')

		# Go through each StatusEntry on each StepEntry and add up numbers that
		# can only be set after all shots/tasks have been added
		self._do_calculations()


		self._do_combination_statuses()


		self.total_entity_count = len(self._query.entities)

	def __getitem__(self, key):
		return self.__dict__[key]

	def __setitem__(self, key, value):
		self.__dict__[key] = value

	_DEFAULT = object()
	def get(self, key, default=_DEFAULT):
		if key not in self.__dict__ and default!=self._DEFAULT:
			return default
		return self.__dict__(key)

	def _initial_organize(self, tasks, create_placeholders=True):
		# type: (list[dict]) -> dict[int, dict[str, dict]]
		"""
        Utility method that organizes the query result (separate lists for shots and tasks) into a
        temp dict keyed by entity id, with each entry containing one entity
        and all its tasks (keyed by step). For example: ::

          {'entity': {'cut_duration': 1432, 'id': 26453, 'seqname': 'q001.0'},
           'tasks': {
               'anim': {'cut_duration': 1432,
                       'entity_id': 26453,
                       'seqname': 'q001.0',
                       'shotname': 'q001.0_s001.0',
                       'status': 'wtg',
                       'step': 'anim'},
               'block': {'bid_days': None ...
          and so on

        This is then reorganised into `self.tasks_by_step` and is of no use after that.

        """
		# Make dict with all entity ids as keys. Each dict entry is a subdict
		# containing the entity and a `tasks` dict that will be filled by the
		# entity's tasks, keyed by step.
		# ToDo: Figure out how to deal with multiple tasks per step in the future
		tasks_by_entity_id = {
		    e['id']: {'entity': e, 'tasks': {}}
		    for e in self._query.entities
		}

		# Populate the entity/task dicts
		for t in tasks:
			if t['entity_id'] in tasks_by_entity_id:
				tasks_by_entity_id[t['entity_id']]['tasks'][t['step']] = t
			else:
				print('Unknown task: %s' % t)
				self._unknown_tasks.append(t)

		placeholders = []
		if create_placeholders:
			for ent_id, data in tasks_by_entity_id.items():
				for step in self._steps:
					if step not in data['tasks'].keys():
						# No task exists for this step/status. Create a placeholder
						# entry, so that the total task counts will be correct
						placeholder = data['entity'].copy()
						placeholder['entity_id'] = placeholder.pop('id')
						placeholder.update({'step': step, 'status': 'wtg', 'placeholder': True})
						data['tasks'][step] = placeholder
						placeholders.append(placeholder)
		return tasks_by_entity_id

	def _make_step_status_dict(self, tasks_by_entity_id):
		for shot_id, data in tasks_by_entity_id.items():
		# Tasks are passed in dict keyed by shot id:
		#    >>> tasks_by_entity_id[56607].keys()
		#    dict_keys(['entity', 'tasks'])

			for step, task in data['tasks'].items():
				# and then by step
				#   >>> tasks_by_entity_id[56607]['tasks'].keys()
				#   dict_keys(['anim', 'animcache', 'cache_anim', 'light', ...])

				# each task entry is a dict-like _TempTaskByEntityId obbject
				# >>> tasks_by_entity_id[56607]['tasks']['anim']
				# {'cut_duration': 101, 'entity_id': 56607, 'seqname': 'q411.0',
				#  'shotname': 'q411.0_s001.0', 'status': 'fin', 'step': 'anim'}

				if step not in self.tasks_by_step:
					self._unknown_steps.append(step)
					continue

				STEP = self.tasks_by_step[step] # type: StepEntry
				STEP._STEP = step
				assert STEP._STEP == STEP._step

				# Add to the total amount of frames for whole project. This is done in
				# multiple places, by adding up the numbers for steps, statuses and the
				# shots themself. We do this in order to compare the numbers to assert
				# that everything is working correctly
				self.total_frames += data['entity']['cut_duration']

				status = task['status']
				assert isinstance(status, basestring)
				assert self.tasks_by_step[step] is STEP

				if status not in self.tasks_by_step[step]['tasks_by_status']:
					"""
					Create the dict for each status (if that hasn't been done already) This
					dict contains frame count, bid/adjust-worked numbers, the individual
					tasks, etc for all tasks on current step of given status.

					  {'status_bid_days': 0,
					   ...
					   'tasks': []}"""
					if STEP_STATUS_CLASSES:
						STEP.tasks_by_status[status] =  StatusEntry(step, status)

				STATUS = STEP.tasks_by_status[status] # type: StatusEntry
				STATUS._STEP = step # debug only?
				STATUS._STATUS = status # debug only
				STATUS._status_shots.append(data['entity'])

				seqname = data['entity']['seqname']
				if seqname not in STATUS['_status_sequences']:
					STATUS._status_sequences[seqname] = StatusSeqEntry(seqname)

				# Can't just add up values on shots - must go through seqs
				if task.get('cut_duration') is not None:
					STATUS.status_frames += task['cut_duration']

		# Grab a few values from all statuses and add combined entries for them
		for stepentry in self.tasks_by_step.values():
			stepentry._step_seqnames_short = sorted(list([
			    st.status_seqnames_short for st in stepentry.tasks_by_status.values()
			    if st.status_seqnames_short
			]))

		if TOTAL_FRAMES_DEBUG:
			# Just checking to see if we get the correct framenumber
			self.total_frames = self.total_frames // 11

		# The total_frames calculation broke when we ommited steps we dont want
		# Deal with later
		for k in ('animatic', 'editorial', 'shoot'):
			self.tasks_by_step.pop(k, None)
		self

	def _do_calculations(self):
		# Go through each StatusEntry on each StepEntry and add up numbers that
		# can only be set after all shots/tasks have been added

		for STEP in self.tasks_by_step.values():
			STEP = STEP # type: StepEntry
			for STATUS in STEP.tasks_by_status.values():
				STATUS = STATUS # type: StatusEntry

				assert isinstance(list(STEP.tasks_by_status.keys())[0], basestring)

				# Bid/adjust/worked is stored by sequence, with one number
				# for each shot. This must be combined into a single value, since
				# we're calculating on a per seq basis.

				"""
				The bid/adjust/worked values are stored by sequence, with one number
				for each shot. This must be combined into a single value, since
				we're calculating on a per-seq basis. In the future, we'll
				do something smarter.
				"""
				for seqname, seqnumbers in STATUS._status_sequences.items():
					seqnumbers['total_values'] = seqnumbers.copy()

##				self._set_status_numbers_per_seq(STATUS)

				# Now that we have calculated totals per seq, combine that
				# to get the totals for this step

				# Make list of shortened seqnames
				STATUS.status_seqnames_short = map2(
				    tsconfig.shorten_seqname,
				    sorted(STATUS['_status_sequences'].keys()),
				)
				STATUS.status_entity_count = len(STATUS._status_shots)

	def _do_combination_statuses(self):
		for stepcode, STEP in self.tasks_by_step.items():

			# summary_steps = ['NONE', 'WORK', 'DONE']
			for summary_step in self._summary_statuses.keys():
				sum_entry = CollapsedStatusesEntry(stepcode, summary_step)

				for statusname in self._summary_statuses[summary_step]:
					if statusname in STEP.tasks_by_status:
						print(summary_step, statusname)
						step_status_entry = STEP.tasks_by_status[statusname]
						sum_entry.status_frames += step_status_entry.status_frames
						sum_entry.status_percent_frames += step_status_entry.status_percent_frames
						#step_status_entry
						#for k in ('_status_shots', 'status_seqnames_short'):#,  'status_entity_ids'):
						#	sum_entry[k].extend(step_status_entry[k])
				STEP.tasks_by_status[summary_step] = sum_entry


	def _get_steps(self, projectname): # type: (str) -> list[str]
		"""Get all task steps for shots in current project, omitting those
		specified in DEFAULT_IGNORE (usually animatic and editorial)"""
		steps = get_steps('Shot', projectname)
		ignore = tsconfig.DEFAULT_IGNORE.get(projectname,{}).get('Shot'.lower()+'_steps',[])
		steps = sorted(steps, key=lambda st: st.weight)
		return [st.code for st in steps if st not in ignore]

"""

StepEntry:

step_entity_count - Declared but never accessed outside the constructor or modified.
step_entity_ids - Declared but not used or accessed elsewhere in the code.
_step_seqnames_short - Defined but only appears to be used within _do_calculations and nowhere else.
StatusEntry:

_status_seqnames - Declared but not accessed anywhere.
entities - Added in the code but not declared in the class itself.
percent_frames - Declared but not used anywhere in the computation or logic.
CollapsedStatusesEntry:

No additional properties are mentioned outside the inheritance from StatusEntry. This class might inherit issues from StatusEntry if not properly managed.
StatusEntryPlaceholder:

_PLACEHOLDER - Defined within the class but not utilized in any conditional logic or method to differentiate behavior from StatusEntry.

--------------------------------------------------


StepEntry:

Properties like _STEP and _step are set and used internally but are not formally declared within the StepEntry class. This can lead to confusion or errors in maintaining the code.
StatusEntry:

_STEP and _STATUS are set and utilized but not declared within StatusEntry. These properties are crucial for linking status entries to their corresponding steps, and their absence in the class declaration could affect readability and maintainability.
status_frames and status_percent_frames are computed and used but also not declared within the class itself. They are vital for the calculations related to statuses and should be explicitly managed within the class.

"""

class StepEntry(sdict):
	def __init__(self, step):
		self._step = step
		self._step_shots = [] # redundant?
		self.step_entity_count = 0 # redundant?
		self.step_entity_ids = [] # redundant?
		self.tasks_by_status = {} # type: dict[str, StatusEntry]

	def __setattribute__(self, key, value):
		if key not in ('_step', 'step_entity_count', 'step_entity_ids', 'tasks_by_status', '_step_seqnames_short'):
			raise AttributeError('Attribute %s not allowed' % key)

	def __repr__(self):
		return "<%s for '%s' at %s>" % (self.__class__.__name__, self._step, hex(id(self)))

	def to_dict(self):
		data = self.__dict__.copy()
		[data.pop(k) for k in data.keys() if k.startswith('_')]
		data['_STEP'] = self._step # not sure if we need this
		for code, status in data['tasks_by_status'].items():
			if isinstance(status, StatusEntry):
				data['tasks_by_status'][code] = status.to_dict()
		return data


class StatusEntry(sdict):
	def __init__(self, step, status):
		self._STEP = step
		self._STATUS = status
		self._step = step
		self._status = status
		self.step = step
		self.status = status
		self._status_shots = []
		self._status_sequences = {}
		self._status_seqnames = []
		self.status_seqnames_short = []
		self.entities = []
		self.status_frames = 0
		self.status_percent_frames = 0
		self.status_entity_count = 0
		self.entity_type = 'Shot'
		self.percent_frames = 0

	def __repr__(self):
		return (
		    "<{name} '{_step}/{_status}' - {status_entity_count}"
		    " shots / {status_frames} at {obj_id}>"
		    .format(name=self.__class__.__name__, obj_id=hex(id(self)), **self)
		)

	def __setattribute__(self, key, value):
		if key not in (
		    '_STEP', '_STATUS', '_step', '_status', 'step', 'status',
		    '_status_shots', '_status_sequences', '_status_seqnames',
		    'status_seqnames_short', 'entities', 'status_frames',
		    'status_percent_frames', 'status_entity_count', 'entity_type',
		    'percent_frames'
		):
			raise AttributeError('Attribute %s not allowed' % key)

	def __enter__(self, memo):
		self

	def copy(self):
		instance = self.__class__('','')
		instance.__dict__ = self.__dict__.copy()
		return instance

	def to_dict(self):
		data = self.__dict__.copy()
		[data.pop(k) for k in data.keys()
		 if k.startswith('_') and k not in ('_STEP','_STATUS')]
		return data


class CollapsedStatusesEntry(StatusEntry):
	pass


class StatusEntryPlaceholder(StatusEntry):
	_PLACEHOLDER = True


class StatusSeqEntry(sdict):
	def __init__(self, seqname):
		self._seqname = seqname

	def __repr__(self):
		return "<StatusSeqEntry for '%s' at %s>" % (self._seqname, hex(id(self)))

	def copy(self):
		instance = StatusSeqEntry('')
		instance.__dict__ = self.__dict__.copy()
		return instance


class ShotQuery(object):
	_log = loggers.getLogger(__name__+'.ShotStatus')

	def __init__(self, projectname, ignore_seqs=None, ignore_shots=None, lazy=False):
		self._log.debug('')
		self.projectname = projectname
		self.ignore_seqs = (ignore_seqs
		                    or tsconfig.DEFAULT_IGNORE.get(projectname,{}).get('Sequence',[]))
		self.ignore_shots = (ignore_shots
		                    or tsconfig.DEFAULT_IGNORE.get(projectname,{}).get('Shot',[]))
		self.querystr_tasks, self.querystr_entities = self.get_queries(projectname)
		if not lazy:
			self.execute()

	def execute(self):
		self._log.debug('')
		self.entities = api.execute_query(self.querystr_entities)
		self.tasks = api.execute_query(self.querystr_tasks)
		self._tasks_first_part = self.tasks[:666] # debug, so that we can see contents in WingIDE Stack Data panel

		# Pretend that tasks without status have status 'wtg'
		for t in self.tasks:
			if t['status'] in (None,''):
				t['status'] = 'wtg'

	def get_queries(self, projectname):
		self._log.debug('')
		querystr_tasks = """
		    SELECT Shot.id AS entity_id, Shot.code AS shotname, Shot.seqname, Shot.cut_duration,
		           Task.step, Task.status
	               FROM Shot
	               LEFT OUTER JOIN Task ON Shot.id = Task.shot_id
	               LEFT OUTER JOIN Sequence ON Shot.sequence_id = Sequence.id
	               WHERE Shot.retired = 0
	                   AND Shot.status !='omt'
	                   AND Sequence.status !='omt'
	                   AND Task.retired = 0
	                   AND Task.projectname = '{projectname}'
	                   AND Task.link_type = 'Shot'
	                   AND Task.step NOT IN ('animatic','convert','editorial','stbrd_1','edit_1')
		               """.format(**locals())
		#.format(omit=omit)

		querystr_all = [
		    "SELECT Shot.id, Sequence.code AS seqname, Shot.cut_duration from Shot",
		    " LEFT OUTER JOIN Sequence ON Shot.sequence_id = Sequence.id",
		    " WHERE Shot.retired=0",
		    " AND Shot.status !='omt'",
		    " AND Sequence.status !='omt'",
		    " AND Shot.projectname='{projectname}'".format(**locals())
		]

		ignorestring = ''
		for column, ignore_ids in [
		    ('Shot.id', self.ignore_shots),
		    ('Shot.sequence_id', self.ignore_seqs)
		    ]:
			if ignore_ids:
				ignore_ids_str =  ", ".join(map(str, ignore_ids))
				ignorestring = "AND %s NOT IN (%s) " % (column, ignore_ids_str)

				querystr_tasks += ignorestring
				querystr_all.append(' '+ignorestring)

		querystr_tasks += """
	                   GROUP BY Shot.id, Task.step, Task.status
	                   ORDER BY Shot.code, Task.step"""
		return querystr_tasks, '\n'.join(querystr_all)



def _combo__get_entities(entity_type, projectname, ignore_asset_types):
	if entity_type=='Shot':
		entities = api.execute_query(('SELECT code FROM Sequence where projectname="%s" '
		                              'AND retired=0 '
		                              'ORDER BY code') % projectname)
	else:
		if ignore_asset_types:
			entities = api.execute_query(('SELECT type FROM Asset where projectname="%s" '
			                              'AND retired=0 GROUP BY type ORDER BY type') % projectname)
		else:
			entities = api.execute_query(('SELECT code FROM Asset where projectname="%s" '
			                              'AND retired=0 ORDER BY code') % projectname)
	return entities




def print_table(shotstatus, project_statuses, statuses, print_=True):
	# type: (ShotStatus, list[str], dict[str, str], bool) -> qshot.lib.prettytable.PrettyTable
	import qshot.lib.prettytable

	table = qshot.lib.prettytable.PrettyTable(
		['step', 'status', 'shot_count', 'frames']
	)
	for h in table._field_names:
		table.align[h] = 'r'
	for step in shotstatus._steps:
		if step in ('animatic',):
			continue
		stepdata = shotstatus.tasks_by_step.get(step) # type: StepEntry
		if stepdata:
			for status in project_statuses:
				if status in stepdata['tasks_by_status']:
					statusdata = stepdata.tasks_by_status[status]
					table.add_row([
					    step,
					    statuses[status],
					    statusdata.status_entity_count,
					    statusdata.status_frames,
					])
			table.add_row([
			    '', '',
			    stepdata.step_entity_count,
			    666,
				])
			table.add_row(['', '', '', ''])
	if print_:
		print(table)
	return table


def main(projectname, snapshot_dir='', print_=True, return_table=True):
	"""
	Get a `ShotStatus` instance for given project and save pickles. We will
	pickle both `data``, which contains the ShotStatus dict, with the following
	keys: ``(total_days_adjust, total_bid_days, _summary_statuses, total_entity_count,
	error_messages, _steps, total_worked, tasks_by_step, projectname, total_frames)``.

	... and a dict of task summary entries, keyed by step and status: ::
	"""
	# Get summary_statuses - a list of status groups. For example...
	#  {'DONE': [u'apr', u'wish', u'fin', u'rev', u'view', u'omt'],
	#   'NONE': [u'wtg', u'rdy'],
	#   'WORK': [u'ip', u'rej', u'tchk', u'tfix', u'hld', u'pend', u'run']}
	# this can be overridden in gui. If so, it is saved with Qshot's QSettings
	summary_statuses = tsconfig.summary_statuses()

	# Init the ShotStatus object. This is the main class that contains all the data
	shotstatus = ShotStatus(projectname, summary_statuses=summary_statuses)

	if print_ or return_table:
		table = print_table(
		    shotstatus,
		    project_statuses = [x.code for x in get_statuses('Task', projectname)],
		    statuses = dict((x.code, x.name) for x in get_statuses('Task', projectname)),
		    print_=print_
		)

	if return_table:
		return shotstatus, table
	else:
		return shotstatus

if __name__=='__main__':
	boo = main('sabeltann', SNAPSHOT_DIR % 'sabeltann')
	print_table(boo)