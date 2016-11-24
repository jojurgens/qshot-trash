# -*- coding: utf-8-*-

"""
lunvik_verft_model:  Change 'worked' from 1.93 to 2.67
vesle_boret_rig:     Change 'worked' from None to 0.4
storehavn_innerhavna_texture: Change 'worked' from 2.13 to 2.87
storehavn_innerhavna_look: Change 'worked' from 0.4 to 0.67
boyvind_shapes:      Change 'worked' from 0.87 to 0.94
storehavn_innerhavna_setdress: Change 'worked' from 2.19 to 2.33
q008.0_anim:         Change 'worked' from 1.07 to 4.83
q009.0_anim:         Change 'worked' from 7.58 to 7.64
q036.0_layout:       Change 'bid_days' from 1.75521 to 1.59479166667
q036.0_layout:       Change 'remaining' from 0.685208 to 0.52
rubbish_bin_texture: Change 'worked' from None to 0.13
q016.4_layout:       Change 'bid_days' from 0.0 to 0.0
q030.0_anim:         Change 'worked' from 6.61 to 7.66
q034.0_anim:         Change 'worked' from 8.33 to 9.33
q036.0_anim:         Change 'bid_days' from 14.0417 to 12.7583333333
q036.0_anim:         Change 'remaining' from 11.4417 to 10.16
q039.0_anim:         Change 'worked' from 9.36 to 10.41
q078.0_layout:       Change 'bid_days' from 0.105208 to 0.0
q079.0_layout:       Change 'bid_days' from 0.102083 to 0.0
q080.0_layout:       Change 'bid_days' from 0.282292 to 0.0
q088.0_layout:       Change 'bid_days' from 0.0833333 to 0.0
skip_texture:        Change 'worked' from None to 0.32
mooring_pole_texture: Change 'worked' from None to 0.13
bottle_rum_texture:  Change 'worked' from None to 0.06
paper_crumpled_texture: Change 'worked' from None to 0.06
q051.0_anim:         Change 'worked' from 10.23 to 11.09
cardboard_box_rubbish_texture: Change 'worked' from None to 0.13
fuelpump_kaiplassen_texture: Change 'worked' from None to 0.32


Read a csv exported from the Tripletex time logging system, and exctract
task, user and hours from it.

The original TripleTex entries (TripleTasks) look like this:

...............   ..........  .......   ........................................
Aktivitet navn    ansatt      timer     kommentar
===============   ==========  =======   ========================================
SEQ: 01 Layout    Frode       7.5       q001.0
SEQ: 01 Layout    Frode       5         q001.0,q002.0
SEQ: 03 Anim      Frode       5.6       q002.0
SEQ: 03 Anim      Frode       7         q001.0,q002.0,q003.0
===============   ==========  =======   ========================================

We use the names of Tripletex tasks to figure out which rows should be matched
to Qshot tasks. The naming is *'{entity_type} {weight} {step}'* - for example
*'ASSET 01 model'* or *'SEQ: 03 anim'*. The artist then enters the name of the
asset or sequence worked on in the Tripletex task's comment field.

Those TripleTasks that are resolved, and whose step is included in the
``step`` argument, are added to ``TripletexReader.logentries_resolved``.
Each of these are instances of ``TimeLogEntry``. ::

    >>> reader = TripletexReader('elias', 'S:/schedule/tripletex_elias.csv',
        ...                          steps=['layout','block','anim'])
    ...
    >>> reader.logentries_resolved
    [<TimeLogEntry(layout:q002.0 - Frode, 2016-05-26)>,
         <TimeLogEntry(layout:q001.0,q002.0 - Frode, 2016-05-26)>,
         <TimeLogEntry(anim:q002.0 - Frode, 2016-05-26)>,
         <TimeLogEntry(anim:q001.0,q002.0,q003.0 - Frode, 2016-05-26)>]

Each ``TimeLogEntry`` represents one TripleTask, and may contain entries for multiple entities:

  >>> reader.logentries_resolved[3].__dict__
  {'_critical_errors': [],
   '_entities': ['q002.0', 'q003.0'],
   '_entities_unresolved': ['q004.0'],
   '_entity_type': 'Sequence',
   '_hours': 3.75,
   '_step': 'anim',
   '_task_entries': [<TaskWithTimeLog>, <TaskWithTimeLog>],
   '_tasks': [{'code':u u'q002.0_anim', 'id': 65260L, 'link_type': u'Sequence', 'step': u'anim'},
              {'code':u u'q003.0_anim', 'id': 65261L, 'link_type': u'Sequence', 'step': u'anim'}],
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
   ...}


For each ``TimeLogEntry``, we create one or more ``TaskWithTimeLog`` instances.
Each ``TaskWithTimeLog`` represents one Qshot task. Again, each ``TimeLogEntry``
may contain multiple entities, so if a ``TimeLogEntry`` for the step *model*
refers to three assets, we create three separate ``TaskWithTimeLog`` instances.

Since the artists usually work on one task for several days, there will be
multiple ``TaskWithTimeLog`` instances per task, one for each day. The last step is to sum up the complete number of hours worked on each task. This is set on ``TripletexReader.tasks``, where each entry contains the data that will be saved to one task in Qshot. It looks more or less like this: ::

    {'code': u'q003.0_anim',
     'id': 65261L,
     'link_type': u'Sequence',
     'step': u'anim',
     'metadata': {'days': [{'date': '2016-05-26',
                            'hours': 3.75,
                            'text': '2016-05-26 - Frode: 3.8 hours',
                            'user': u'Frode'}],
                  'summary': [{'actual_days': 1,
                               'days': 0.5,
                               'end': '2016-05-26',
                               'start': '2016-05-26',
                               'user': u'Frode'}],
                  'text': ['2016-05-26 - Frode: 3.8 hours'],
                  'total_hours': 3.75,
                  'users': {u'Frode': {'days': [{'date': '2016-05-26',
                                                 'hours': 3.75,
                                                 'text': '2016-05-26 - Frode: 3.8 hours',
                                                 'user': u'Frode'}],
                                       'text': [],
                                       'total_hours': 3.75}}}


Okay, I'm bored now. This is enough for today. Come back some other time and see if I've written more

"""

