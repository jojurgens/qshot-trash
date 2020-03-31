# -*- coding: cp1252-*-
"""::
    .-.     .-.     .-.     .-.     .-.     .-.     .-.     .-.     .-.     .-.
  Truck\erTexas\TripleT\ruckers\Trucker\Tripler\TrupleT\runkTri\ppTrapp\Tresko \
  '     `-'     `-'     `-'     `-'     `-'     `-'     `-'     `-'     `-'     `

Read a csv exported from the Tripletex time logging system, and extract
task, user and hours from it.

Sum hours
=========
The last step when reading the TripperFlex csv is to sum up the complete number of hours worked on each
task. This is set on ``TruckerTexas.tasks``, where each entry contains
the data that will be saved to one task in Qshot. It looks more or less
like this: ::

    {'code': 'q003.0_anim',
        'id': 65261L,
        'link_type': 'Sequence',
        'step': 'anim',
        'metadata': {'days': [{'date': '2016-05-26',
                              'hours': 3.75,
                              'text': '2016-05-26 - Frode: 3.8 hours',
                              'user': 'Frode'}],
        'summary': [{'actual_days': 1,
                     'days': 0.5,
                     'end': '2016-05-26',
                     'start': '2016-05-26',
                     'user': 'Frode'}],
        'text': ['2016-05-26 - Frode: 3.8 hours'],
        'total_hours': 3.75,
        'users': {'Frode': {'days': [{'date': '2016-05-26',
                  'hours': 3.75,
                  'text': '2016-05-26 - Frode: 3.8 hours',
                  'user': 'Frode'}],
        'text': [],
        'total_hours': 3.75}}}

Update Qshot
============

    * Extract the relevant Tripletex entry for each shot's sequence. Each
      entry shows all the hours worked and all the artists for each step on
      the sequence, and is formatted like this:

    * Note that we will set the *same* values for each step's task on all
      shots in the sequence - since we're tracking work on a sequence by
      sequence basis, while the actual tasks are on a shot by shot basis. We
      should support both sequence based and shot-based workflows at some
      point in the future
"""

from __future__ import division as _division
__all__ = ('TruckerTexas set_seq_length main TIMING update_db_tasks'
           ' setup_ipython update_bid_days copy_seq_to_shot RAW_INPUT CSV_DIR').split(' ')

ENCODING = 'cp1252'

import sys
import csv

"""
CHANGE THE FOLLOWING IF TRIPLETEX CSV FORMAT CHANGES, AND HOPE FOR THE BEST
(this tells Python how to interpret the csv text)
Please read https://docs.python.org/2/library/csv.html#csv-fmt-params
"""
csv.register_dialect('Tripletex', delimiter=';', quotechar='"')

# ------------------------------------------------------------------------------
# tripletex column names. These may change at any point without warning!
NAME          = 'aktivitet navn'
USER          = 'ansatt'
DATE          = 'dato'
HOURS         = 'timer'
COMMENT       = 'kommentar'
EMPLOYEE_ID   = 'ansattnummer'
DEFAULT_STEPS = ['anim','light','comp']
HOURS_DAY     = 7.5
SEC_PER_DAY = {'layout': 40,
               'anim': 5.3,
               'knerten4': 5
               }
CSV_DIR       = 'S:/Schedule'
RAW_INPUT     = True
ROUND = 2

try:
	sys.path.append(r'S:\Schedule\qshot')
	from tripletex_ignore import IGNORE, IGNORE_EMPLOYEE_IDS
except:
	IGNORE, IGNORE_EMPLOYEE_IDS = [], []
sys.path.pop(-1)

NAME_CAN_START_WITH = ('asset','sequence','seq','shot','char:','char asset fx',
                       'prop:','set:', 'pre-prod: design')
STEP_NAMES = ('design', 'pre-prod: design') # Kill me, God
MAP_NAME_TO_TYPE = {'char:':'Asset', 'prop:':'Asset', 'set:':'Asset'}

DIGITS = list('0123456789,.')

print 'Running Tripletex Sync'
print '-'*80

import os, sys, time
import datetime as dt
import datetime
import re
from UserList import UserList
import warnings
warnings.simplefilter('ignore', UnicodeWarning)
# ------------------------------------------------------------------------------
goddamnit = sys.path[0] # Department of ugoy hacks

if __name__=='__main__':
	# Add qshot to sys.path
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

import qshot
from qshot import Path, sdict
import qshot.api as api
import qshot.api.db as db
import qshot.sql.model as m
import qshot._ipython
import qshot.config.tasks as config_tasks
import qshot.lib.helpers as h
import preview as tx_repr
from qshot.lib.debug import wing
import qshot.entities.project as projectconfig
from qconfig.naming import is_shotname

from qshot._timing import _print_table
import qshot.loggers2 as _log
LOG = _log.getLogger('qshot.tripletex', 1)
_log.setLevel(1)
_log.addSocketHandler(LOG)

def PRINT(x):
	print(x)

PRINT('Qshot %s' % qshot.__version__)
PRINT(__file__)

# ------------------------------------------------------------------------------

if __name__=='__main__':
	# Check for duplicate tasks. Old Qshot bug
	check_dupes = api.execute_query(("SELECT COUNT(code), code, projectname FROM  task"
	                                 " WHERE projectname in ('sabeltann', 'knutsen2', 'knerten5')"
	                                 " /* AND LINK_TYPE='Sequence' */"
	                                 " AND retired=0"
	                                 " GROUP BY projectname, code"))
	dupes = []
	for c in check_dupes:
		if c['COUNT(code)'] > 1:
			dupes.append(c)
	if dupes:
		PRINT('-'*50)
		print 'DUPLICATE TASKS:'
		print '\n'.join(map(str, dupes))
		print('Found duplicate tasks. Please tell Jo immediately, and delete'
		          ' them manually from Qshot.')
		raw_input('Press Enter to continue')

_SEQUENCE = '' # in case we want to test on just one sequence

def setup_ipython():
	from IPython.core.display import display, HTML
	def table(obj, **kwargs):
		display(HTML(obj._html(**kwargs)))

	def task_summary(tasks):
		bid_hours = sum([t.bid_days for t in tasks if t.bid_days])
		worked_hours = sum([t.worked for t in tasks if t.worked])
		LOG.notice('%i tasks       ' % len(tasks))
		LOG.notice('Bid Days:    %s' % round(bid_hours / 7.5, 2))
		LOG.notice('Worked Days: %s' % round(worked_hours / 7.5, 2))

	return wing, table, task_summary, display, HTML

class TruckerTexas(object):
	# The _classes dict lets us override what classes are used by this one.
	# It is populated at the bottom of the file.
	# There's a pattern for this, but I can't remember what it's called
	_classes = {}

	def __init__(self, projectname, path, steps=None, lazy=False,
	             entity_types=None, task_query_filters=None):
		LOG.info('TruckerTexas')
		self._csv_path = path
		self._projectname = projectname
		self._import_steps = steps or config_tasks.get_steps_all()
		self._steps_in_csv = None
		self._task_query_filters = task_query_filters

		if entity_types:
			if isinstance(entity_types, basestring):
				entity_types = [entity_types]
			if any([x not in ('Sequence','Asset') for x in entity_types]):
				raise qshot.exc.ArgumentError("entity_types can only be 'Sequence' and/or 'Asset'")
			self._entity_types = entity_types
		else:
			self._entity_types = ('Sequence','Asset')

		(self.logentries_resolved,
		 self.logentries_unresolved,
		 self.logentries_no_step,
		 self.logentries_ignored,
		 self._task_timelogs) = [], [], [], [], []

		if not lazy:
			self.read()

	def read(self):
		self._rows = self._read_csv()
		##for trow in self._rows:
		##	if trow['aktivitet navn'] not in ('PRODUSENT','PRE-PROD: STORYBOARD/ANIMATIC',
		##	                                  'PRE-PROD: PROSJEKTLEDER/LINE PRODUCER','ASSET SUPERVISOR','PRODUSENT'):
		##		data = dict((k, trow[k]) for k in ('aktivitet nummer','ansattnummer','dato','aktivitet navn','ansatt','kommentar','timer'))
		##		print data,','

		# Get database records for all users with employee_id set
		self._users = _get_users()

		# Get task records, steps and linked entities (name only)
		task_query = _get_tasks_from_db(self._entity_types,
		                                projectname=self._projectname,
		                                filters = self._task_query_filters)
		(self._tasks_by_name, self._steps_in_csv, self._entities) = task_query
		print('Got tasks from database')
		LOG.info('Got tasks from database, ho hey')
		sys.stdout.flush()

		# TripleRow needs task names to be lowercase. Converting the task names
		# to lower when initing each individual TripleRow instance was taking
		# forever, so do it once here. Doing this reduiced the total runtime
		# from 90 seconds to 10 for 5000 rows
		_tasks_by_lowercase_name = dict((k.lower(), v) for k,v in self._tasks_by_name.items())

		# Lower case entity names, same thing
		entitynames_lower = map(unicode.lower, self._entities)

		# Go through each line and parse them, unless they should be ignored
		for i, row in enumerate(self._rows):
			if i % 500 == 0:
				print('Reading row %i of %i' % ((i+1), len(self._rows)))
				sys.stdout.flush()

			tm = time.time()
			ignored = self._ignore_row(row)
			tm = _timing('read>ignore', tm)

			if ignored:
				self.logentries_ignored.append(_IgnoredTripleRow(row))
