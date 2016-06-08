# -*- coding: utf-8-*-

from __future__ import division

import os,sys
import csv
import re

# ------------------------------------------------------------------------------
# CHANGE THE FOLLOWING IF TRIPLETEX CSV FORMAT CHANGES, AND HOPE FOR THE BEST
# (this tells Python how to interpret the csv text)
# Please read https://docs.python.org/2/library/csv.html#csv-fmt-params
csv.register_dialect('Tripletex', delimiter=';', quotechar='"')

# tripletex column names. These may change at any point without warning!
NAME = 'aktivitet navn'
USER = 'ansatt'
DATE = 'dato'
HOURS = 'timer'
COMMENT = 'kommentar'
DEFAULT_STEPS = ['anim','light','comp']
HOURS_DAY = 7.5
#-------------------------------------------------------------------------------

if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

from qshot import Path, sdict
import qshot.api.db as db
import qshot.sql.model as m

# ------------------------------------------------------------------------------
# Check for duplicate tasks. Old Qshot bug
if __name__=='__main__':
	check_dupes = db.execute("SELECT COUNT(CODE), CODE FROM  task WHERE projectname='odd'  AND LINK_TYPE='Shot' GROUP BY CODE")
	dupes = []
	for c in check_dupes:
		if c['COUNT(CODE)'] > 1:
			dupes.append(str(c['CODE']))
	if dupes:
		print '-'*50
		print 'DUPLICATE TASKS:'
		print '\n'.join(dupes)
		raw_input('Found duplicate tasks. Please tell Jo immediately. Press Enter to continue')

_SEQUENCE = '' # in case we want to test on just one sequence

def get_tasks(entity_type, projectname): # bad mofo hack
	import qshot.sql.helpers as sqh
	tasks = sqh.execute(("SELECT id,code,step FROM Task"
	                     " WHERE projectname='%s'"
	                     " AND link_type='%s'"
	                     " AND retired=0"
	                     " ORDER BY code")
	                    % (projectname, entity_type))
	task_linked_entities = []
	for t in tasks:
		task_linked_entities.append('_'.join(t['code'].split('_')[:-1]))
	task_linked_entities = sorted(set(task_linked_entities))
	steps = list(set([x['step'] for x in tasks]))
	tasks = dict((x['code'],x) for x in tasks)
	return tasks, steps, task_linked_entities


def _get_row_step_etype(row, steps):
	# eg 'ASSET: 02 Model'
	words = row[NAME].lower().split(' ')
	etype = words[0].replace(':','').capitalize()
	step = words[-1]
	if step in steps\
	   and etype in ('Asset','Sequence','Shot'):
		return etype, step
	return '', ''