from __future__ import division

import os,sys
import datetime as dt
import csv
import re
from UserList import UserList
import warnings
warnings.simplefilter('ignore', UnicodeWarning)


TEST = """
f = StringIO.StringIO(scsv)
reader = csv.reader(f, delimiter=',')
for row in reader:
    print '\t'.join(row)

reader = csv.reader(scsv.split('\n'), delimiter=',')
for row in reader:
    print '\t'.join(row)
"""
# ------------------------------------------------------------------------------
"""
CHANGE THE FOLLOWING IF TRIPLETEX CSV FORMAT CHANGES, AND HOPE FOR THE BEST
(this tells Python how to interpret the csv text)
Please read https://docs.python.org/2/library/csv.html#csv-fmt-params
"""
csv.register_dialect('Tripletex', delimiter=';', quotechar='"')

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
               'anim': 5}
CSV_DIR       = 'S:/Schedule'
RAW_INPUT     = 'qshot-dev' not in __file__
ROUND = 2
IGNORE = [
    ['Frode Mohrsen','2016-01-21'],
    ['Frode Mohrsen','2016-01-25'],
    ['Frode Mohrsen','2016-01-26'],
    ['Frode Mohrsen','2016-01-27'],
    ['Frode Mohrsen','2016-01-28'],
    ['Frode Mohrsen','2016-01-29'],
    ['Frode Mohrsen','2016-02-01'],
    ['Frode Mohrsen','2016-02-02'],
    ['Frode Mohrsen','2016-03-17'],]

NAME_CAN_START_WITH = ('asset','sequence','seq','shot','char:','prop:','set:')
MAP_NAME_TO_TYPE = {'char:':'Asset', 'prop:':'Asset', 'set:':'Asset'}

DIGITS = list('0123456789,.')

if RAW_INPUT:
	print 'Running Tripletex Sync'
	print '-'*80

#-------------------------------------------------------------------------------

if __name__=='__main__':
	print __file__
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import Path, sdict
import qshot.api as api
import qshot.api.db as db
import qshot.sql.model as m
import qshot._ipython
import qshot.config_tasks as config_tasks
import _tripletex_import_repr

# ------------------------------------------------------------------------------

if __name__=='__main__':
	# Check for duplicate tasks. Old Qshot bug
	check_dupes = db.execute(("SELECT COUNT(code), code, projectname FROM  task"
                              " WHERE projectname in ('elias','odd')"
                              " AND LINK_TYPE='Shot'"
                              " AND retired=0"
                              " GROUP BY projectname, code"))
	dupes = []
	for c in check_dupes:
		if c['COUNT(code)'] > 1:
			dupes.append(str(c))
	if dupes:
		print '-'*50
		print 'DUPLICATE TASKS:'
		print '\n'.join(dupes)
		raw_input('Found duplicate tasks. Please tell Jo immediately, and delete'
		          ' them manually from Qshot.\nPress Enter to continue')

_SEQUENCE = '' # in case we want to test on just one sequence