##				print self.logentries_ignored[-1]
			else:
				# --------------------------------------------------------------
				# Extract a `TripleRow` by reading the comment.
				# Each `TripleRow` represents one TripleTask, and may contain
				# entries for multiple entities:
				cls = self._classes['TripleRow']
				isinstance(cls, TripleRow) # IDE helper (main point of use)
				logentry = cls(self._import_steps, _tasks_by_lowercase_name,
				               entitynames_lower,
				               self._users, row, i+2)
				_timing('read>TripleRow', tm)
				# --------------------------------------------------------------

				if not logentry._row_step:
					# Row that may match a qshot task, but not with one of
					# the steps we're importing
					self.logentries_no_step.append(logentry)
				elif not logentry._tasks:
					self.logentries_unresolved.append(logentry)
				else:
					self.logentries_resolved.append(logentry)
				del(logentry)
			del(row)

		for logentry in self.logentries_resolved:
			# Split `TripleRow` into separate task entries
			logentry._task_entries = []
			for task in logentry._tasks:
				task_data = task.copy()
				task_data.update({'entity_type': logentry._entity_type,
				                  'step': logentry._row_step,
				                  '_critical_errors': logentry._critical_errors,
				                  '_timelog_entry': logentry,
				                  '_user': logentry._user,
				                  '_current_value_remaining': task['_current_value_remaining'],
				                  '_current_value_remaining': task['_current_value_remaining']})
				tm = time.time()
				ttimelog = _TaskWithTimeLog(task_data)
				_timing('read>_TaskWithTimeLog', tm)

				self._task_timelogs.append(ttimelog)
				logentry._task_entries.append(ttimelog)
				del(ttimelog, task_data, task)
			del(logentry)

		if not self.logentries_resolved:
			LOG.notice('No relevant Tripletex entries found in csv. Aborting')
			LOG.warn('No relevant Tripletex entries found in csv. Aborting')
			return

		if self._critical_errors():
			raw_input('Damn')
			sys.exit(0)

		self._warnings()

		tasks = self._make_summary()
		self.tasks = TaskSummaryList(tasks)
		LOG.info( 'Parsed %i lines in TruckerTexas csv' % len(self._rows))
		LOG.info( "Identified %i relevant Trucker entries\n" % len(self.logentries_resolved))

		if self.logentries_unresolved:
			PRINT('-'*100)
			print('Unable to figure out which tasks to use for the following CSV lines:')
			for x in self.logentries_unresolved:
				#PRINT('\t {NAME} {DATE} {USER} {COMMENT}'.format(**x))
				PRINT('\t {0} {1} {2} {3}'.format(x[NAME], x[DATE], x[USER], x[COMMENT]))
			print("To get rid of this warning for any rows, add the text\n"
			       "' QSHOT:IGNORE' to the comment in Tripletex - or edit\n"
			       r"S:\Schedule\qshot\tripletex_ignore.py")

		##if qshot.DEV:
		##	_print_table('reader', TIMING)
		##	_print_table('triplerow', tripletex_import_tripleRowCleanup.TIMING)

	def _read_csv(self):
		"""Extract each row in the csv to a dict"""
		with open(self._csv_path, 'rt') as f:
			reader = csv.reader(f, dialect='Tripletex')
			raw_rows = [row for row in reader]

		headers = [x.lower() for x in raw_rows[0]]
		rows = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]
		return rows

	def _ignore_row(self, row):
		ignore_entry = (self._projectname, row[NAME], row[DATE], row[USER])
		if not row[EMPLOYEE_ID]:
			raise Exception('Employee id missing for user %s' % row[USER])
		if int(row[EMPLOYEE_ID]) in IGNORE_EMPLOYEE_IDS:
			return True
		if ignore_entry in IGNORE:
			##print('ignore',ignore_entry)
			return True
		elif 'qshot:ignore' in row[COMMENT].lower():
			# Ignore rows that have the string 'qshot:ignore' in the comment
			##print(u'qshot:ignore (%s)' % row[COMMENT])
			return True
		elif not row[COMMENT]:
			# Ignore rows with no comment
			return True
		elif (not any([row[NAME].lower().startswith(x) for x in NAME_CAN_START_WITH])
		      and row[NAME].lower() not in STEP_NAMES):
			# Ignore rows where the Activity name doesnt start with
			# ('asset','sequence','seq','shot','char:','prop:','set:')
			return True
		return False

	def _make_summary(self):
		task_summaries = {}
		for task_timelog in self.logentries_resolved:
			for task_entry in task_timelog._task_entries:
				currrent_values = {'worked': task_entry._curent_value_worked,
				                   'remaining': task_entry._current_value_remaining}
				task_summaries.setdefault(task_entry.id, {'total_task_hours':0,
				                                          'current_values': currrent_values,
				                                          'id': task_entry.id,
				                                          'link_type': task_entry.link_type,
				                                          'days':[],
				                                          'text': [],
				                                          'users':{},
				                                          '_task_timelogs':[]
				                                          })

				task_summaries[task_entry.id]['_task_timelogs'].append(task_entry)
				del(task_entry, currrent_values)
			del(task_timelog)

		for task_id, tasksum_data in task_summaries.items():
			for task_timelog in tasksum_data['_task_timelogs']:
				username = task_timelog._user['shortname']
				tasksum_data['users'].setdefault(username, {'days': [],
								                            'total_user_hours': 0,
								                            'text':[]})
				row_data = {'step':  task_timelog.step,
							'user':  username,
							'date':  task_timelog.date,
							'hours': task_timelog.hours,
							'_timelog_entry': task_timelog,
							'text':  ('{0} - {1}: {2} hours'\
								      .format(task_timelog.date, username,
				                              round(task_timelog.hours, ROUND)))}

				tasksum_data['users'][username]['days'].append(row_data)
				tasksum_data['users'][username]['total_user_hours'] += task_timelog.hours
				tasksum_data['days'].append(row_data)
				tasksum_data['text'].append(row_data['text'])
				tasksum_data['total_task_hours'] += task_timelog.hours
				del(task_timelog, username, row_data)
			del(task_id, tasksum_data)

		summaries = []
		for task_id, tasksum_data in task_summaries.items():
			##task = self._tasks_by_id.get(task_id)
			task_summary = TaskSummary(reader=self,
			                        text        = tasksum_data['text'],
			                        code        = tasksum_data['_task_timelogs'][0]['code'],
			                        id          = task_id,
			                        link_type   = tasksum_data['link_type'],
			                        total_task_hours = tasksum_data['total_task_hours'],
			                        users       = tasksum_data['users'],
			                        days        = sorted(tasksum_data['days'],
			                                             key=lambda x: x['date']),
			                        current_values = tasksum_data['current_values'])
			summaries.append(task_summary)
			del(task_id, tasksum_data, task_summary)
		return summaries


	def print_logentries(self):
		for entry in self.logentries_resolved:
			entry.print_()
		LOG.notice( '-' * 80)
		LOG.notice( 'RESOLVED:   %i' % len(self.logentries_resolved))
		LOG.notice( 'UNRESOLVED: %i' % len(self.logentries_unresolved))
		LOG.notice( 'IGNORED:    %i' % len(self.logentries_no_step))


	def get_task(self, code):
		if self._critical_errors():
			return
		tasks = dict((x.code, x) for x in self.tasks)
		return tasks[code]


	def print_tasks(self):
		tasks_all = dict((x['id'],x) for x in self._tasks_by_name.values())
		for tid, data in task_summaries.items(): # tid = task_summaries.keys()[0]; data = task_summaries[tid]
			task = tasks_all.get(tid)
			LOG.notice( task['code'], '-', round(data['summary']['total_task_hours'],0), 'h')
			LOG.notice( '\t' + '\n\t'.join(data['summary']['text']))


	def _repr_html_(self):
		return tx_repr.repr_tripletext_reader(self)


	def rows(self, order_by='date_newest',
	         step=None, user=None, entity='', link_type='', unresolved=False,
	         min_hours=None, max_hours=None, hours=None, days=None,
	         min_date=None, max_date=None, date=None, week=None, this_week=False):
		"""
		Generates HTML table showing all Tripletex rows that contain Qshot tasks.

		This can called with a number of filtering arguments, to limit which rows
		are shown. For example:

		 `reader.rows(entity='stella', user='randi')`
		 `reader.rows(entity=['stella',hagbart'], user='randi')`
		 `reader.rows(min_date='2016-07-01')`
		 `reader.rows(step='model', week=25, min_hours=4)`

		 `reader.rows(entity = ['elias_lunvik','kula'],
					step = ['rig','shapes'],
					user = 'frode',
					min_date = '2016-06-01',
					max_date = '2016-06-30',
					order_by='entity')`

		`order_by` specifies how to sort the table. Possible values are *'entity'* (the linked entity's name), *'date_newest'* to sort by date with the newest first, and *'date_oldest'* to sort by date with the oldest first. The default is date_newest.

		The following filters are supported:


		| Argument      | Type       | Comment                                                         |
		|---------------|------------|-----------------------------------------------------------------|
		| `entity`      | str/list   | Asset or sequence name(s)                                       |
		| `step`        | str/list   | For example *'model'*, or *['model','rig']*                     |
		| `link_type`   | str        | *'Asset'* or *'Sequence'*                                       |
		| `unresolved`  | bool       | All rows with unknown words in comment                          |
		| `user`        | str        | The Qshot username (usually the first name)                     |
		| `min_hours`   | float      | Minimum number of hours worked (rounded off to nearest integer) |
		| `max_hours`   | float      | Maximum number of hours worked (rounded off to nearest integer) |
		| `week`        | int        | Calendar week number                                            |
		| `this_week`   | bool       | Nobody can remember which week this is                          |
		| `date`        | str        | For example `'2016-05-35'`                                      |
		| `min_date`    | str        | For example `'2016-05-35'`                                      |
		| `max_date`    | str        | For example `'2016-05-35'`                                      |


		"""
		if self._critical_errors():
			return
		filters = locals().copy()
		del(filters['self'])
		if filters.pop('this_week'):
			if filters['week']:
				warnings.warn("'week' argument is ignored when 'this week' is True")
			y,w,dow = dt.datetime.now().isocalendar() # DOW = day of week
			filters['week'] = w

		return tx_repr.ReaderRowsPreview(self.logentries_resolved, **filters)

	def _warnings(self):
		warns = []
		for x in self.logentries_resolved:
			if x._warnings:
				warns.extend(x._warnings)
		if warns:
##			print '*'*100
##			print '\nWARNINGS:'
##			print '\n'.join(warns)
##			print '*'*100
			warnings.warn('None-critical errors - some tasks may not be imported correctly. Please see the script output for details')


	def _critical_errors(self):
		if any([x._critical_errors for x in self._task_timelogs]):
			errors = []
			for x in self._task_timelogs:
				errors.extend(x._critical_errors)
			errors = sorted(set(errors))
			print('*'*100)
			print('\nCRITICAL ERRORS:')
			print('\n'.join(errors))
			print(u'No changes made. Please make sure that all Tripletex'
			      ' users exists in Qshot and the employee id has been set.\n')
			print('*'*100)
			LOG.critical('; '.join(errors))
			return True
		return False

	@property
	def shot_tasks(self):
		return self.tasks.shot_tasks()

	@property
	def asset_tasks(self):
		return self.tasks.shot_tasks()


def _get_tasks_from_db(entity_types, projectname, filters=''):
	"""
	Get task records, steps and linked entities (name only).
	This assumes that task are named correctly - things may fail otherwise"""
	assert isinstance(entity_types, (list, tuple)), TypeError('entity_types')
	link_type = "= '%s'"%entity_types[0] if len(entity_types)==1 \
	    else "IN ('Sequence','Asset')"
	if filters:
		filters = ' AND %s ' % filters
	else:
		filters = ''

	querystr = ("SELECT id,code,step,link_type,"
		        " worked AS _curent_value_worked,"
		        " remaining AS _current_value_remaining"
		        " FROM Task"
		        " WHERE projectname='%s'"
		        " AND retired=0"
		        " AND link_type %s"
	            "%s"
		        " AND step!='stbrd_1'"
		        " ORDER BY code") % (projectname, link_type, filters)
	tasks = api.execute_query(querystr)

	task_linked_entities = []
	for t in tasks:
		task_linked_entities.append('_'.join(t['code'].split('_')[:-1]))
	task_linked_entities = sorted(set(task_linked_entities))

	steps = list(set([x['step'] for x in tasks]))
	tasks_by_name = dict((x['code'],x) for x in tasks)

	LOG.debug( 'Fetched %i tasks from Qshot, for %i entities' \
	      % (len(tasks), len(task_linked_entities)))
	return tasks_by_name, steps, task_linked_entities


def _get_users():#"""Get database records for all users with employee_id set"""
	users = api.execute_query(("SELECT id,code,shortname,employee_id FROM User"
	                           " WHERE employee_id IS NOT NULL"
	                           " AND retired=0"
	                           " ORDER BY code"))
	users = dict((x['employee_id'], x) for x in users)
	return users


def _get_shots(projectname):
	shotdata = api.execute_query(("SELECT code,sequence_id,sec_per_day,cut_duration"
	                              " FROM Shot"
	                              " WHERE projectname='%s' AND retired=0"
	                              " AND status!='omt'"
	                              " ORDER BY code") % projectname)
	shots = dict((x['sequence_id'], []) for x in shotdata)
	for x in shotdata:
		shots[x['sequence_id']].append(x)
	return shots


class TripleRow(sdict):
	"""
	The ``TripleRow`` class takes a single csv row and extracts all relevant information from it.

	Since each row may contain hours logged on multiple tasks, a ``TripleRow`` may
	contain task entries for the same step, but for several different tasks on multiple entities:

	The original TripleTex entries look like this: ::

		Aktivitet navn    ansatt      timer     kommentar
		---------------   ----------  -------   ----------------------------------------
		SEQ: 01 Layout    Frode       7.5       q001.0
		SEQ: 01 Layout    Frode       5         q001.0,q002.0
		SEQ: 03 Anim      Frode       5.6       q002.0
		SEQ: 03 Anim      Frode       7         q001.0,q002.0,q003.0
		---------------   ----------  -------   ----------------------------------------

	We use the names of Tripletex tasks to figure out which rows should be matched
	to Qshot tasks. The naming is *'{entity_type} {weight} {step}'* - for example
	*'ASSET 01 model'* or *'SEQ: 03 anim'*. The artist then enters the name of the
	asset or sequence worked on in the Tripletex task's comment field.

		>>> reader = TruckerTexas('kutoppen',
		...                       'S:/schedule/tripletex_kutoppen.csv',
		...                        steps=['layout','block','anim'])
		>>> reader.logentries_resolved
		[<TripleRow(layout:q002.0 - Frode, 2016-05-26)>,
		 <TripleRow(layout:q001.0,q002.0 - Frode, 2016-05-26)>,
		 <TripleRow(anim:q002.0 - Frode, 2016-05-26)>,
		 <TripleRow(anim:q001.0,q002.0,q003.0 - Frode, 2016-05-26)>]


		>>> reader.logentries_resolved[3].__dict__
		   {'_critical_errors': [],
			'_entities': ['q002.0', 'q003.0'],
			'_entities_unresolved': ['q004.0'],
			'_entity_type': 'Sequence',
			'_hours': 3.75,
			'_step': 'anim',
			'_task_entries': [<_TaskWithTimeLog>, <_TaskWithTimeLog>],
			'_tasks': [{'code': 'q002.0_anim', 'id': 65260L, 'link_type': 'Sequence', 'step': 'anim'},
					   {'code': 'q003.0_anim', 'id': 65261L, 'link_type': 'Sequence', 'step': 'anim'}],
			'_user': {'employee_id': 16,
					  'id': 45,
					  'shortname': 'Frode'},
			'aktivitet navn': 'SEQUENCE: 02 Anim',
			'ansatt': 'Frode Mohrsen',
			'ansattnummer': 16,
			'dato': '2016-05-26',
			'kommentar': 'q002.0,q003.0,q004.0',
			'timer': 7.5,
			'uke': 21,
			<...>}

	Those csv rows that are resolved, and whose step is included in the
	``step`` argument, are added to ``TruckerTexas.logentries_resolved``.
	Each of these are instances of ``TripleRow``. ::

	Most of the parsing and resolving - to connect the csv data to the relevant Qshot tasks,
	is done by ``TripleRow``.
	"""

	##class EntityHourEntry(object):
	##	def __init__(self, entity, hours, word):
	##		self.entity = entity
	##		self.hours = hours
	##		self.word = word
	##	def __repr__(self):
	##		return '<EntityHourEntry %s/%s/%s>' % entity, hours, word

	def __init__(self, import_steps, tasks_all, entitynames_lower, users, data, row_number):
		tm_total = time.time()

		self._critical_errors = []
		self._warnings = []
		# Need some method to resolve Tripletex step names against Qshot. Just hack it for now
		if data[NAME]=='CHAR ASSET FX':
			self._row_step = 'assfx'
		else:
			self._row_step = data[NAME].split(' ')[-1].lower()
		tm = _timing('a', tm_total)

		self._entities_unresolved = []
		##self._tasks_unresolved = []
		self._no_task_found = []
		self._words = []
		self._row_number = row_number
		tm = _timing('b', tm)

		self._task_linked_entities_lower = entitynames_lower # map(unicode.lower, task_linked_entities)
		tm = _timing('c', tm)
		self._tasks_all_lower = tasks_all # dict((k.lower(), v) for k,v in tasks_all.items()) OH GOD NO!
		tm = _timing('d', tm)

		##self._resolved_hours = None

		# cast data to float or int where applicable
		tm = time.time()
		self._cast_to_int_or_float(data)
		tm = _timing('_cast_to_int_or_float', tm)

		self.__dict__.update(data)
		self.data = data

		if not data[COMMENT]:
			raise Exception('no comment')

		# Split comment by comma, then look for entries with or without hours specified
		self._parse_comment(self[COMMENT], self._tasks_all_lower, self._task_linked_entities_lower)
		tm = _timing('_parse_comment', tm)

		# Extract step and entity type from row - eg 'ASSET: 02 Model'
		self._set_row_step_etype(import_steps)
		tm = _timing('_set_row_step_etype', tm)

		# Match employee_id in CSV to corresponding Qshot user.
		self._set_user(users)
		tm = _timing('_set_user', tm)

		self._set_hours()
		_timing('_set_hours', tm)
		_timing('init', tm_total)
		self

	def __repr__(self):
		x = self
		x = "<TripleRow({tasks} - {user}, {date}, {numtasks} task{s}/{hours} hours \"{comment}\") at {address}>"\
	       .format(tasks    = ','.join([t['code'] for t in x._tasks]),
	               user     = x._user['shortname'] if x._user else 'NONE',
	               date     = x.data[DATE],
	               hours    = x[HOURS],
	               numtasks = len(x._tasks),
	               s        = '' if len(x._tasks) == 1 else 's',
	               comment  = x[COMMENT],
	               address = hex(id(x)).upper().replace('X', 'x'))
		return x


	def _parse_comment(self, comment, all_tasks, task_linked_entities):
		"""
		* First clean up commas - they're used as separators, but users may
		  accidentally use commas for decimals instead of dot.
		* Split comment by comma, then look for entries with or without hours specified
		  For example 'seq1,seq2' - or 'seq1:1, seq2:3' - and so on
		* Hook up tasks
		"""

		# Double check goddamn Michelle tasks
		##if 'q005' in comment:
		##	if 'q005_003.0' in comment:
		##		print("HGHGKGKJGK&PT(TO&O*TO")
		##	comment = comment.replace('q005.0_s002.0, q005_003.0', 'q005.0')
		##	print '\n',self[NAME], self[USER].split(' ')[0], comment, self[HOURS]
        ##
        ##
		##"""
		##SEQ: ANIM Yaprak   q005.0                          2.5     2.5
		##SEQ: ANIM Michelle q009.0_s016.0, q005.0_s002.0    7.5     3.75
		##SEQ: ANIM Michelle q005.0_s002.0, q005_003.0       7.5     7.5
		##SEQ: ANIM Michelle q009.0, q005.0,  q005.0         7.5     3.75
		##SEQ: ANIM Michelle q005.0                          7.5     3.75
		##"""

		if '#' in comment:
			# Secret commenting functionality - we only use this for unit testing for now
			secret_comment = comment.split('#')[-1].strip()
			comment = comment.split('#')[0].strip()

		# First split comment by commas, so we get 'foo,bar:2' > ['foo','bar:2']
		split_commas =  [x.strip() for x in comment.strip().split(',') if x.strip()]
		if len(split_commas)==1:
			comment2 = split_commas[0] # only one entry
		else:
			# Oh man, I don't rembember what this is good for, since we just
			# reconstruct the comment string WITH commas again afterwards
			comment2 = []
			for i, chunk in enumerate(split_commas):
				if not chunk:
					pass # redundant
				elif i==len(split_commas)-1:
					comment2.append(chunk)
				elif chunk[-1].isdigit() and split_commas[i+1] and split_commas[i+1][0].isdigit():
					comment2.append(chunk+'.')
				elif chunk.strip()[-1].isdigit() and split_commas[i+1] and split_commas[i+1][0].isdigit():
					# should we strip?
					comment2.append(chunk+'.')
				else:
					comment2.append(chunk+',')

		# Split comment by comma, then look for entries with or without hours specified
		# For example 'seq1,seq2' - or 'seq1:1, seq2:3' - and so on
		entities_hours = {}
		words = re.sub(' +',' ',''.join(comment2).replace(',',' '))
		words = [x.strip() for x in words.split(' ') if x]

		def _convert_shotnames(words):
			# If user has written shotname, convert to seqname\
			convert_shotname = False
			for i, word in enumerate(words):
				if is_shotname(word):
					words[i] = word.split('_')[0]
					convert_shotname = True
			if convert_shotname:
				words = h.list_unique(words)
			return words

		words2 = _convert_shotnames(words[:])
		if words!=words2:
			print 'Shotnames to seq:', words, '>', words2

		self._words = [w.lower() for w in words2]
		self._words_resolved, self._words_unresolved = [], []

		for w in self._words:
			if ':' in w:
				splat = [x.strip() for x in w.lower().split(':')]
				if len(splat)==2:
					# hours specified in comment - eg 'seq1:1, seq2:3'
					entity, hours = splat
				else:
					print '*'*80
					print 'WARNING'
					try:
						msg =  (u"    Failed to parse comment entry '%s' in line %s."
						       " The comment will be ignored.") % (x, self._row_number)
						print(msg)
						self._warnings.append(msg)
					except UnicodeDecodeError:
						msg = ("    Failed to parse comment entry in line %s, probably because certain Scandinavian letters were used. "
						       " The comment will be ignored.") % (self._row_number)
						print(msg)
						self._warnings.append(msg)
					print '   ',self[NAME], '-', self[USER], '-', self[DATE]
					print "    User comment: '%s'" % self[COMMENT].strip()
					entity, hours = w, None
					print '*'*80
			else:
				# Single entity mentioned in comment
				entity, hours = w, None

			if entity.endswith(self._row_step):
				# User put task name in comment, not just entity name
				entity = entity.replace('_'+self._row_step, '')

			if entity in task_linked_entities:
				# Entity mentioned in comments found in list of db task entities
				# Add the hours value to entities hours - eg {'q050.0': '0.5'}
				entities_hours[entity] = hours
				self._words_resolved.append(w)
			else:
				self._words_unresolved.append(w)
				self._entities_unresolved.append(entity)

		# Hack to highlight unresolved words in Jupyter table
		self._wordstring = self._highlight_comment_words()

		# Hook up tasks
		self._tasks = []
		for entity, hours in entities_hours.items():
			if hours:
				if not all([x in DIGITS for x in hours]):
					##print (u'\nERROR line %i - Failed to extract hours from comment by %s on %s:\n    "%s"'
					##       % (self._row_number, self[USER], self.dato, self[COMMENT]))
					##self._warnings.append(u'Failed to extract hours - got %s' % hours)
					hours = None
				else:
					if hours=='.0.5':
						# fuuuuuuck
						hours = '0.5'
					try:
						hours = float(hours)
					except ValueError:
						msg = ('WARNING line %i - Could not convert %s to a decimal value.'
						       ' (%s/%s - "%s")') % (self._row_number, hours, self.dato, self.ansatt, self.kommentar)
						self._warnings.append(msg)
						print(msg)
						hours = 0
			else:
				hours = None

			task_code = entity + '_' + self._row_step
			if task_code not in all_tasks.keys():
				self._no_task_found.append([entity, hours])
				try:
					wrn = ('WARNING line %i - No matching task: %s %s, %s - "%s"'\
					       % (self._row_number, self[NAME], self[USER], self.dato, self[COMMENT]))
				except:
					wrn = 'WARNING line %i - No matching task: %s - "%s"' \
					    % (self._row_number, self.dato, self[COMMENT])
				print(wrn)
				self._warnings.append(wrn)

			else:

				self._tasks.append({'entity': entity,
					                'hours': hours,
					                'step': self._row_step,
					                'date': self.data[DATE]})
				if task_code in all_tasks.keys():
					self._tasks[-1].update(all_tasks[task_code])
				##print self.kommentar, '-', entity, '/', hours, '-', self['aktivitet navn'], self._row_step