class TripletexReader(object):
	"""
	Read a csv exported from the Tripletex time logging system, and exctract
	task, user and hours from it.

	The original data looks like this: ::


		{'Aktivitet Navn': 'anim_q001.0',
		 'Ansatt': 'Ollie Johnston',
		 'Dato': '2014-06-27',
		 'Prosjektnummer': '003',
		 'Timer': '0,75'}

	This returns a dict of entries for each sequence that contains each
	Tripletex logged day for each task, and adds up the total hours worked -
	combined and per user: ::

		'comp': {'days': [{'activity': 'comp_q002.0',
						   'date': '2014-10-13',
						   'hours': '1.00',
						   'user': 'Steven Elvesaeter'},
						  ...
				 'summary': [{'actual_days': 8,
							  'days': 3.2999999999999998,
							  'end': '2014-11-20',
							  'start': '2014-10-13',
							  'user': 'Steven'}
							  ...
				 'text': ['2014-10-13 - Steven Elvesaeter: 1.0 hours',
						  '2014-10-14 - Steven Elvesaeter: 3.5 hours',
						  ...
				 'total_hours': 25.0,
				 'users': {'Steven': {'days': [{'activity': 'comp_q002.0',
												'date': '2014-10-13',
												'hours': '1.00',
												'user': 'Steven Elvesaeter'},
											   ...
									  'total_hours': 25.0}}}, # total hours per user
		'total_hours': 25.0}}} # total hours for this seq/step

	If ``task_format`` is ``1``, we only extract sequence tasks, meaning tasks whose
	name is ``[step]_[seqname]`` - eg ``anim_q001.0``.

	If ``task_format`` is ``2``, we look in the description column for entries that
	match existing tasks.
	"""
	def __init__(self, path, steps=None, task_format=1, lazy=False):
		#self.rows = None
		#self.resolved = []
		#self.unresolved = []
		self.orphans = []
		self.path = path
		self._steps = steps
		self._steps_in_csv = None
		self._task_format = task_format
		self._headers = None
		if not lazy:
			self.read()

	def read(self):
		if self._task_format==1:
			if steps is None:
				steps = DEFAULT_STEPS
			elif isinstance(steps, basestring):
				steps = steps.split(',')
		else:
			self.tasks, self._steps_in_csv, self._task_linked_entities = \
			    get_tasks('Asset', projectname='elias')

		with open(self.path, 'rt') as f:
			reader = csv.reader(f, dialect='Tripletex')
			self._raw_rows = [row for row in reader]
		self._headers = [x.lower() for x in self._raw_rows[0]]


		data, self.ignore_rows = self._do_the_nigger()
		self.resolved, self.unresolved = self._parse_comments(data[:])
		#self.resolved = map(TimeLogEntry, resolved)
		self.print_()

		# split timelog entries into separate task entries


	def  _do_the_nigger(self):
		"""Extracts those rows that contain tasks we want to import"""
		data, ignore_rows = [], []
		for row in self._raw_rows[1:]:
			row = dict(zip(self._headers, row))
			row[HOURS] = row[HOURS].replace(',','.')
			key = row[NAME].lower()
			if self._task_format==1:
				# only include rows where the activity name is {task_step}_{sequence}
				if any([key.startswith(x+'_q') for x in steps]):
					data.append(row)
				else:
					ignore_rows.append(row)
			else:
				etype, step = _get_row_step_etype(row, self._steps)
				if step:
					row['_entity_type'] = etype
					row['_step'] = step
					data.append(row)
				else:
					ignore_rows.append(row)
		return data, ignore_rows


	def _parse_comments(self, data):
		"""Extract entity names from timelog comment, then find matching tasks."""
		task_entries = []
		resolved, orphans = [], []

		for i, entry in enumerate(data):
			entry = TimeLogEntry(entry)
			entry.parse_comment(self.tasks, self._task_linked_entities)
			entry.set_hours()
			data[i] = entry
##			if entry[NAME] != 'ASSET: 02 Model' or not entry[COMMENT]:
##				continue
##
##			words = re.sub(' +',' ',entry[COMMENT].lower().replace(',',' '))
##			words = [x.strip() for x in words.split(' ') if x]
##			entry['_entities'] = [x for x in words
##		                          if x in self._task_linked_entities]
##			##entry['_entities_unresolved'] = [x for x in words
##			##                                 if x not in self._task_linked_entities]
##			entry['_entities_unresolved'] = []
##			for x in words:
##				if x not in self._task_linked_entities:
##					if x.endswith('_model'):
##						entry['_entities'].append(x[:-len('_model')])
##					else:
##						entry['_entities_unresolved'].append(x)
##
##			entry['_tasks'] = []
##			for ent in entry['_entities']:
##				# Do task lookup using naming {entity}_{logentry._step}
##				task_code = ent + '_' + entry['_step']
##				if task_code in self.tasks.keys():
##					entry['_tasks'].append(self.tasks[task_code])

		for entry in data:
			if not entry._tasks:
				orphans.append(entry)
			else:
				resolved.append(entry)

		return resolved, orphans


	def print_(self):
		for entry in self.resolved:
			entry.print_()
		print '-' * 80
		print 'RESOLVED:   %i' % len(self.resolved)
		print 'UNRESOLVED: %i' % len(self.unresolved)
		print 'IGNORED:    %i' % len(self.ignore_rows)