class TripletexReader(object):
	def __init__(self, projectname, path, steps=None, lazy=False):
		self._csv_path = path
		self._projectname = projectname
		self._import_steps = steps or config_tasks.get_steps_all()
		self._steps_in_csv = None
		(self.logentries_resolved,
		 self.logentries_unresolved,
		 self.logentries_no_step,
		 self.logentries_ignored,
		 self._task_timelogs) = [], [], [], [], []

		if not lazy:
			self.read()


	def read(self):
		self._users = _get_users()
		(self._tasks_by_name, self._steps_in_csv, self._entities) = \
			_get_tasks_from_db('Shot', projectname=self._projectname)

		with open(self._csv_path, 'rt') as f:
			reader = csv.reader(f, dialect='Tripletex')
			raw_rows = [row for row in reader]
		del(reader, f)

		headers = [x.lower() for x in raw_rows[0]]
		self._rows = [dict(zip(headers, [x for x in row]))
				      for row in raw_rows[1:] if row]
		del(x, row, headers)

		for i, row in enumerate(self._rows):
			if [row[USER], row[DATE]] in IGNORE\
			   or 'qshot:ignore' in row[COMMENT].lower():
				# Ignore rows that have the string 'qshot:ignore' in the comment
				self.logentries_ignored.append(row)
			elif not row[COMMENT]:
				# Ignore rows with no comment
				self.logentries_ignored.append(row)
			elif not any([row[NAME].lower().startswith(x) for x in NAME_CAN_START_WITH]):
				# Ignore rows where the Activity name doesnt start with ('asset','sequence','seq','shot','char:','prop:','set:')
				self.logentries_ignored.append(row)
			else:
				# --------------------------------------------------------------
				# Extract `TimeLogEntry` a by reading the comment.
				# Each `TimeLogEntry` represents one TripleTask, and may contain
				# entries for multiple entities:
				logentry = TimeLogEntry(self._import_steps, self._tasks_by_name,
								        self._entities,
								        self._users, row, i+2)
				# --------------------------------------------------------------

				if not logentry._step:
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
			# Split `TimeLogEntry` into separate task entries
			logentry._task_entries = []
			for task in logentry._tasks:
				task_data = task.copy()
				task_data.update({'entity_type': logentry._entity_type,
				                  'step': logentry._step,
				                  '_critical_errors': logentry._critical_errors,
				                  '_timelog_entry': logentry,
				                  '_user': logentry._user,
				                  '_curent_value_remaining': task['_curent_value_remaining'],
				                  '_curent_value_remaining': task['_curent_value_remaining']})
				ttimelog = TaskWithTimeLog(task_data)
				self._task_timelogs.append(ttimelog)
				logentry._task_entries.append(ttimelog)
				del(ttimelog, task_data, task)
			del(logentry)

		if not self.logentries_resolved:
			print 'No relevant Tripletex entries found in csv. Aborting'
			return

		if self._critical_errors():
			return

		self._warnings()
		tasks = self._make_summary()
		self.tasks = TaskList(tasks)

	def _make_summary(self):
		task_summaries = {}
		for task_timelog in self.logentries_resolved:
			for task_entry in task_timelog._task_entries:
##				task_id = task_entry.id
				currrent_values = {'worked': task_entry._curent_value_worked,
				                   'remaining': task_entry._curent_value_remaining}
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

		tasks = []
		for task_id, tasksum_data in task_summaries.items():
##			task = self._tasks_by_id.get(task_id)
			task_summary = TaskData(reader=self,
			                        text        = tasksum_data['text'],
			                        code        = tasksum_data['_task_timelogs'][0]['code'],
			                        id          = task_id,
			                        link_type   = tasksum_data['link_type'],
			                        total_task_hours = tasksum_data['total_task_hours'],
			                        users       = tasksum_data['users'],
			                        days        = sorted(tasksum_data['days'],
			                                             key=lambda x: x['date']),
			                        current_values = tasksum_data['current_values'])
			tasks.append(task_summary)
			del(task_id, tasksum_data, task_summary)
		return tasks


	def print_logentries(self):
		for entry in self.logentries_resolved:
			entry.print_()
		print '-' * 80
		print 'RESOLVED:   %i' % len(self.logentries_resolved)
		print 'UNRESOLVED: %i' % len(self.logentries_unresolved)
		print 'IGNORED:    %i' % len(self.logentries_no_step)


	def get_task(self, code):
		if self._critical_errors():
			return
		tasks = dict((x.code, x) for x in self.tasks)
		return tasks[code]


	def print_tasks(self):
		tasks_all = dict((x['id'],x) for x in self._tasks_by_name.values())
		for tid, data in task_summaries.items(): # tid = task_summaries.keys()[0]; data = task_summaries[tid]
			task = tasks_all.get(tid)
			print task['code'], '-', round(data['summary']['total_task_hours'],0), 'h'
			print '\t' + '\n\t'.join(data['summary']['text'])


	def _repr_html_(self):
		return _tripletex_import_repr.repr_tripletext_reader(self)


	def rows(self, order_by='date_newest',
	         step=None, user=None, entity='', link_type='', unresolved=False,
	         min_hours=None, max_hours=None, hours=None, days=None,
	         min_date=None, max_date=None, date=None, week=None, this_week=False):
		if self._critical_errors():
			return
		filters = locals().copy()
		del(filters['self'])
		if filters.pop('this_week'):
			if filters['week']:
				warnings.warn("'week' argument is ignored when 'this week' is True")
			y,w,dow = dt.datetime.now().isocalendar() # DOW = day of week
			filters['week'] = w

		return _tripletex_import_repr.ReaderRowsPreview(self.logentries_resolved, **filters)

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
			print '*'*100
			print '\nCRITICAL ERRORS:'
			print '\n'.join(errors)
			print (u'No changes made. Please make sure that the user%s exists in '
			       u'Qshot and the employee id has been set.\n') % ['','s'][len(x._critical_errors)>1]
			print '*'*100
			return True
		return False

	@property
	def shot_tasks(self):
		return self.tasks.shot_tasks()

	@property
	def asset_tasks(self):
		return self.tasks.shot_tasks()




def _get_tasks_from_db(entity_type_DEPRECATED, projectname):
	import qshot.api.db as db
	querystr = ("SELECT id,code,step,link_type,"
		        " worked AS _curent_value_worked,"
		        " remaining AS _curent_value_remaining"
		        " FROM Task"
		        " WHERE projectname='%s'"
		        " AND retired=0"
		        " AND link_type = 'Sequence'"
		        " AND step!='stbrd_1'"
		        " ORDER BY code") % projectname