##		if self._resolved_hours and self[HOURS] != self._resolved_hours:
##			print '-'*80
##			print 'WARNING'
##			print (u"    Failed to resolve all hour entries in line %s." % self._row_number)
##			print self[HOURS] , self._resolved_hours
##			print '   ',self[NAME], '-', self[USER], '-', self[DATE]
##			print "    User comment: '%s'" % self[COMMENT].strip()
##			self._warnings.append("Failed to resolve all hour entries in line %s." % self._row_number)
##			print '-'*80
		self

	def _highlight_comment_words(self):
		# Hack to highlight unresolved words in Ipython table
		# I'm so sorry for this being ugly
		"""
		crate_kjapp_model:added lanterns bunting_model:scale fix gaffeltruck1_model:publish fix planks_model:publish fix bolt_and_nut_model:scale fix barnehagetante_model:uv fix
		crate_kjapp_model:added lanterns, bunting_model:scale fix, gaffeltruck1_model:publish fix, planks_model:publish fix, bolt_and_nut_model:scale fix, barnehagetante_model:uv fix,
		"""
		fy_faen = self[COMMENT].strip().replace(',',', ').replace('   ',' ').replace('  ',' ').split(' ')
		for x in self._words_unresolved:
			for i, w in enumerate(fy_faen):
				if x==w.replace(',',''):
					fy_faen[i] = '<font color=red>%s</font>' % x
		self._wordstring = self[COMMENT] + '<br>' + ' '.join(fy_faen)
		self._wordstring = ' '.join(fy_faen)
		return self._wordstring


	def _set_row_step_etype(self, steps):
		"""Extract step and entity type from row - eg 'ASSET: 02 Model'"""
		# eg 'ASSET: 02 Model'
		words = self[NAME].lower().split(' ')
		etype = words[0].replace(':','').capitalize()
		if any([words[0].startswith(x) for x in MAP_NAME_TO_TYPE]):
			etype = MAP_NAME_TO_TYPE[words[0]]
		# Hack hack hack
		if self._row_step=='assfx':
			step = 'assfx'
		else:
			step = words[-1]
			if step!=self._row_step:
				qshot.RAISE_HELL('step')

		if step=='design':
			# yet another hack. This time so we don't have to bother Sylvia with\
			# adjusting stuff to this idiotic system
			self._entity_type, self._row_step = 'Asset', 'design'
		elif step in steps\
		   and etype in ('Asset','Sequence','Seq','Shot'):
			self._entity_type, self._row_step =  etype, step
		elif step=='assfx' and etype in ('Char', 'Asset'):
			self._entity_type, self._row_step =  etype, step
		else:
			self._entity_type, self._row_step = '', ''
		if self._entity_type=='Seq':
			self._entity_type = 'Sequence'


	def _set_hours(self):
		"""
		Handle entries without hours entered in comment, including where OTHER
		tasks on the same row has hour comments
		"""
		# For entities that have no hours entered in the comment, decide average
		# by first subtracting hours entered on any other entities in comment,
		# then divide the remaining task hours by number of entities without
		# hours in comment.
		entries_w_hours  = [x for x in self._tasks if x['hours'] is not None]
		entries_wo_hours = [x for x in self._tasks if x['hours'] is None]
		specified_hours  = sum([float(x['hours']) for x in entries_w_hours])
		remaining_hours = (self[HOURS] - specified_hours)
		if entries_wo_hours:
			remaining_hours  /= len(entries_wo_hours)
		for entry in entries_wo_hours:
			entry['hours'] = remaining_hours


	def _set_user(self, users):
		"""
		Match employee_id in CSV to corresponding Qshot user.

		All Qvisten employees have an id number that is used in Tripletex,
		and is added to the user record in Qshot as well.
		"""
		self._user = users.get(self[EMPLOYEE_ID])
		if not self._user:
			try:
				username = '%s, ' % str(self.ansatt)
			except:
				username = ''
			message = ('Could not find matching user for %semployee id %s.') % (username, self.ansattnummer)
			self._critical_errors.append(message)


	def _cast_to_int_or_float(self, data):
		data_updates = {}
		for k,v in data.items():
			if k==DATE:
				data_updates[k] = tx_repr.strptime(v)
				continue
			elif k==COMMENT:
				continue

			##if k==HOURS:
			##	data_updates[HOURS] = float(data[HOURS].replace(',','.')) # hour entry for whole record

			if v and all([x.isdigit() for x in v]):
				data_updates[k] = int(v)
			elif v and all([x in DIGITS for x in list(v)]):
				# floats may be written as 1.0 or 1,0 - so we're checking for both
				data_updates[k] = float(v.replace(',','.'))
		data.update(data_updates)
		del(data_updates)