##		entities = {}
##		for row in data:
##			# Read each Tripletex row and extract data from it.
##
##			# Figure out the Qshot task and step from the name of the task in
##			# Tripletex. For sequences, this is written as 'anim_q001', 'comp_q002' etc
##			if self._task_format==1:
##				step = row[NAME].split('_')[0].lower()
##				code = row[NAME].split('_')[1]
##				if _SEQUENCE and code != _SEQUENCE:
##					continue
##			else:
##				pass
##
##			# Get the first name of each user
##			full_name  = row['full_name'] = row[USER]
##			username = full_name.split(' ')[0]
##
##			# Each sequence has an entry that contains each Tripletex logged day for
##			# each task, and adds up the total hours worked - combined and per user
##			entities.setdefault(code, {'total_hours':0})
##			entities[code].setdefault(step, {'total_hours':0, 'days':[],
##		                                'text': [], 'users':{}, 'summary':[]})
##			entities[code][step]['users'].setdefault(username,
##		                                        {'days': [], 'total_hours': 0, 'text':[]})
##			step_entry = entities[code][step]
##
##			row[HOURS] = row[HOURS].replace(',','.')
##			hours = float(row[HOURS])
##
##			row_data = {'activity': row[NAME],
##		                'user':     row[USER],
##		                'date':     row[DATE],
##		                'hours':    row[HOURS],
##		                'text':     ('{0} - {1}: {2} hours'\
##		                             .format(row[DATE], full_name, round(hours,1)))}
##
##			step_entry['users'][username]['days'].append(row_data)
##			step_entry['days'].append(row_data)
##			step_entry['text'].append(row_data['text'])
##			step_entry['users'][username]['total_hours'] += hours
##	##		step_entry['users'][username]['text'].append(row_data['text'])
##			step_entry['total_hours'] += hours
##
##		for code, data in entities.items():
##			for step, step_entry in data.items():
##				if step == 'total_hours':
##					continue
##				for user,user_data in step_entry['users'].items():
##					summary = {
##				        'user':        user,
##				        'actual_days': len(user_data['days']),
##				        'days':        round(user_data['total_hours'] / HOURS_DAY, 1),
##				        'start':       user_data['days'][0]['date'],
##				        'end':         user_data['days'][-1]['date']
##				    }
##					step_entry['summary'].append(summary)
##					user
##				step_entry['days']    = sorted(step_entry['days'], key=lambda x: x['date'])
##				step_entry['summary'] = sorted(step_entry['summary'], key=lambda x: x['start'])
##
##		return entities