##	if 'qshot-dev' in __file__:
##		querystr = querystr.replace('retired=0', "retired=0 AND task.code='q008.0_anim'")
	tasks = db.execute(querystr)

	task_linked_entities = []
	for t in tasks:
		task_linked_entities.append('_'.join(t['code'].split('_')[:-1]))
	task_linked_entities = sorted(set(task_linked_entities))
	steps = list(set([x['step'] for x in tasks]))
	tasks_by_name = dict((x['code'],x) for x in tasks)
	##tasks_by_id   = dict((x['id'],x) for x in tasks)
	return tasks_by_name, steps, task_linked_entities


def _get_users():
	import qshot.sql.helpers as sqh
	users = sqh.execute(("SELECT id,code,shortname,employee_id FROM User"
			             " WHERE employee_id IS NOT NULL"
			             " AND retired=0"
			             " ORDER BY code"))
	users = dict((x['employee_id'], x) for x in users)
	return users


def _get_shots(projectname='elias'):
	import qshot.sql.helpers as sqh
	shotdata = sqh.execute(("SELECT code,sequence_id,sec_per_day,cut_duration"
	                        " FROM Shot"
	                        " WHERE projectname='%s' AND retired=0"
	                        " ORDER BY code") % projectname)
	shots = dict((x['sequence_id'], []) for x in shotdata)
	for x in shotdata:
		shots[x['sequence_id']].append(x)
	return shots


class TimeLogEntry(sdict):
	"""
	The original TripleTex entries (TripleTasks) look like this:

	...............   ..........  .......   ........................................
	Aktivitet navn    ansatt      timer     kommentar
	===============   ==========  =======   ========================================
	SEQ: 01 Layout    Frode       7.5       q001.0
	SEQ: 01 Layout    Frode       5         q001.0,q002.0
	SEQ: 03 Anim      Frode       5.6       q002.0
	SEQ: 03 Anim      Frode       7         q001.0,q002.0,q003.0
	===============   ==========  =======   ========================================

	We use the names of Tripletex tasks to figure out which rows should be matched
	to Qshot tasks. The naming is *'{entity_type} {weight} {step}'* - for example
	*'ASSET 01 model'* or *'SEQ: 03 anim'*. The artist then enters the name of the
	asset or sequence worked on in the Tripletex task's comment field.

	Each ``TimeLogEntry`` represents one TripleTask, and may contain entries for
	multiple entities:

	  {'_entities': ['q002.0', 'q003.0'],
	   '_entity_type': 'Sequence',
	   '_hours': 3.75,
	   '_step': 'anim',
	   '_task_entries': [<TaskWithTimeLog>, <TaskWithTimeLog>], # added by TripletexReader
	   '_tasks': [{'code':u u'q002.0_anim', 'id': 65260L, 'link_type': u'Sequence', 'step': u'anim'},
				  {'code':u u'q003.0_anim', 'id': 65261L, 'link_type': u'Sequence', 'step': u'anim'}],
	   '_user': {'employee_id': 16, 'id': 45, 'shortname': 'Frode'},
	   'aktivitet navn': 'SEQUENCE: 02 Anim',
	   'ansatt': 'Frode Mohrsen',
	   'ansattnummer': 16,
	   'dato': '2016-05-26',
	   'kommentar': 'q002.0,q003.0,q004.0',
	   'timer': 7.5
	   ...}
	   """

	def __init__(self, import_steps, tasks_all, task_linked_entities, users, data, row_number):
		self._critical_errors = []
		self._warnings = []
		self._step = data[NAME].split(' ')[-1].lower()
		self._entities_unresolved = []
		self._tasks_unresolved = []
		self._no_task_found = []
		self._import_steps = import_steps
		self._words = []
		self._row_number = row_number
		self._warning = ''

		# cast data to float or int where applicable
		self._cast_to_int_or_float(data)

		self.__dict__.update(data)
		self.data = data

		if not data[COMMENT]:
			raise Exception('no comment')

		self._parse_comment(tasks_all, task_linked_entities)
		self._set_row_step_etype(import_steps)
		self._set_user(users)
		self._set_hours()
		self

	def __repr__(self):
		return "<TimeLogEntry({tasks} - {user}, {date}) at {address}>"\
			   .format(tasks    = ','.join([x['code'] for x in self._tasks]),
				       user     = self._user['shortname'],
				       date     = self.data[DATE],
				       address = hex(id(self)).upper().replace('X', 'x'))


	def _parse_comment(self, all_tasks, task_linked_entities):
		# First clean up commas - they're used as separators, but users may
		# accidentally use commas for decimals instead of dot.
		commas =  self[COMMENT].strip().split(',')
		if len(commas)==1:
			comment = commas[0]
		else:
			comment = []
			for i, chunk in enumerate(commas):
				if not chunk:
					pass
				elif i==len(commas)-1:
					comment.append(chunk)
				elif chunk[-1].isdigit() and commas[i+1] and commas[i+1][0].isdigit():
					comment.append(chunk+'.')
				elif chunk.strip()[-1].isdigit() and commas[i+1] and commas[i+1][0].isdigit():
					# should we strip?
					comment.append(chunk+'.')
				else:
					comment.append(chunk+',')

		# Split comment by comma, then look for entries with or without hours specified
		# For example 'seq1,seq2' - or 'seq1:1, seq2:3' - and so on
		entities_hours = {}
		words = re.sub(' +',' ',''.join(comment).replace(',',' '))
		words = [x.strip() for x in words.split(' ') if x]
		self._words = words
		self._words_resolved = []
		self._words_unresolved = []
		for w in words:
			if ':' in w:
				splat = [x.strip() for x in w.lower().split(':')]
				if len(splat)==2:
					# hours specified in comment - eg 'seq1:1, seq2:3'
					entity, hours = splat
				else:
					print '*'*80
					print 'WARNING'
					print (u"    Failed to parse comment entry '%s' in line %s."
					       " The comment will be ignored.") % (x, self._row_number)
					print '   ',self[NAME], '-', self[USER], '-', self[DATE]
					print "    User comment: '%s'",self[COMMENT].strip()
					entity, hours = w, None
					self._warnings.append(u"Failed to parse comment entry '%s' in line %s"
					                      % (x, self._row_number))
					print '*'*80
			else:
				# single entity mentioned in comment
				entity, hours = w, None
			if entity.endswith(self._step):
				entity = entity.replace('_'+self._step, '')
			if entity in task_linked_entities:
				# Entity mentioned in comments found in list of db task entities
				entities_hours[entity] = hours
				self._words_resolved.append(w)
			else:##if entity.lower() != self._step:
				self._words_unresolved.append(w)
				self._entities_unresolved.append(entity)

		# Hack to highlight unresolved words in Ipython table
		self._wordstring = self._highlight_comment_words()

		# Hook up tasks
		self._tasks = []
		for entity, hours in entities_hours.items():
			if hours:
				if not all([x in DIGITS for x in hours]):