class _IgnoredTripleRow(sdict):
	def __repr__(self):
		x = self
		try:
			x = "<_IgnoredTripleRow({aktivitet navn} - {ansatt}, {dato}, \"{kommentar}\") at {address}>"\
			   .format(address = hex(id(x)).upper().replace('X', 'x'), **self.__dict__)
		except UnicodeEncodeError:
			x = "<_IgnoredTripleRow({dato}) at {address}>"\
			   .format(address = hex(id(x)).upper().replace('X', 'x'), **self.__dict__)
		return x


class _TaskWithTimeLog(sdict):
	"""
	For each ``TripleRow``, we create *any number of* ``_TaskWithTimeLog``
	instances. Each ``_TaskWithTimeLog`` represents one Qshot task. Again, each
	``TripleRow`` may contain multiple entities, so if a ``TripleRow``
	for the step *model* refers to three assets, we create three separate
	``_TaskWithTimeLog`` instances.

	Since the artists usually work on one task for several days, there will be
	multiple ``_TaskWithTimeLog`` instances per task - one for each day. ::


	  {'_critical_errors': [],
	   '_current_value_remaining': None,
	   '_curent_value_worked': 1.13,
	   '_timelog_entry': <TripleRow(bunny_model - Steven, 2016-09-07) at 0x6039870>,
	   '_user': {'code': u'Steven_Elvesaeter', 'employee_id': 9L, 'id': 249, 'shortname': u'Steven'},
	   'code': u'bunny_model',
	   'date': '2016-09-07',
	   'entity': 'duppe',
	   'entity_type': 'Asset',
	   'hours': 7.0,
	   'id': 61994L,
	   'link_type': u'Asset',
	   'step': 'look'}

	Instances of this class are created by ``TruckerTexas.read()``. This is
	done to each member of ``TruckerTexas.logentries_resolved``.

	**Todo: this is probably what we'll use for Sql records.**
	"""
	def __init__(self, *args, **kwargs):
		super(_TaskWithTimeLog, self).__init__(*args, **kwargs)


class TaskSummary(sdict):
	"""
	Summary of all TripleRow entries for ONE task. Instanced by ``TruckerTexas._make_summary()``.
	Each `TaskSummary` entry contains the data that will be saved to one task in
	Qshot. It looks more or less like this: ::

		{'code': 'q003.0_anim',
			'id': 65261L,
			'link_type': 'Sequence',
			'step': 'anim',
			'metadata': {'days': [{'date': '2016-05-26',
								  'hours': 3.75,
								  'text': '2016-05-26 - Frode: 3.8 hours',
								  'user': 'Frode'}],
			'summary': [{'actual_days': 1,
						 'days': 0.5,
						 'end': '2016-05-26',
						 'start': '2016-05-26',
						 'user': 'Frode'}],
			'text': ['2016-05-26 - Frode: 3.8 hours'],
			'total_hours': 3.75,
			'users': {'Frode': {'days': [{'date': '2016-05-26',
					  'hours': 3.75,
					  'text': '2016-05-26 - Frode: 3.8 hours',
					  'user': 'Frode'}],
			'text': [],
			'total_hours': 3.75}}} ::

	  <_TaskData(fiskebaat_look:63510) Jonas, Ola.Haldor - 2 days/7.91 hours at 0x743C3B0>

  	  {'code': 'fiskebaat_look',
	   'current_values': {'remaining': -0.06, 'worked': 1.06},
	   'days': [{'date': '2016-09-09', 'hours': 7.5,  'step': 'look', 'text': '2016-09-09 - Jonas: 7.5 hours', 'user': 'Jonas'},
	            {'date': '2016-12-12', 'hours': 0.41, 'step': 'look', 'text': '2016-12-12 - Ola.Haldor: 0.41 hours', 'user': 'Ola.Haldor'}],
	   'id': 63510L,
	   'link_type': 'Asset',
	   'reader': <__main__.TruckerTexas object at 0x05CF3930>,
	   'summary': [{'actual_days': 1, 'days': 1.0,  'end': '2016-09-09', 'start': '2016-09-09', 'user': 'Jonas'},
	               {'actual_days': 1, 'days': 0.06, 'end': '2016-12-12', 'start': '2016-12-12', 'user': 'Ola.Haldor'}],
	   'text': ['2016-12-12 - Ola.Haldor: 0.41 hours',
	            '2016-09-09 - Jonas: 7.5 hours'],
	   'total_task_hours': 7.9133,
	   'users': {'Jonas': {'days': [{'date': '2016-09-09', 'hours': 7.5,  'step': 'look', 'text': '2016-09-09 - Jonas: 7.5 hours', 'user': 'Jonas'}],
	                       'text': [],
	                       'total_user_hours': 7.5},
	             'Ola.Haldor': {'days': [{'actual_days': 1, 'days': 0.06, 'end': '2016-12-12', 'start': '2016-12-12', 'user': 'Ola.Haldor'}],
	                            'text': [],
	                            'total_user_hours': 0.41}}}
	"""

	def __init__(self, *args, **kwargs):
		super(TaskSummary, self).__init__(*args, **kwargs)
		self.summary = []
		for username, user_data in self.users.items():
			# Why is this done here and not by TruckerTexas._make_summary()?
			user_entry = {
				'user':        username,
				'actual_days': len(user_data['days']),
				'days':        round(user_data['total_user_hours'] / HOURS_DAY, ROUND),
				'start':       user_data['days'][0]['date'],
				'end':         user_data['days'][-1]['date']
			}
			self.summary.append(user_entry)

		self.summary = sorted(self.summary, key=lambda x: x['start'])

		for i, day in enumerate(self.days):
##			day = self.days[i] = day.copy()
			for k, v in day.items():
				if k.startswith('_'):
					del(day[k])
##		self.data = dict((k,v) for k,v in self.__dict__.items())

	def __repr__(self):
		# eg <_TaskData(herring_model:62262) Henrik, Ola.Haldor - 4 days/5.86 hours at 0x779C870>
		return tx_repr.TaskData_repr(self)

	def _repr_html_(self):
		return tx_repr.TaskData_repr_html(self)


class TaskSummaryList(UserList):
	"""List of ``TaskSummary`` entries. This is mainly used for IPython printing."""
	def __init__(self, data):
		self.data = data
	def _repr_html_(self, return_data=False):
		columns = ['<br>Task Name', 'Qshot<br>id', '<br>Users', 'Total<br>Hours',
		           'Current<br>Worked', 'Update<br>Worked', 'Current<br>Remaining', 'Change']
		rows = []
		for task in self:
##			current_worked_days = task['current_values']['worked']
			total_task_hours    = task['total_task_hours']
			total_task_days     = round(total_task_hours / HOURS_DAY, ROUND)
			change              = task['current_values']['worked'] != total_task_days
##			change = round(current_worked_days * HOURS_DAY, ROUND) != round(total_task_hours, ROUND)
##			change = round(current_worked_days * HOURS_DAY, ROUND) != round(total_task_hours, ROUND)
			rows.append([task['code'],
			             task['id'],
			             ', '.join(task.users.keys()),
			             round(total_task_hours, ROUND),
			             task['current_values']['worked'],
			             round(total_task_hours / HOURS_DAY, ROUND),
			             task['current_values']['remaining'],
			             change])
		rows = sorted(rows, key=lambda x: x[0])
		if return_data:
			return columns, rows

		import jinja2
		html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
		html = html.render(headers=columns, rows=rows)
		return html

	def write_csv(self, path=''):##, order_by='code'):
		headers, rows = self._repr_html_(return_data=True)
		text = [u'\t'.join(headers)]
		for row in rows:
			text.append(u'\t'.join(map(unicode, row)))
		LOG.notice( u'\n'.join(text))
		Path(path).write(u'\n'.join(text))

	def changes(self):
		tasks = []
		for task in self:
			total_task_hours    = task['total_task_hours']
			total_task_days     = round(total_task_hours / HOURS_DAY, ROUND)
			change              = task['current_values']['worked'] != total_task_days
			if change:
				tasks.append(task)
		return TaskSummaryList(tasks)

	def asset_tasks(self):
		tasks = [x for x in self if x.link_type=='Asset']
		return TaskSummaryList(tasks)

	def shot_tasks(self):
		tasks = [x for x in self if x.link_type=='Sequence']
		return TaskSummaryList(tasks)