class TimeLogEntry(sdict):
	#def __init__(self, data):
	#	super(TimeLogEntry, self).__init__(data)
	#	self._set_hours()

	def __repr__(self):
		return "<TimeLogEntry({step}:{entities} - {user}, {date}) at {address}>"\
	              .format(step = self._step,
	                      user     = entry['ansatt'],
	                      date     = entry['dato'],
	                      entities = ','.join(entry['_entities']),
		                  address = hex(id(self)).upper().replace('X', 'x'))

	def parse_comment(self, all_tasks, task_linked_entities):
		entry = self
		self._step = self[NAME].split(' ')[-1].lower()
		if not self[COMMENT]:
			self._entities, self._entities_unresolved, self._tasks = [], [], []
		else:
			words = re.sub(' +',' ',entry[COMMENT].lower().replace(',',' '))
			words = [x.strip() for x in words.split(' ') if x]
			entry['_entities'] = [x for x in words
				                  if x in task_linked_entities]
			##entry['_entities_unresolved'] = [x for x in words
			##                                 if x not in task_linked_entities]
			entry['_entities_unresolved'] = []
			for x in words:
				if x not in task_linked_entities:
					if x.endswith('_model'):
						entry['_entities'].append(x[:-len('_model')])
					else:
						entry['_entities_unresolved'].append(x)

			entry['_tasks'] = []
			for ent in entry['_entities']:
				# Do task lookup using naming {entity}_{logentry._step}
				task_code = ent + '_' + entry['_step']
				if task_code in all_tasks.keys():
					entry['_tasks'].append(all_tasks[task_code])

	def set_hours(self):
		"""
		Now that we have all the tasks, decide average hours to add to each
		task by dividing by the on the number of assets mentioned in the
		entry's comment."""
		if self._entities:
			# divide by len(entities) or len(_entities_unresolved) as well?
			self._hours =  float(self[HOURS]) / len(self['_entities'])
		else:
			self._hours  = None

	def print_(self):
		entry = self
		if self['_entities_unresolved']:
			unresolved = "\n  UNRESOLVED: %s" % self['_entities_unresolved']
		else:
			unresolved = ''
		data = dict(name     = self[NAME],
		            user     = self['ansatt'],
		            date     = self['dato'],
		            comment  = self[COMMENT],
		            tasks    = [x['code'] for x in self['_tasks']],
		            entities = self['_entities'],
		            unresolved = unresolved,
		            total    = self[HOURS],
		            per_ent  = self['_hours'])

		text = ("\n'{name}' - {user}, {date}"
	            "\n     comment: '{comment}'"
	            "\n       tasks: {tasks}"
	            "\n    entities: {entities}"
	            "{unresolved}"
	            "\ntotal hours/hours per entity: {total}/{per_ent}")

		text = "{step}:{entities} - {user}, {date}"\
	              .format(step = self._step,
	                      user     = entry['ansatt'],
	                      date     = entry['dato'],
	                      entities = ','.join(entry['_entities']))
		print text.format(data)