##					print (u'\nERROR line %i - Failed to extract hours from comment by %s on %s:\n    "%s"'
##					       % (self._row_number, self[USER], self.dato, self[COMMENT]))
##					self._warning = u'Failed to extract hours - got %s' % hours
					hours = None
				else:
					hours = float(hours)
			else:
				hours = None
			task_code = entity + '_' + self._step
			if task_code not in all_tasks.keys():
				self._no_task_found.append([entity, hours])
				self._warning = 'No matching task'
				try:
					print '\nWARNING line %i - No matching task: %s %s, %s - "%s"'\
					      % (self._row_number, self[NAME], self[USER], self.dato, self[COMMENT])
				except:
					print '\nWARNING line %i - No matching task: %s - "%s"' \
					      % (self._row_number, self.dato, self[COMMENT])
				continue

			self._tasks.append({'entity': entity,
			                    'hours': hours,
			                    'step': self._step,
			                    'date': self.data[DATE]})
			if task_code in all_tasks.keys():
				self._tasks[-1].update(all_tasks[task_code])
##			print self.kommentar, '-', entity, '/', hours, '-', self['aktivitet navn'], self._step


	def _highlight_comment_words(self):
		# Hack to highlight unresolved words in Ipython table
		# I'm so sorry for this being ugly
		"""
		crate_kjapp_model:added lanterns bunting_model:scale fix gaffeltruck1_model:publish fix planks_model:publish fix bolt_and_nut_model:scale fix barnehagetante_model:uv fix
		crate_kjapp_model:added lanterns, bunting_model:scale fix, gaffeltruck1_model:publish fix, planks_model:publish fix, bolt_and_nut_model:scale fix, barnehagetante_model:uv fix,
		"""
		fy_faen = self[COMMENT].strip().replace(',',', ').replace('   ',' ').replace('  ',' ').split(' ')
		for x in self._words_unresolved:
##			if x in ('model','uv'):
##				continue
			for i, w in enumerate(fy_faen):
				if x==w.replace(',',''):
					fy_faen[i] = '<font color=red>%s</font>' % x
		self._wordstring = self[COMMENT] + '<br>' + ' '.join(fy_faen)
		self._wordstring = ' '.join(fy_faen)
		return self._wordstring


	def _set_row_step_etype(self, steps):
		# eg 'ASSET: 02 Model'
		words = self[NAME].lower().split(' ')
		etype = words[0].replace(':','').capitalize()
		if any([words[0].startswith(x) for x in MAP_NAME_TO_TYPE]):
			etype = MAP_NAME_TO_TYPE[words[0]]
		step = words[-1]

		if step in steps\
		   and etype in ('Asset','Sequence','Seq','Shot'):
			self._entity_type, self._step =  etype, step
		else:
			self._entity_type, self._step = '', ''
		if self._entity_type=='Seq':
			self._entity_type = 'Sequence'


	def _set_hours(self):
		"""
		For entities that have no hours entered in the coment, decide average
		by first subtracting hours entered on any other entities in comment,
		then divide the remaining task hours by number of entities without
		hours in comment."""
		entries_w_hours  = [x for x in self._tasks if x['hours'] is not None]
		entries_wo_hours = [x for x in self._tasks if x['hours'] is None]
		specified_hours  = sum([float(x['hours']) for x in entries_w_hours])
		remaining_hours = (self[HOURS] - specified_hours)
		if entries_wo_hours:
			remaining_hours  /= len(entries_wo_hours)
		for entry in entries_wo_hours:
			entry['hours'] = remaining_hours


	def _set_user(self, users):
		"""All Qvisten employees have an id number that is used in Tripletex,
		and is added to the user record in Qshot as well."""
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
##			if k==HOURS:
##				data_updates[HOURS] = float(data[HOURS].replace(',','.')) # hour entry for whole record
			if v and all([x.isdigit() for x in v]): # cast to int
				data_updates[k] = int(v)
			elif v and all([x in DIGITS for x in list(v)]): # cast to float
				# floats may be written as 1.0 or 1,0 - so we're checking for both
				data_updates[k] = float(v.replace(',','.'))
		data.update(data_updates)
		del(data_updates)