def set_seq_length(projectname, seqs=None, preview=False, commit=True): # fixme: Move this to maintenance
	tm = time.time()
	changes = []
	if not seqs:
		seqs = m.Sequence.find(m.Sequence.projectname==projectname,
			                   joinedload=['shots'])
	LOG.debug('Update sequence length & shot count on %i seqs' % len(seqs))

	for seq in seqs:
		shots = [s for s in seq.shots
		         if s.cut_duration and not s.retired and s.status!='omt']
		shot_count = len(shots)
		seq_length = sum([s.cut_duration for s in shots])

		if seq_length != seq.cut_duration:
			LOG.debug( '%s: Change length from %s to %s' % (seq.code, seq.cut_duration, seq_length))
			changes.append([seq, 'cut_duration', seq_length])

		if shot_count != seq.shot_count:
			LOG.debug( '%s: Change shotcount from %s to %s' % (seq.code, seq.shot_count, shot_count))
			changes.append([seq, 'shot_count', shot_count])

		# Just to be on the safe side - no wait, this is covered already
		if seq.cut_duration is None and not seq_length and shots:
			qshot.RAISE_HELL('UPDATE Sequence SET cut_duration = 0 WHERE id=%s;' % seq.id)
			changes.append([seq, 'cut_duration', 0])
		if seq.shot_count is None and not shot_count and shots:
			qshot.RAISE_HELL('UPDATE Sequence SET shot_count = 0 WHERE id=%s;' % seq.id)
			changes.append([seq, 'shot_count', 0])

	if changes and commit:
		if preview:
			raise qshot.exc.ArgumentError("Cannot update database when 'preview' is True")

		for seq, attr, value in changes:
			setattr(seq, attr, value)
		LOG.debug('Commit changes')
		m.Sequence.commit()
	else:
		LOG.nag('No changes')


def update_db_tasks(entity_type, projectname, task_summaries, commit=False, csv_path='',
                    raw_input_=False, print_changes=True, preview=False):
	"""
	Takes a ``TaskSummaryList`` containing ``TaskSummary`` instances.
	Each ``TaskSummary`` represents all TripleRow entries for ONE task. It shows all
	the hours worked and all the artists for each step on the sequence.

	Note that we will set the *same* values for each step's task on all shots
	in the sequence - since we're tracking work on a sequence by sequence basis,
	while the actual tasks are on a shot by shot basis. We should support both
	sequence based and shot-based workflows at some point in the future
	"""
	if preview:
		commit, print_changes = False, True
	options = {'commit': commit, 'csv_path': csv_path, 'entity_type': entity_type,
	           'raw_input': raw_input_, 'print_changes': print_changes, 'preview': preview}
	del(commit, csv_path, raw_input_, print_changes, entity_type)

	if not options['commit'] and not options['preview']:
		warnings.warn('commit is False, so no changes will be applied')

	#---------------------------------------------------------------------------

	#UPDATES = {}
	BATCH_UPDATES = {}
	ADD_BATCH_ENTRY = _add_batch_entry
	#updates_text = []
	##def _stupidprnt(x):
	##	LOG.notice( x)
##	assert isinstance(steps, (list,tuple)), TypeError('steps should be list')

	#---------------------------------------------------------------------------

	task_ids = [x['id'] for x in task_summaries]

	# `task_summaries` is dict of `TaskSummary` entries, keyed by dbtask id
	task_summaries = dict((x['id'],x) for x in task_summaries)
	if options['entity_type']=='Asset':
		LOG.nag('Fetch %i asset tasks' % len(task_ids))
		db_tasks = m.Task.find(m.Task.id.in_(task_ids),
		                       m.Task.asset_id != None,
		                       joinedload=['asset'],
		                       precommit=qshot._NOCOMMIT)
	elif options['entity_type']=='Sequence':
		LOG.nag('Fetch %i seq tasks' % len(task_ids))
		db_tasks = m.Task.find(m.Task.id.in_(task_ids),
		                       m.Task.sequence_id != None,
		                       joinedload=['shot','sequence'],
		                       precommit=qshot._NOCOMMIT)
	else:
		LOG.nag('Fetch %i tasks (any link type)' % len(task_ids))
		db_tasks = m.Task.find(m.Task.id.in_(task_ids),
		                       joinedload=['shot','asset','sequence'],
		                       precommit=qshot._NOCOMMIT)

	if any([x.sequence_id for x in db_tasks]):
		shots = _get_shots(projectname)
	del(task_ids,x)

	#---------------------------------------------------------------------------


	for i, dbtask in enumerate(db_tasks):
		#LOG.nag2('Update %s' % dbtask)
		# `tasksummary` is a `TaskSummary` instance, which contains
		# all log entries for one task, and the `total_task_hours` value
		tasksummary = task_summaries.get(dbtask.id)
		if not tasksummary:
			raise Exception('Failed to get task summary for %s' % dbtask)

		if 1:
			# WORKED -----------------------------------------------------------
			# `total_task_hours` is the sum of all `TripleRow` instances per task,
			# which gives us the total number of days worked on it
			worked = round(tasksummary['total_task_hours'] / HOURS_DAY, ROUND)
			if worked != dbtask.worked:
				ADD_BATCH_ENTRY(dbtask, 'worked', worked, BATCH_UPDATES)
##				dbtask.worked = worked # shouldnt set this on task now
##			# On tasks that have no worked days, we should still have bid_days
##			# (initial/default number of days alotted to task).
##			# But if bid_days haven't been set, there's nothing more to do
##			# TODO: Not entirely sure about this
##			if not dbtask.bid_days or not dbtask.worked:
##				dbtask # breakpoint 2016-06-01
##				continue

			# BID DAYS ---------------------------------------------------------
			if dbtask.link_type == 'Asset':
				# Asset was disabled for a while. Let's see if it still works...

				# If this is an asset task, we'll use the bid_days that have
				# been set manually
				bid_days = dbtask.bid_days

			elif dbtask.link_type=='Sequence':
				##print(dbtask.bid_days, dbtask.code)
				if dbtask.status=='omt':
					LOG.debug('Skip %s - status is Omit' % dbtask.code)
					continue # fix this - and should this only be on Sequence tasks?

				# Just set seq bid_days right away if needed and fuck all,
				# since seq length may have changed since last time
				seq = dbtask.sequence
				x, seq_shots = None, None
				fps = seq.project.fps or 24

				# Use default for layout; Shot.sec_per_day OR default for anim
				if dbtask.step=='layout':
					# 2019-06-11 change: This is done by update_bid_days
					"""
					sec_per_day = projectconfig.sec_per_day(projectname, 'layout')
					bid_days = seq.cut_duration / fps / sec_per_day
					if (not dbtask.bid_days \
						or round(dbtask.bid_days, ROUND) != round(bid_days, ROUND))\
						and not (dbtask.bid_days==0 and bid_days==0):
						LOG.nag('Auto change bid_days on %s from %s to %s - %s/%s/%s (length/fps/sec_per_day)'
							      % (dbtask.code, dbtask.bid_days, bid_days, seq.cut_duration, fps, sec_per_day))
					else:
						LOG.nag2('Dont change bid days (%s) on %s' % (bid_days, dbtask.code))
					"""

				elif dbtask.step=='anim':
					seq_shots = shots.get(seq.id)
					if seq_shots:
						if projectname=='knerten4':
							shot_bid_days = [(x['cut_duration'] / fps) / 5
							                 for x in seq_shots]
							bid_days = sum(shot_bid_days)
						elif all([x['sec_per_day'] for x in seq_shots]):
							shot_bid_days = [(x['cut_duration'] / fps) / x['sec_per_day']
								             for x in seq_shots]
							bid_days = sum(shot_bid_days)
						else:
							sec_per_day = projectconfig.sec_per_day(projectname, 'layout')
							warnings.warn('`sec_per_day` not set on all shots.'
							              ' Using default value to calculate anim bid_days')
							LOG.notice('`sec_per_day` not set on all shots in sequence %s' % seq.code)
							bid_days = seq.cut_duration / fps / sec_per_day
					else:
						# No shots on sequence. Skipping.
						continue
					del(seq, x, seq_shots)
				else:
					bid_days = 0

				if dbtask.step == 'layout':
					continue
				elif dbtask.step =='anim':
					bid_days = round(bid_days, ROUND)
					if (not dbtask.bid_days \
						or round(dbtask.bid_days, ROUND) != bid_days)\
						and not (dbtask.bid_days==0 and bid_days==0):
						ADD_BATCH_ENTRY(dbtask, 'bid_days', bid_days, BATCH_UPDATES)
				else:
					# comp/light
					bid_days = (seq.shot_count / 7.5)
					if (not dbtask.bid_days \
						or round(dbtask.bid_days, ROUND) != round(bid_days, ROUND))\
						and not (dbtask.bid_days==0 and bid_days==0):
						ADD_BATCH_ENTRY(dbtask, 'bid_days', bid_days, BATCH_UPDATES)
			else:
				raise Exception('Unknown entity type')

			# DAYS ADJUST-------------------------------------------------------
			if dbtask.step in ('layout','anim'):
				days_adjust = hackfix_days_adjust(dbtask)
			else:
				days_adjust = 0

			if bid_days and (days_adjust or worked):
				# Calculate work remaining on task. This is done by taking the
				# logged days and subtracting it from the bid days. If the number
				# of days exceed the bid days, it means the task is overdue and
				# it will be marked as such in the gui
				remaining = round((bid_days + days_adjust - worked), ROUND)
				# ((dbtask.bid_days,bid_days), (dbtask.days_adjust,days_adjust), (dbtask.worked,worked))

				if remaining != round(dbtask.remaining or 0, ROUND):
					LOG.nag('Change remaining on %s from %s to %s'
							      % (dbtask.code, dbtask.remaining, remaining))
					ADD_BATCH_ENTRY(dbtask, 'remaining', remaining, BATCH_UPDATES)
				del(remaining)
			del(days_adjust, worked)

			metadata = {'total_hours': tasksummary['total_task_hours'],
			            'days': tasksummary['days'][:],
			            'summary': tasksummary['summary'][:]}

			# cast datetime instances to string, so we can compare with saved dict
			for i, day in enumerate(metadata['days']):
				day = metadata['days'][i] = day.copy()
				day['date'] = day['date'].strftime('%Y-%m-%d')

			for i, summary in enumerate(metadata['summary']):
				summary = metadata['summary'][i] = summary.copy()
				summary['start'] = summary['start'].strftime('%Y-%m-%d')
				summary['end'] = summary['end'].strftime('%Y-%m-%d')

			if dbtask._metadata:
				if eval(dbtask._metadata) != metadata:
					ADD_BATCH_ENTRY(dbtask, '_metadata', str(metadata), BATCH_UPDATES)
			else:
				ADD_BATCH_ENTRY(dbtask, '_metadata', str(metadata), BATCH_UPDATES)
			del(tasksummary, metadata)