def apply_tripletex_data_to_tasks(projectname, tripletex_data, steps,
                                  csv_path='', task_format=1):
	"""
	Get the Tripletex entry for each shot's sequence. Each entry shows all
	the hours worked and all the artists for each step on the sequence, and is
	formatted like this: ::

		{'anim': {'days': [{'activity': 'Anim_q001.0',
		                    'date': '2015-10-16',
		                    'hours': '0.50',
		                    'text': '2015-10-16 - Frank Thomas: 0.5 hours',
		                    'user': 'Frank Thomas'},
		                   ...],
		          'summary': [{'actual_days': 33,
		                       'days': 8.5999999999999996,
		                       'end': '2016-01-26',
		                       'start': '2015-10-16',
		                       'user': 'Frank'}],
		          'text': ['2015-10-16 - Frank Thomas: 0.5 hours',
		                   ...],
		          'total_hours': 64.5,
		          'users': {'Frank': {'days': [{'activity': 'Anim_q001.0',
		                                        'date': '2015-10-16',
		                                        'hours': '0.50',
		                                        'text': '2015-10-16 - Frank Thomas: 0.5 hours',
		                                        'user': 'Frank Thomas'},
		                                        ...],
		                               'text': [],
		                               'total_hours': 64.5}}},
		 'total_hours': 0}

	Note that we will set the *same* values for each step's task on all shots
	in the sequence - since we're trackin work on a sequence by sequence basis,
	while the actual tasks are on a shot by shot basis. We should support both
	sequence based and shot-based workflows at some point in the future
	"""
	import qshot.api as api
	assert isinstance(steps, (list,tuple)), TypeError('steps should be list')

	changes = {}
	# Fetch shots and tasks from database.
	shots = api.find('Shot', project=projectname)
	isinstance(shots, api.ShotList)
	shots.fetch_tasks()

	UPDATES = []
	for s in shots: # s = shots[0]
		seq_entry = tripletex_data.get(s.seqname, {})
		tasks = dict((t.step, t) for t in s.tasks)
		for step in steps:
			# get the Tripletex entry for this step.
			# This is a dict containing total_hours, users, summary, days, text
			step_entry = seq_entry.get(step)
			step_changes = []

			# Get the Qshot task for this shot/step
			task = tasks.get(step)

			if task and step_entry:
				# The tripletex parser sums the hours on all entries per
				# step_entry to get the total days worked on each step
				worked = round(step_entry['total_hours'] / HOURS_DAY, 1)

				if worked != task.worked:
					step_changes.append('Change task.worked from %s to %s' % (task.worked, worked))
					UPDATES.append({'entity_type': 'Task',
					                'id': task.id,
					                'worked': worked})
					task.worked = worked

				# On tasks that have no worked days, we should still have bid_days
				# (initial/default number of days alotted to task).
				# But if bid_days haven't been set, there's nothing more to do
				# TODO: Not entirely sure about this
				if not task.bid_days or not task.worked:
					task # breakpoint 2016-06-01
					continue

				# Calculate work remaining on task. This is done by taking the
				# logged days and subtracting it from the bid days. If the number
				# of days exceed the bid days, it means the task is overdue and
				# it will be marked as such in the gui
				remaining = round(task.bid_days - task.worked, 1)

				if task.remaining != remaining:
					step_changes.append('Change task.remaining from %s to %s' % (task.remaining, remaining))
					UPDATES.append({'entity_type': 'Task',
					                'id': task.id,
					                'remaining': remaining})

				metadata = {'days': step_entry['days'], 'summary': step_entry['summary']}
				task._metadata = str(metadata)

			elif task:
				# No Tripletex data exists, so just copy Task.bid_days value to
				# Task.remaining, since appearently no work has been done.
				# Do not do this if the task is final/omit - usually this happens with
				# tasks that were finished before we started logging hours on each
				# seq/step in Tripletex
				if task.remaining != task.bid_days and task.status not in ('fin','omt'):
					step_changes.append('Copy bid_days to remaining (%s)' % task.bid_days)
					UPDATES.append({'entity_type': 'Task',
					                'id': task.id,
					                'remaining': task.bid_days})

			if step_changes:
				task_code = task.code[:6]+'_'+task.step
				if task_code != task.code: # breakpoint 2016-06-01
					print 'Wrong task name: %s - should be %s' % (task.code,task_code)
				changes[task_code] = step_changes

	date = Path(csv_path).created().datetime

	if changes:
		print 'CHANGES:'
		text = []
		for k in sorted(changes.keys()):
			print '{0:<15} {1}'.format(k, changes[k])
		print '-'*50
		raw_input('\nPress Enter to submit changes to database')
	else:
		raw_input('No changes')
		sys.exit(0)

	activity = m.Activity(code = 'tripletex_update_task_'+date.strftime('%Y-%m-%d_%H.%M.%S'),
	                      name = 'Tripletex update task',
	                      project_id = shots[0].project_id,
	                      projectname = projectname,
	                      text = ('Exported from Tripletex %s - %i changes.'
	                              % (date.strftime('%Y-%m-%d %H.%M.%S'),
	                                 len(changes))),
	                      data = {'source': "S:/Schedule/Timeoversikt.csv",
	                              'source_date': date,
	                              'changes': changes})
	activity.add_to_session()
	activity.commit()

	db.batch_update2(UPDATES)

if __name__=='__main__':
	import time
	sched_dir = 'C:/qvisten_pipeline/qshot-dev/qshot/apps/schedule'
	sched_dir = 'C:/qvisten_pipeline/qshot-dev/qshot/apps/schedule/_testfiles'
	#seqs = read_tripletex_csv(sched_dir + '/tripletex_odd_shots.csv', ['anim'])
	#apply_tripletex_data_to_tasks('odd', seqs, ['anim'], "S:/Schedule/tripletex_odd_shots.csv")
	reader = TripletexReader(sched_dir + '/tripletex_elias.csv',
	                         steps=['model','rig'],
	                         task_format=2)
	reader


##	not_in_tripletext = m.Task.find(m.Task.projectname=='knutsen',
##		                            m.Task.link_type=='shot',
##	                                m.Task.step.in_(['light','anim','comp']),
##	                                m.Task.status=='fin')
##	for t in not_in_tripletext:
##		t.remaining = 0.0,
##		print t, t.remaining
##
##	t.commit()


	print '\nDone'
	time.sleep(1)

# RESOLVED:   53
# UNRESOLVED: 14