class TaskWithTimeLog(sdict):
	"""Wraps a ``TimeLogEntry``, with additional Qshot specific info.

	For each ``TimeLogEntry``, we create *any number of* ``TaskWithTimeLog`` instances.
	Each ``TaskWithTimeLog`` represents one Qshot task. Again, each ``TimeLogEntry``
	may contain multiple entities, so if a ``TimeLogEntry`` for the step *model*
	refers to three assets, we create three separate ``TaskWithTimeLog`` instances.

	Since the artists usually work on one task for several days, there will be
	multiple ``TaskWithTimeLog`` instances per task, one for each day.

	Todo: this is probably what we'll use for Sql records

	  {'_critical_errors': [],
	   '_curent_value_remaining': None,
	   '_curent_value_worked': 1.13,
	   '_timelog_entry': <TimeLogEntry(duppe_look - Steven, 2016-09-07) at 0x6039870>,
	   '_user': {'code': u'Steven_Elvesaeter', 'employee_id': 9L, 'id': 249, 'shortname': u'Steven'},
	   'code': u'duppe_look',
	   'date': '2016-09-07',
	   'entity': 'duppe',
	   'entity_type': 'Asset',
	   'hours': 7.0,
	   'id': 61994L,
	   'link_type': u'Asset',
	   'step': 'look'}
	"""
	def __init__(self, *args, **kwargs):
		super(TaskWithTimeLog, self).__init__(*args, **kwargs)


class TaskData(sdict):
	def __init__(self, *args, **kwargs):
		super(TaskData, self).__init__(*args, **kwargs)
		self.summary = []
		for username, user_data in self.users.items():
			# should combine this with loop above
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
		return _tripletex_import_repr.TaskData_repr(self)

	def _repr_html_(self):
		return _tripletex_import_repr.TaskData_repr_html(self)


class TaskList(UserList):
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
		print u'\n'.join(text)
		Path(path).write(u'\n'.join(text))

	def changes(self):
		tasks = []
		for task in self:
			total_task_hours    = task['total_task_hours']
			total_task_days     = round(total_task_hours / HOURS_DAY, ROUND)
			change              = task['current_values']['worked'] != total_task_days
			if change:
				tasks.append(task)
		return TaskList(tasks)

	def asset_tasks(self):
		tasks = [x for x in self if x.link_type=='Asset']
		return TaskList(tasks)

	def shot_tasks(self):
		tasks = [x for x in self if x.link_type=='Sequence']
		return TaskList(tasks)

def set_seq_length():
	changes = False
	seqs = m.Sequence.find(m.Sequence.projectname=='elias', joinedload=['shots'])
	for seq in seqs:
		seq_length = sum([s.cut_duration for s in seq.shots
			              if s.cut_duration and not s.retired])
		if seq_length != seq.cut_duration:
			changes = True
			print 'UPDATE Sequence SET cut_duration = %s WHERE id=%s;' % (seq_length, seq.id)
			seq.cut_duration = seq_length
	if changes:
		m.Sequence.commit()


def update_db_tasks(entity_type, task_entries, commit=False, csv_path='',
                    raw_input_=False, print_changes=True):
	"""
	Extract the relevant Tripletex entry for each shot's sequence. Each entry shows all
	the hours worked and all the artists for each step on the sequence, and is
	formatted like this:

	Note that we will set the *same* values for each step's task on all shots
	in the sequence - since we're tracking work on a sequence by sequence basis,
	while the actual tasks are on a shot by shot basis. We should support both
	sequence based and shot-based workflows at some point in the future
	"""
	options = {'commit': commit, 'csv_path': csv_path, 'entity_type': entity_type,
	           'raw_input': raw_input_, 'print_changes': print_changes}
	del(commit, csv_path, raw_input_, print_changes, entity_type)

	if not options['commit']:
		import warnings
		warnings.warn('commit is False, so no changes will be applied')

	#---------------------------------------------------------------------------

	#UPDATES = {}
	BATCH_UPDATES = {}
	ADD_BATCH_ENTRY = _add_batch_entry
	#updates_text = []
	def _stupidprint(x):
		print x