##			bid_days    = dbtask.bid_days or 0
##			days_adjust = dbtask.days_adjust or 0
##			# No Tripletex data exists, so just copy Task.bid_days value to
##			# Task.remaining, since appearently no work has been done.
##			# Do not do this if the task is final/omit - usually this happens with
##			# tasks that were finished before we started logging hours on each
##			# seq/step in Tripletex
##			# breakpoint 2016-11-23
##			if round(dbtask.remaining or 0, ROUND) != bid_days \
##			   and dbtask.status not in ('fin','omt'):
##				step_changes.append('Copy bid_days to remaining (%s)' % (bid_days + days_adjust))
##				UPDATES.append({'entity_type': 'Task',
##				                'id': dbtask.id,
##				                'remaining': bid_days + days_adjust}) # deprecate
##
##			if step_changes:
##				task_code = dbtask.code[:6]+'_'+dbtask.step
##				if task_code != dbtask.code: # breakpoint 2016-06-01
##					print 'Wrong task name: %s - should be %s' % (dbtask.code,task_code)
##				changes[task_code] = step_changes
##		# end loop
		del(i)

	# Strip all update entries that don't contain any actual updates
	#UPDATES = [x for x in UPDATES.values() if len(x)>3] # deprecate
##	UPDATES2 = [] # not in use
##	for batch_entry in BATCH_UPDATES.values():
##		changes = dict((k,v) for k,v in batch_entry.items()
##		                   if not k.startswith('__')
##		                   and k not in ('_metadata','id','entity_type'))
##		if changes:
##			changes['code'] = batch_entry['__entity_code']
##			UPDATES2.append(changes)
##		del(batch_entry, changes)

	if not options['preview']:
		if not BATCH_UPDATES:
			LOG.notice( 'No changes to save on asset or sequence tasks')
			print('\n' + '-'*80)
			print('No changes to save on asset or sequence tasks')
			if options['raw_input'] and (not options['entity_type']
				                         or options['entity_type']=='Sequence'):

				copy_seq_to_shot(projectname) # HACK
				raw_input('Press Enter to quit')
				sys.exit(0)

			elif options['print_changes']:
				LOG.notice( 'No changes to save')
				return False
		else:
			# add changes to text list for printing. Note that there may be cases where
			# we only update the metadata, which we won't print
			updates_text = []
			for key in sorted(BATCH_UPDATES.keys()):
				for x in BATCH_UPDATES[key]['__text']:
					updates_text.append(x)

			if options['print_changes']:
				# Glitch: Metadata gets written no matter what, even if it doesn't
				# have any changes. 2017-08-13: may have been fixed now
				PRINT('CHANGES:' if options['commit'] else 'PREVIEW:')
	##			print '\n'.join(sorted([x for x in updates_text if 'remaining' not in x]))
				PRINT('\n'.join(sorted(updates_text)))

			if updates_text and options['raw_input'] \
			   and options['raw_input'] and not options['entity_type']:
				PRINT('\n' + '-'*80)
				raw_input('\nPress Enter to submit changes to the database (%s)' % projectname)

		if BATCH_UPDATES and options['commit']:
			if updates_text:
				date = Path(options['csv_path']).modified().datetime
				activity = m.Activity(code = 'tripletex_update_task_'+date.strftime('%Y-%m-%d_%H.%M.%S'),
					                  name = 'Tripletex update task',
					                  group= 'tripletex_update',
					                  project_id = db_tasks[0].project_id,
					                  projectname = db_tasks[0].projectname,
					                  text = ('Exported from Tripletex %s - %i changes.'
					                          % (date.strftime('%Y-%m-%d %H.%M.%S'),
					                             len(updates_text))),
					                  data = {'source': options['csv_path'],
					                          'source_date': date,
					                          'changes': updates_text})
				activity.add_to_session()


	##		result = db.batch_update2(UPDATES)
			LOG.notice( '\n' + '-'*80)
			LOG.notice( 'Updating database...\n')
			for key, entry in BATCH_UPDATES.items():
				for k, v in entry.items():
					if k not in ('entity_type','id',) and not k.startswith('__'):
						setattr(entry['__record'], k, v)
						if entry['entity_type'] == 'Task' and k!='_metadata':
							LOG.nag2('UPDATE Task SET `%s` = "%s" WHERE id=%s;' % (k, v, entry['id']))

			m.Task.commit()
		else:
			result = None

	return tx_repr.UpdatePreview(BATCH_UPDATES.values())


def _add_batch_entry(entity, column, value, BATCH_UPDATES):
	# Just set value straight away on entity
	# We might want to use db.batch_update() later after the NEXT refactor
	LOG.nag('Set %s = %s on %s' % (column, value, entity))
	old_value = getattr(entity, column)
	if value in (0,None,'',False) and old_value in (0,None,'',False):
		return

	key = (entity.entity_type, entity.id)

	BATCH_UPDATES.setdefault(key, {'entity_type': entity.entity_type,
	                               'id': entity.id,
	                               '__changed_columns': [],
	                               '__record': entity,
	                               '__entity_code': entity.code,
	                               '__old_values':{},
	                               '__text': []})

	entry = BATCH_UPDATES[key]
	entry[column] = value
	if column == '_metadata':
		entry['__old_values']['_metadata'] = eval(entity._metadata) if entity._metadata else {}
		entry['__changed_columns'].append('_metadata')
	else:
		entry['__old_values'][column] = old_value
		entry['__changed_columns'].append(column)
		entry['__text'].append("{code:<20} Change '{column}' from {old} to {new}"\
	                           .format(code = entity.code+':',
	                                   column = column,
	                                   old = old_value,
	                                   new = value))
	pass



def copy_seq_to_shot(projectname, commit=True):
	"""
	+----------------------------------+-------+-------+-------+
	|                              col |  time | calls |   avg |
	+----------------------------------+-------+-------+-------+
	|                 copy_seq_to_shot | 4.599 |     1 | 4.599 |
	| copy_seq_to_shot - queries total | 4.492 |     1 | 4.492 |
	| copy_seq_to_shot - queries tasks | 4.184 |     2 | 2.092 |
	|                  update_bid_days | 2.463 |     1 | 2.463 |
	| copy_seq_to_shot - queries shots | 0.303 |     1 | 0.303 |
	|           copy_seq_to_shot>tasks | 0.099 | 13572 |   0.0 |
	|   copy_seq_to_shot - queries seq | 0.005 |     1 | 0.005 |
	+----------------------------------+-------+-------+-------+
	"""
	tm_total = time.time()
	LOG.debug( 'copy_seq_to_shot() - Copy seq values to shots...')
	if not commit:
		warnings.warn('commit is False, so no changes will be applied')

	tm = tm_queries = time.time()
	seqs = api._fnd('Sequence', projectname=projectname)
	tm = _timing('copy_seq_to_shot - queries seq', tm)

	if not seqs:
		LOG.warn('API: Found no sequences')
		return

	shots = seqs.shots
	tm = _timing('copy_seq_to_shot - queries shots', tm)

	seq_tasks = seqs.tasks
	tm = _timing('copy_seq_to_shot - queries tasks', tm)
	LOG.debug('API: Found %i sequences with %i shots in %s sec' \
	          % (len(seqs), len(shots), round(time.time()-tm, 3)))

	shot_tasks = shots.tasks
	tm = _timing('copy_seq_to_shot - queries tasks', tm)
	print 'seq  tasks', seq_tasks._timing
	print 'shot tasks', shot_tasks._timing

	LOG.debug('API: Found %i shot-tasks in %s sec' \
	          % (len(shot_tasks), round(time.time()-tm, 3)))
	_timing('copy_seq_to_shot - queries total', tm_queries)

##	# todo:
##	Shot.tasks > find_matching_task('Sequence')
##	Seq.tasks > find_matching_task('Shot')
	def compare_float(a, b, rounding=ROUND):
		if a is None or b is None or round(a, rounding) != round(b, rounding):
			return True
	UPDATES = []
	for shottask in shot_tasks: # shottask = shot_task[0]
		tm = time.time() # find task on parent seq with same step as current shot task
		seqtasks = [x for x in shottask._shot._sequence._tasks
		            if x.step==shottask.step and x.master_task is not False]

		if len(seqtasks)==1:
			shotchange = {}
			for k in ('bid_days', 'worked', 'remaining'):
				if shottask[k] in ('', None, 0) and seqtasks[0][k]in ('', None, 0):
					continue
				if compare_float(seqtasks[0][k], shottask[k]):
					# value on seq task is different from shot task.
					# Copy value from seq to shot
					shotchange[k] = seqtasks[0][k]
					LOG.nag('Change %s on %s from %s to %s' % (k, shottask.code, shottask[k], seqtasks[0][k]))

			if shotchange:
				shotchange.update({'entity_type': 'Task',
				                   'id':        shottask.id,
				                   '_metadata':  seqtasks[0]._metadata})
				UPDATES.append(shotchange)
		_timing('copy_seq_to_shot>tasks', tm)