##	assert isinstance(steps, (list,tuple)), TypeError('steps should be list')

	#---------------------------------------------------------------------------

	task_ids = [x['id'] for x in task_entries]
	# `task_entries` is dict of `TaskData` entries, keyed by dbtask id
	task_entries = dict((x['id'],x) for x in task_entries)

	if options['entity_type']=='Asset':
		db_tasks = m.Task.find(m.Task.id.in_(task_ids),
		                       m.Task.asset_id != None,
		                       joinedload=['asset'],
		                       precommit=False)
	elif options['entity_type']=='Sequence':
		db_tasks = m.Task.find(m.Task.id.in_(task_ids),
		                       m.Task.sequence_id != None,
		                       joinedload=['shot'],
		                       precommit=False)
	else:
		db_tasks = m.Task.find(m.Task.id.in_(task_ids),
		                       joinedload=['shot','asset'],
		                       precommit=False)

	if any([x.sequence_id for x in db_tasks]):
		shots = _get_shots()
	del(task_ids,x)

	#---------------------------------------------------------------------------


	for i, dbtask in enumerate(db_tasks):
		# `taskdata` is a `TaskData` instance, which contains
		# all log entries for one task, and the `total_task_hours` value
		taskdata = task_entries.get(dbtask.id)
		if taskdata:
			# `total_task_hours` is the sum of all `TimeLogEntry` instances per task,
			# which gives us the total number of days worked on it
			worked = round(taskdata['total_task_hours'] / HOURS_DAY, ROUND)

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

			if dbtask.link_type=='Sequence':
				# Just set seq bid_days right away if needed and fuck all,
				# since seq length may have changed since last time
				seq = dbtask.sequence
				x, seq_shots = None, None
				# Use default for layout; Shot.sec_per_day OR default for anim
				if dbtask.step=='layout':
					bid_days = seq.cut_duration / 24 / SEC_PER_DAY['layout']
				else:
					seq_shots = shots.get(seq.id)
					if seq_shots:
						if all([x['sec_per_day'] for x in seq_shots]):
							shot_bid_days = [(x['cut_duration'] / 24) / x['sec_per_day']
								             for x in seq_shots]
							bid_days = sum(shot_bid_days)
						else:
							warnings.warn('sec_per_day not set on all shots.'
							              ' Using default to calculate anim bid_days')
							bid_days = seq.cut_duration / 24 / SEC_PER_DAY['anim']
					else:
						# No shots on sequence. Skipping.
						continue
					del(seq, x, seq_shots)

				bid_days = round(bid_days, ROUND)
				if not dbtask.bid_days \
				   or round(dbtask.bid_days, ROUND) != bid_days:
					ADD_BATCH_ENTRY(dbtask, 'bid_days', bid_days, BATCH_UPDATES)

			else:
				# If this is an asset task, we'll use the bid_days that have
				# been set manually
##				worked   = dbtask.worked or 0
				bid_days = dbtask.bid_days

			days_adjust = dbtask.days_adjust or 0

			if bid_days and (days_adjust or worked):
				# Calculate work remaining on task. This is done by taking the
				# logged days and subtracting it from the bid days. If the number
				# of days exceed the bid days, it means the task is overdue and
				# it will be marked as such in the gui
				remaining = round((bid_days + days_adjust - worked), ROUND)
				# ((dbtask.bid_days,bid_days), (dbtask.days_adjust,days_adjust), (dbtask.worked,worked))

				if remaining != round(dbtask.remaining, ROUND):
					ADD_BATCH_ENTRY(dbtask, 'remaining', remaining, BATCH_UPDATES)
				del(remaining)
			del(days_adjust, worked)

			metadata = {'total_hours': taskdata['total_task_hours'],
			            'days': taskdata['days'],
			            'summary': taskdata['summary']}
			if dbtask._metadata:
				if eval(dbtask._metadata) != metadata:
					ADD_BATCH_ENTRY(dbtask, '_metadata', str(metadata), BATCH_UPDATES)
			else:
				ADD_BATCH_ENTRY(dbtask, '_metadata', str(metadata), BATCH_UPDATES)
			del(taskdata, metadata)

		else:
			# Not sure if this is actually reached.
			raise Exception('Made it Ma, top of the world')
			bid_days    = dbtask.bid_days or 0
			days_adjust = dbtask.days_adjust or 0
			# No Tripletex data exists, so just copy Task.bid_days value to
			# Task.remaining, since appearently no work has been done.
			# Do not do this if the task is final/omit - usually this happens with
			# tasks that were finished before we started logging hours on each
			# seq/step in Tripletex
			# breakpoint 2016-11-23
			if round(dbtask.remaining, ROUND) != bid_days \
			   and dbtask.status not in ('fin','omt'):
				step_changes.append('Copy bid_days to remaining (%s)' % (bid_days + days_adjust))
				UPDATES.append({'entity_type': 'Task',
				                'id': dbtask.id,
				                'remaining': bid_days + days_adjust}) # deprecate

			if step_changes:
				task_code = dbtask.code[:6]+'_'+dbtask.step
				if task_code != dbtask.code: # breakpoint 2016-06-01
					print 'Wrong task name: %s - should be %s' % (dbtask.code,task_code)
				changes[task_code] = step_changes
		# end loop
		del(i)

	# Strip all update entries that don't contain any actual updates
	#UPDATES = [x for x in UPDATES.values() if len(x)>3] # deprecate

	UPDATES2 = [] # not in use
	for batch_entry in BATCH_UPDATES.values():
		changes = dict((k,v) for k,v in batch_entry.items()
		                   if not k.startswith('__')
		                   and k not in ('_metadata','id','entity_type'))
		if changes:
			UPDATES2.append(batch_entry)
		del(batch_entry, changes)

	if not BATCH_UPDATES:
		print '\n' + '-'*80
		print 'No changes to save on asset or sequence tasks'
		if options['raw_input'] and (not options['entity_type']
		                             or options['entity_type']=='Sequence'):

			copy_seq_to_shot('elias') # HACK
			raw_input('Press Enter to quit')
			sys.exit(0)

		elif options['print_changes']:
			print 'No changes to save'
			return False
	else:
		# add changes to text list for printing. Note that there may be cases where
		# we only update the metadata, which we won't print
		updates_text = []
		for key in sorted(BATCH_UPDATES.keys()):
			for x in BATCH_UPDATES[key]['__text']:
				updates_text.append(x)

		if options['print_changes']:
			# Glitch: Metadata gets written no matter what, even if it doesn't have any changes
			print 'CHANGES:' if options['commit'] else 'PREVIEW:'
##			print '\n'.join(sorted([x for x in updates_text if 'remaining' not in x]))
			print '\n'.join(sorted(updates_text))

		if updates_text and options['raw_input'] \
		   and options['raw_input'] and not options['entity_type']:
			print '\n' + '-'*80
			raw_input('\nPress Enter to submit changes to database')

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
		print '\n' + '-'*80
		print 'Updating database...\n'
		for key, entry in BATCH_UPDATES.items():
			for k, v in entry.items():
				if k not in ('entity_type','id',) and not k.startswith('__'):
					setattr(entry['__record'], k, v)
					if entry['entity_type'] == 'Task' and k!='_metadata':
						print 'UPDATE Task SET `%s` = "%s" WHERE id=%s;' % (k, v, entry['id'])

		m.Task.commit()
	else:
		result = None
	return BATCH_UPDATES


def _add_batch_entry(entity, column, value, BATCH_UPDATES):
	# Just set value straight away on entity
	# We might want to use db.batch_update() later after the NEXT refactor
	if value in (0,None,'',False) and getattr(entity, column) in (0,None,'',False):
		return

	key = (entity.entity_type, entity.id)

	BATCH_UPDATES.setdefault(key, {'entity_type': entity.entity_type,
	                               'id': entity.id,
	                               '__record': entity,
	                               '__entity_code': entity.code,
	                               '__old_values':{},
	                               '__text': []})


	entry = BATCH_UPDATES[key]
	entry[column] = value
	if column != '_metadata':
		entry['__old_values'][column] = getattr(entity, column)
		entry['__text'].append("{code:<20} Change '{column}' from {old} to {new}"\
	                           .format(code = entity.code+':',
	                                   column = column,
	                                   old = getattr(entity, column),
	                                   new = value))


#def update_sec_per_day(projectname):


def copy_seq_to_shot(projectname, commit=True):
	print 'Updating shots'
	if not commit:
		import warnings
		warnings.warn('commit is False, so no changes will be applied')

	seqs = api.find('Sequence', projectname=projectname)
	shots = seqs.shots
	seq_tasks = seqs.tasks
	shot_tasks = shots.tasks
##	# todo:
##	Shot.tasks > find_matching_task('Sequence')
##	Seq.tasks > find_matching_task('Shot')
	UPDATES = []
	for shottask in shot_tasks: # shottask = shot_task[0]
		seqtasks = [x for x in shottask._shot._sequence._tasks
		            if x.step==shottask.step and x.master_task is not False]
		if len(seqtasks)==1\
			and (shottask['worked'] != seqtasks[0].worked\
		         or shottask['bid_days'] != seqtasks[0].bid_days\
##		         or shottask['days_adjust'] != seqtasks[0].days_adjust\
		         or shottask['worked'] != seqtasks[0].worked\
		         or shottask['remaining'] != seqtasks[0].remaining):
			UPDATES.append({'entity_type': 'Task',
			                'id':        shottask.id,
			                'bid_days':  seqtasks[0].bid_days,
##			                'days_adjust':  seqtasks[0].days_adjust,
			                '_metadata':  seqtasks[0]._metadata,
			                'worked':    seqtasks[0].worked,
			                'remaining': seqtasks[0].remaining})
	if not UPDATES:
		print 'No changes to shot tasks'
	elif commit and UPDATES:
		print 'Update %i shots' % len(UPDATES)
		result = db.batch_update2(UPDATES)
		return result
	return UPDATES



def set_default_remaining_days():
	tasks = m.Task.find(m.Task.projectname=='elias',
	                    m.Task.remaining==None,
	                    m.Task.bid_days!=None)
	for t in tasks:
		print 'set remaining', t, t.bid_days
		t.remaining = t.bid_days
	m.Task.commit()


##if __name__=='__main__':
##	reader = TripletexReader('elias', CSV_DIR + '/tripletex_Elias.csv')
##	shot_tasks = reader.shot_tasks
##	asset_tasks = reader.asset_tasks()
##	shot_tasks.write_csv()
##	asset_tasks.write_csv()
##	asset_tasks

RAW_INPUT = True
def main():
	set_seq_length()
	reader = TripletexReader('elias', CSV_DIR + '/tripletex_Elias.csv')

	updates = update_db_tasks('', reader.tasks,
                              commit = True,
                              csv_path = reader._csv_path,
                              raw_input_= RAW_INPUT,
                              print_changes = True)
	# todo: pass changed sequences to this function
	copy_seq_to_shot('elias')

	if RAW_INPUT:
		raw_input('Done')

if __name__=='__main__':
	import time
	if 'qshot-dev' in __file__:
		main()
	else:
		try:
			main()
		except Exception as err:
			print repr(err)
			raw_input("\n\nSomething's not right. I just can't do this, sorry.\nPress Enter to quit")
			import time
			time.sleep(2)
			print 'I said I was sorry, okay?'
			time.sleep(2)
			sys.exit(0)