####		         or shottask['bid_days'] != seqtasks[0].bid_days\
######		         or shottask['days_adjust'] != seqtasks[0].days_adjust\
####		         or shottask['worked'] != seqtasks[0].worked\
####		         or shottask['remaining'] != seqtasks[0].remaining):
##			UPDATES.append({'entity_type': 'Task',
##			                'id':        shottask.id,
##			                'bid_days':  seqtasks[0].bid_days,
####			                'days_adjust':  seqtasks[0].days_adjust,
##			                '_metadata':  seqtasks[0]._metadata,
##			                'worked':    seqtasks[0].worked,
##			                'remaining': seqtasks[0].remaining})
	if not UPDATES:
		LOG.debug('No changes to shot tasks')
	elif commit and UPDATES:
		LOG.info( 'Update %i shots' % len(UPDATES))
		#wing()
		result = db.batch_update2(UPDATES, commit_for_real=True)
		LOG.debug('Updated shots')
		_timing('copy_seq_to_shot', tm_total)
		return result
	_timing('copy_seq_to_shot', tm_total)
	return UPDATES

def update_bid_days(projectname, commit=True):
	"""Sets bid days on sequences. This is then copied to shots by copy_seq_to_shot(). Not sure about layout"""
	LOG.notice("update_bid_days on %s" % projectname)
	tm = tm_total = time.time()

	seqs = m.Sequence.find(m.Sequence.projectname==projectname,
	                       m.Sequence.status!='omt',
	                       joinedload=['shots'])
	shot_ids = []
	for i, seq in enumerate(seqs):
		shot_ids.extend([s.id for s in seq.shots])

	LOG.notice('SQL: Found %i sequences with %i shots in %s sec' \
	      % (len(seqs), len(shot_ids), round(time.time()-tm, 3)))
	set_seq_length(projectname, seqs)

	#shottasks = m.Task.find(m.Task.projectname==projectname, m.Task.shot_id!=None, precommit=qshot._NOCOMMIT)
	changes = []
	layout_sec_per_day = projectconfig.sec_per_day(projectname, 'layout')
	for i, seq in enumerate(seqs):
		ttm = time.time()
		seqshots = [s for s in seq.shots
		            if s.cut_duration > 0 and  s.sec_per_day>0 and s.status!='omt']
		seq_animtask = m.Task.find(m.Task.sequence_id==seq.id, m.Task.step=='anim')
		##LOG.nag('Find tasks on seq %i of %i: %s - %s sec' % (i+1, len(seqs), seq.code, round(time.time()-ttm, 3)))

		if seq_animtask:
			task = seq_animtask[0]
			shot_bid_days = [(s.cut_duration / s.project.fps) / s.sec_per_day
		                     for s in seqshots]
			bid_days = sum(shot_bid_days)

			if task.bid_days is not None and round(bid_days, 4) != round(task.bid_days, 4):
				changes.append('Change bid days on %s from %s to %s'
				               % (task.code, round(bid_days, 4), round(task.bid_days, 4)))
				LOG.debug(changes[-1])
				if commit:
					task.bid_days = bid_days
			elif task.bid_days is None:
				changes.append('Set bid_days to 0 on %s' % task)
				LOG.nag(changes[-1])
				task.bid_days = 0
		else:
			seq_animtask # breakpoint
			LOG.warn('No anim task on %s' % seq)

	# Just auto-set layout bid days - unless default is -1, which means we won't
	# use bid days on a project (Knerten5, for example)
	for i, seq in enumerate(seqs):
		if layout_sec_per_day != -1:
			seq_layouttask = m.Task.find(m.Task.sequence_id==seq.id,
				                          m.Task.step=='layout', precommit=False)
			if seq_layouttask:
				task = seq_layouttask[0]
				bid_days = seq.cut_duration / 24 / layout_sec_per_day
				if (not task.bid_days \
					or round(task.bid_days, 4) != round(bid_days, 4))\
					and not (task.bid_days==0 and bid_days==0):
					changes.append('Auto change bid_days on %s from %s to %s - %s/%s/%s (length/fps/sec_per_day)'
						           % (task.code, task.bid_days, bid_days, seq.cut_duration, 24, layout_sec_per_day))
					LOG.nag(changes[-1])
					if commit:
						task.bid_days = bid_days
				##else: LOG.debug('Dont change bid days (%s) on %s (%s)' % (bid_days, task.code, task.bid_days))
			else:
				LOG.warn('No layout task on %s' % seq)

	if changes:
		if commit:
			msg='Updating %i sequence tasks' % len(changes); PRINT('\n'+msg); LOG.info(msg)
			PRINT('Now updating shots')
			m.commit()
		else:
			PRINT('\nFound changes on %i sequence tasks' % len(changes))
			PRINT('COMMIT is False, so no changes saved')
	else:
		LOG.debug('Found no changes on sequence tasks, but checking shots in any case')
		print('\nFound no changes on sequence tasks, but checking shots in any case')

	_timing('update_bid_days', tm_total)
	copy_seq_to_shot(projectname, commit=commit)

	PRINT('\nFinished update_bid_days in %s sec' % round(time.time()-tm, 3))
	LOG.debug('Finished update_bid_days in %s sec' % round(time.time()-tm, 3))



def _set_default_remaining_days():
	tasks = m.Task.find(m.Task.projectname==projectname,
	                    m.Task.remaining==None,
	                    m.Task.bid_days!=None)
	for t in tasks:
		LOG.notice('Set remaining: %s %s' % (t, t.bid_days))
		t.remaining = t.bid_days
	#m.Task.commit()


def hackfix_days_adjust(seqtask):
	seq_shots = api.execute_query('SELECT id FROM Shot WHERE sequence_id=%i AND retired=0' % seqtask.sequence_id)
	if not seq_shots:
		return 0
	shot_ids = ','.join(map(str, [x['id'] for x in seq_shots]))
	shot_tasks = api.execute_query(("SELECT days_adjust FROM Task"
	                                " WHERE shot_id IN (%s) AND step='%s' AND retired=0")
									% (shot_ids, seqtask.step))
	days_adjust = sorted(set([x['days_adjust'] for x in shot_tasks if x['days_adjust'] not in (None,0)]))
	if len(days_adjust)>1:
		warnings.warn(('%s shot-tasks on %s have different `days_adjust` values. '
	                   'Using the lowest value') % (seqtask.step.capitalize(), seqtask.sequence.code))
		days_adjust = days_adjust[0]
	elif days_adjust:
		days_adjust = days_adjust[0]
	else:
		days_adjust = 0
	if seqtask.days_adjust != days_adjust:
		LOG.debug('Setting `days_adjust` on %s to %s' % (seqtask.code, days_adjust))
		seqtask.days_adjust = days_adjust
	return days_adjust


TIMING = {
        'read>ignore': [0, 0],
        'read>TripleRow': [0, 0],
        'read>_TaskWithTimeLog': [0, 0],
        'set_seq_length': [0,0],
        'copy_seq_to_shot': [0,0],
        'copy_seq_to_shot - queries total': [0,0],
        'copy_seq_to_shot - queries seq': [0,0],
        'copy_seq_to_shot - queries shots': [0,0],
        'copy_seq_to_shot - queries tasks': [0,0],
        'copy_seq_to_shot>tasks': [0, 0],
        'update_bid_days': [0, 0],
        '_cast_to_int_or_float': [0, 0],
        '_parse_comment': [0, 0],
        '_set_row_step_etype': [0, 0],
        '_set_user': [0, 0],
        '_set_hours': [0, 0],
        'init': [0, 0],
        'a': [0, 0],
        'b': [0, 0],
        'c': [0, 0],
        'd': [0, 0],
        'e': [0, 0],
    }

def _timing(key, tm):
	tm2 = time.time()
	TIMING[key][0] += 1
	TIMING[key][1] += tm2 - tm
	return tm2


RAW_INPUT = True
def main(projectname, csv_path, entity_types=None, **kwargs):
	kwargs = {}
	if projectname=='sabeltann':
		raise qshot.exc.ArgumentError('Do not use this script for Sabeltann')
	else:
		entity_types = entity_types or ['Asset','Sequence']
		update_bid_days(PROJECTNAME, True)

	reader = TruckerTexas(projectname=projectname, path=csv_path, entity_types=entity_types, **kwargs)

	updates = update_db_tasks('', projectname, reader.tasks,
                              commit = True, #not qshot.DEV,
                              csv_path = reader._csv_path,
                              raw_input_= RAW_INPUT,
	                          preview = False,
                              print_changes = True)
	# todo: pass changed sequences to this function
	copy_seq_to_shot(projectname)

	if RAW_INPUT:
		raw_input('Done')

TruckerTexas._classes['TripleRow'] = TripleRow

if __name__=='__main__':
	if len(sys.argv)==2:
		PROJECTNAME = sys.argv[1]
	else:
		PROJECTNAME = 'knerten5'
	import time
	if os.getenv("USERNAME") == 'jo':
		main(PROJECTNAME, '%s/tripletex_%s.csv' % (CSV_DIR, PROJECTNAME))
	else:
		try:
			main(PROJECTNAME, '%s/tripletex_%s.csv' % (CSV_DIR, PROJECTNAME))
		except Exception as err:
			print repr(err)
			raw_input("\n\nSomething's not right. I just can't do this, sorry.\nPress Enter to quit")
			import time
			time.sleep(2)
			print 'I said I was sorry, okay?'
			time.sleep(2)
			sys.exit(0)


##reader.tasks = [t.id for t in reader.tasks]
##reader._tasks_by_name = sorted([t['id'] for t in reader._tasks_by_name.values()])
##reader._task_timelogs = sorted([t.id for t in reader._task_timelogs])
##from qshot import Path
##Path(r'c:\qvisten_pipeline\qshot-dev\qshot\apps\schedule\tripletex\importer.new.py')\
##    .write(pprint.pformat(reader.__dict__))
