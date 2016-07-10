# -*- coding: utf-8-*-

"""
Read a csv exported from the Tripletex time logging system, and exctract
task, user and hours from it.

The original TripleTex entries (TripleTasks) look like this:

===============   ==========  =======   ========================================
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
   '_task_entries': [<TaskTimeLog>, <TaskTimeLog>],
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


For each ``TimeLogEntry``, we create one or more ``TaskTimeLog`` instances.
Each ``TaskTimeLog`` represents one Qshot task. Again, each ``TimeLogEntry``
may contain multiple entities, so if a ``TimeLogEntry`` for the step *model*
refers to three assets, we create three separate ``TaskTimeLog`` instances.

Since the artists usually work on one task for several days, there will be
multiple ``TaskTimeLog`` instances per task, one for each day. The last step is to sum up the complete number of hours worked on each task. This is set on ``TripletexReader.tasks``, where each entry contains the data that will be saved to one task in Qshot. It looks more or less like this: ::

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
import StringIO
import re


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
# CHANGE THE FOLLOWING IF TRIPLETEX CSV FORMAT CHANGES, AND HOPE FOR THE BEST
# (this tells Python how to interpret the csv text)
# Please read https://docs.python.org/2/library/csv.html#csv-fmt-params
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
#CSV_DIR       = 'C:/qvisten_pipeline/qshot-dev/qshot/apps/schedule/_testfiles'
CSV_DIR       = 'S:/Schedule'
RAW_INPUT     = 'qshot-dev' not in __file__

if RAW_INPUT:
	print 'Running Tripletex Sync'
	print "Ignore Unicode error messages, it's just Python being a bore"
	print '-'*80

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
import qshot._ipython
import qshot.config_tasks as config_tasks

# ------------------------------------------------------------------------------
# Check for duplicate tasks. Old Qshot bug
##if __name__=='__main__':
##    check_dupes = db.execute(("SELECT COUNT(code), code, projectname FROM  task"
##                              " WHERE projectname in ('elias','odd')"
##                              " AND LINK_TYPE='Shot'"
##                              " AND retired=0"
##                              " GROUP BY projectname, code"))
##    dupes = []
##    for c in check_dupes:
##        if c['COUNT(code)'] > 1:
##            dupes.append(str(c))
##    if dupes:
##        print '-'*50
##        print 'DUPLICATE TASKS:'
##        print '\n'.join(dupes)
##        raw_input('Found duplicate tasks. Please tell Jo immediately. Press Enter to continue')

_SEQUENCE = '' # in case we want to test on just one sequence


class TripletexReader(object):
	def __init__(self, projectname, path, steps=None, lazy=False):
		self._csv_path = path
		self._projectname = projectname
		self._import_steps = steps or config_tasks.get_steps_all()
		self._steps_in_csv = None
		if not lazy:
			self.read()
		self

	def read(self):
		self._users = self._get_users()
		(self._tasks_by_name, self._steps_in_csv, self._entities) = \
			self._get_tasks('Shot', projectname=self._projectname)

		with open(self._csv_path, 'rt') as f:
			reader = csv.reader(f, dialect='Tripletex')
			raw_rows = [row for row in reader]
		del(reader, f)

		headers = [x.lower() for x in raw_rows[0]]
		self._rows = [dict(zip(headers, [x for x in row]))
				      for row in raw_rows[1:] if row]
		del(x, row, headers)

		(self.logentries_resolved,
		 self.logentries_unresolved,
		 self.logentries_no_step,
		 self.logentries_ignored,
		 self._task_timelogs) = [], [], [], [], []

		for row in self._rows:
			if not row[COMMENT] \
			   or not any([row[NAME].lower().startswith(x)
						   for x in ('asset','seq','sequence','shot')]):
				self.logentries_ignored.append(row)
				del(row)
			else:
				logentry = TimeLogEntry(self._import_steps, self._tasks_by_name,
								        self._entities,
								        self._users, row)
				del(row)
				if not logentry._step: # row that may match a qshot task, but not with one of the steps we're importing
					self.logentries_no_step.append(logentry)
				elif not logentry._tasks:
					self.logentries_unresolved.append(logentry)
				else:
					self.logentries_resolved.append(logentry)
				del(logentry)

		for logentry in self.logentries_resolved:
			# split timelog entry into separate task entries
			logentry._task_entries = []
			for task in logentry._tasks:
				task_data = task.copy()
				#task_data.update(task_data.pop('task'))
				task_data.update({'entity_type': logentry._entity_type,
				                  'step': logentry._step,
				                  '_critical_errors': logentry._critical_errors,
				                  '_timelog_entry': logentry,
				                  '_user': logentry._user})
				ttimelog = TaskTimeLog(task_data)
				self._task_timelogs.append(ttimelog)
				logentry._task_entries.append(ttimelog)
				del(ttimelog, task_data, task)
			del(logentry)

		if any([x._critical_errors for x in self._task_timelogs]):
			errors = []
			for x in self._task_timelogs:
				errors.extend(x._critical_errors)
			errors = sorted(set(errors))
			print '\nCRITICAL ERRORS:'
			print '\n'.join(errors)
			raw_input('No changes made. Press any key to quit.')
			sys.exit(0)
		self._make_summary()
		sdict


	def _get_tasks(self, entity_type_DEPRECATED, projectname): # bad mofo hack
		import qshot.api.db as db
		tasks = db.execute(("SELECT id,code,step,link_type FROM Task"
				            " WHERE projectname='%s'"
				            " AND link_type IN ('Asset','Sequence')"
				            " AND retired=0"
				            " ORDER BY code")
				           % (projectname))
		task_linked_entities = []
		for t in tasks:
			task_linked_entities.append('_'.join(t['code'].split('_')[:-1]))
		task_linked_entities = sorted(set(task_linked_entities))
		steps = list(set([x['step'] for x in tasks]))
		tasks_by_name = dict((x['code'],x) for x in tasks)
		#tasks_by_id   = dict((x['id'],x) for x in tasks)
		return tasks_by_name, steps, task_linked_entities


	def _get_users(self):
		import qshot.sql.helpers as sqh
		users = sqh.execute(("SELECT id,code,shortname,employee_id FROM User"
				             " WHERE employee_id IS NOT NULL"
				             " AND retired=0"
				             " ORDER BY code"))
		users = dict((x['employee_id'], x) for x in users)
		return users


	def _make_summary(self):
		task_summaries = {}
		for task_timelog in self.logentries_resolved:
			for task_entry in task_timelog._task_entries:
				#task_id = task_entry.id
				task_summaries.setdefault(task_entry.id, {'total_hours':0,
				                                          'id': task_entry.id,
				                                          'days':[],
				                                          'text': [],
				                                          'users':{},
				                                          '_task_timelogs':[]
				                                          })

				task_summaries[task_entry.id]['_task_timelogs'].append(task_entry)
		del(task_timelog, task_entry)

		for task_id, tasksum_data in task_summaries.items():
			for task_timelog in tasksum_data['_task_timelogs']:
				username = task_timelog._user['shortname']
				tasksum_data['users'].setdefault(username, {'days': [],
								                            'total_hours': 0,
								                            'text':[]})
				row_data = {'step':  task_timelog.step,
							'user':  username,
							'date':  task_timelog.date,
							'hours': task_timelog.hours,
							'_timelog_entry': task_timelog,
							'text':  ('{0} - {1}: {2} hours'\
								      .format(task_timelog.date, username,
				                              round(task_timelog.hours,1)))}
				row_data['_uuid'] = id(row_data)

				tasksum_data['users'][username]['days'].append(row_data)
				tasksum_data['days'].append(row_data)
				tasksum_data['text'].append(row_data['text'])
				tasksum_data['users'][username]['total_hours'] += task_timelog.hours
				tasksum_data['total_hours'] += task_timelog.hours
				del(task_timelog, username, row_data)
			del(task_id, tasksum_data)

		self.task_summaries = []
		for task_id, tasksum_data in task_summaries.items():
			#task = self._tasks_by_id.get(task_id)
			task_summary = TaskUpdateData(text        = tasksum_data['text'],
			                              code        = tasksum_data['_task_timelogs'][0]['code'],
			                              id          = task_id,
			                              total_hours =  tasksum_data['total_hours'],
			                              users       = tasksum_data['users'],
			                              days        = sorted(tasksum_data['days'], key=lambda x: x['date']))
			self.task_summaries.append(task_summary)


	def print_logentries(self):
		for entry in self.logentries_resolved:
			entry.print_()
		print '-' * 80
		print 'RESOLVED:   %i' % len(self.logentries_resolved)
		print 'UNRESOLVED: %i' % len(self.logentries_unresolved)
		print 'IGNORED:    %i' % len(self.logentries_no_step)

	def get_task(self, code):
		tasks = dict((x.code, x) for x in self.task_summaries)
		return tasks[code]

	def print_tasks(self):
		tasks_all = dict((x['id'],x) for x in self._tasks_by_name.values())
		for tid, data in task_summaries.items(): # tid = task_summaries.keys()[0]; data = task_summaries[tid]
			task = tasks_all.get(tid)
			print task['code'], '-', round(data['summary']['total_hours'],0), 'h'
			print '\t' + '\n\t'.join(data['summary']['text'])

##	def html(self):
##		class LKKLKLK(object):
##			def __init__(self, data):
##				self.data = data

	def _repr_html_(self):
		def shorten_data(x, max_len=300):
			x = str(x)
			if len(x) > max_len+2:
				x = '<i>%i items:<br></i> %s ... %s' % (len(v),  x[:max_len], x[-1])
			x = x.replace(" u'", " '")\
				.replace('{','&#123;')\
				.replace('}','&#125;')
			return x

		columns = [k for k in sorted(self.__dict__.keys())
				   if not k.startswith('__')]
		data = {}
		for k, v in self.__dict__.items():
			if k in ('_import_steps','_entities','_steps_in_csv',):
				data[k] = shorten_data(v)
			elif isinstance(v, (list, set, tuple, dict)):
				data[k] = '<i>%i items' % len(v)
			else:
				data[k] = v

		reload(qshot._ipython)
		return qshot._ipython.property_list(data, columns)
##		return LKKLKLK(self.__dict__)

	def preview(self, step=None, user=None, entity='',
		        min_hours=None, max_hours=None, hours=None,
		        min_date=None, max_date=None, date=None, week=None):
		"""gagga booga gigi"""
		filters = locals().copy()
		del(filters['self'])
		class LKKLKLK(object):
			columns = ['date_pretty', 'uke',  'dato', '_user', '_task', '_step', 'total_hours', 'task_hours', 'kommentar']
			headers = ['date_pretty', 'Week', 'Date', 'User',   'Task', 'Step',  'Total Hours', 'Task Hours', 'Tx Comment']

			def __init__(self, data, **filters):
				self.data = data
				self.filters = filters
				for k in ('date','min_date','max_date'):
					if filters[k]:
						filters[k] = dt.datetime.strptime(filters[k], '%Y-%m-%d').date()

			def _repr_html_(self):
				ff = self.filters
				rows = []
				for timelog_entry in self.data:
					#for task in task_ti
					entities = [x['entity'] for x in timelog_entry._task_entries]
					for task in timelog_entry._task_entries:
						entry = []

						total_hours = timelog_entry[HOURS]
						task_hours = task['hours']
						if ff['step'] and ff['step'].lower() != timelog_entry['_step']:
							continue
						if ff['entity'] and ff['entity'] != task['entity']:
							continue
						if ff['user'] \
						   and timelog_entry['_user']['shortname'].lower() != ff['user'].lower():
							continue
						if ff['hours'] and int(task_hours) != int(ff['hours']):
							continue
						if ff['min_hours'] and task_hours < ff['min_hours']:
							continue
						if ff['max_hours'] and task_hours > ff['max_hours']:
							continue
						if ff['week'] and int(timelog_entry['uke']) != int(ff['week']):
							continue

						if ff['min_date'] or ff['max_date'] or ff['date']:
							date = dt.datetime.strptime(timelog_entry['dato'], '%Y-%m-%d').date()
							if ff['min_date'] and date < ff['min_date']:
								continue
							if ff['max_date'] and date > ff['max_date']:
								continue
							if ff['date'] and date != ff['date']:
								continue

						for k in self.columns:
							if k=='date_pretty':
								date = dt.datetime.strptime(task['date'], '%Y-%m-%d')
								entry.append(date.strftime('%a, %B %d'))
							elif k=='total_hours':
								entry.append(round(total_hours, 1))
							elif k=='task_hours':
								entry.append(round(task_hours, 1))
							elif k=='_task':
								entry.append('<b>%s</b><font color=grey> - %i</font>' % (task['code'],task['id']))
							elif k=='_user':
								entry.append(timelog_entry['_user']['shortname'])
							elif k=='entities':
								entry.append(', '.join(entities))
							else:
								try:
									entry.append(unicode(timelog_entry[k]))
								except UnicodeDecodeError:
									entry.append('<font color=lightgrey>&aelig;&oslash;&aring; display error</font>')
						rows.append(entry)

				import jinja2
				html = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
				html = html.render(headers=self.headers, rows=rows)
				return html
		return LKKLKLK(self.logentries_resolved, **filters)


class TimeLogEntry(sdict):

	def __init__(self, import_steps, tasks_all, task_linked_entities, users, data):
		self._critical_errors = []
		self._step = data[NAME].split(' ')[-1].lower()
		self._entities_unresolved = []
		self._tasks_unresolved = []
		self._import_steps = import_steps

		data[HOURS] = float(data[HOURS].replace(',','.'))
		for k,v in data.items():
			if k==HOURS:
				continue
			elif v and all([x.isdigit() for x in v]):
				data[k] = int(v)
			elif v and all([x in list('01234567890,.') for x in list(v)]):
				#print 'FLOAT', k, v, float(v.replace(',','.'))
				data[k] = float(v.replace(',','.'))

		self.__dict__.update(data)
		self.data = data

		if not data[COMMENT]:
			raise Exception('no comment')

		self._parse_comment(tasks_all, task_linked_entities)
		self._set_row_step_etype(import_steps)
		self._set_user(users)
		self._set_hours()


	def __repr__(self):
		entities = ','.join(self._entities) or 'UNRESOLVED'
		return "<TimeLogEntry({step}:{entities} - {user}, {date}) {address}>"\
			   .format(step = self._step,
				       user     = self._user['shortname'],
				       date     = self.data[DATE],
				       entities = entities,
				       address = hex(id(self)).upper().replace('X', 'x'))


	def _parse_comment(self, all_tasks, task_linked_entities):
		entities_hours = {}
		words = re.sub(' +',' ',self[COMMENT].lower().replace(',',' '))
		words = [x.strip() for x in words.split(' ') if x]
		for w in words:
			if ':' in w:
				entity, hours = [x.strip() for x in w.split(':')]
			else:
				entity, hours = w, None
			# HACK
			#for st in self._import_steps:
			if entity.endswith(self._step):
				entity = entity.replace('_'+self._step, '')
			if entity in task_linked_entities:
				entities_hours[entity] = hours
			elif entity.lower() != self._step:
				self._entities_unresolved.append(entity)

		# Hook up tasks
		self._tasks = []
		for entity, hours in entities_hours.items():
			if hours:
				hours = float(hours)
			else:
				hours = None
			self._tasks.append({'entity': entity,
			                    'hours': hours,
			                    'step': self._step,
			                    #'task': None,
			                    'date': self.data[DATE]})
			task_code = entity + '_' + self._step
			if task_code in all_tasks.keys():
				self._tasks[-1].update(all_tasks[task_code])


	def _set_row_step_etype(self, steps):
		# eg 'ASSET: 02 Model'
		words = self[NAME].lower().split(' ')
		etype = words[0].replace(':','').capitalize()
		step = words[-1]
		if step in steps\
		   and etype in ('Asset','Sequence','Shot'):
			self._entity_type, self._step =  etype, step
		else:
			self._entity_type, self._step = '', ''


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
		TITS = self._tasks
		TITS


	def _set_user(self, users):
		"""All Qvisten employees have an id number that is used in Tripletex,
		and is added to the user record in Qshot as well."""
		self._user = users.get(self[EMPLOYEE_ID])
		if not self._user:
			try:
				username = '%s, ' % str(self.ansatt)
			except:
				username = ''
			message = ('Could not find matching user for %semployee id %s.'
					   ' Please make sure that the user exists in Qshot and the'
					   ' employee id has been set') % (username, self.ansattnummer)
			self._critical_errors.append(message)


	def print_(self):
		entry = self
		if self['_entities_unresolved']:
			unresolved = "\n  UNRESOLVED: %s" % self['_entities_unresolved']
		else:
			unresolved = ''
		data = dict(name     = self.data[NAME],
				    user     = self.data['ansatt'],
				    date     = self.data['dato'],
				    comment  = self.data[COMMENT],
				    tasks    = [x['code'] for x in self['_tasks']],
				    entities = self['_entities'],
				    unresolved = unresolved,
				    total    = self.data[HOURS],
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



class TaskTimeLog(sdict):
	"""::
	  {'_entity_count': 1,
	  '_entity_type': 'Asset',
	  '_hours': 7.5,
	  '_step': 'model',
	  '_task': {'code': u'stella_model', 'id': 62091L, 'step': u'model'},
	  '_task_id': 62091L,
	  '_timelog_entry': <TimeLogEntry(model:stella - Frode, 2016-03-21) 0x5D25898L>,
	  '_user': {u'code': u'Frode_Mohrsen',
				u'employee_id': 16L,
				u'id': 45L,
				u'shortname': u'Frode'},
	  'aktivitet navn': 'ASSET: 02 Model',
	  'ansatt': 'Frode Mohrsen',
	  'ansattnummer': 16,
	  'kommentar': 'MODEL: Stella',
	  'timer': 7.5,
	  'uke': 12
	  ...}
	"""
	def __init__(self, *args, **kwargs):
		super(TaskTimeLog, self).__init__(*args, **kwargs)

class TaskUpdateData(sdict):
	def __init__(self, *args, **kwargs):
		super(TaskUpdateData, self).__init__(*args, **kwargs)
		self.summary = []
		for username, user_data in self.users.items():
			# should combine this with loop above
			user_entry = {
				'user':        username,
				'actual_days': len(user_data['days']),
				'days':        round(user_data['total_hours'] / HOURS_DAY, 1),
				'start':       user_data['days'][0]['date'],
				'end':         user_data['days'][-1]['date']
			}
			self.summary.append(user_entry)

			#def _cleanup(self):
		self.summary = sorted(self.summary, key=lambda x: x['start'])

		for i, day in enumerate(self.days):
			#day = self.days[i] = day.copy()
			for k, v in day.items():
				if k.startswith('_'):
					del(day[k])


	def __repr__(self):
		return "<TaskUpdateData({code}:{id}) {usernames} - {num_days} days/{total_hours} hours at {address}>"\
			   .format(code=self.code, id=self.id,
		               total_hours = round(self.total_hours,1),
		               num_days = len(self.days),
				       usernames = ', '.join(self.users.keys()),
				       address = hex(id(self)).upper().replace('X', 'x'))

	def _repr_html_(self):
		text = ('<b>{code}</b> ({id}) - <br>{usernames} - {num_days} days/{total_hours} hours')\
		    .format(code=self.code, id=self.id,
		            total_hours = round(self.total_hours, 1),
		            num_days = len(self.days),
		            usernames= ', '.join(self.users.keys()))
		columns = ['date','hours','user', 'user_total']
		rows = []
		for day in self.days:
			user_entry = self.users[day['user']]
			rows.append([day['date'],
			             round(day['hours'],1),
			             day['user'],
			             round(user_entry['total_hours'], 1)])

		import jinja2
		table = jinja2.Environment().from_string(qshot._ipython.LIST_TABLE_TEMPLATE)
		table = table.render(headers=columns, rows=rows)
		table = table.replace('table-condensed"',' table-condensed; table-layout:fixed" ')
		table = table.replace('"font-size:12px"','"font-size:12px; width:400px"')
		return text + '<br>' + table



def apply_timelogs_to_tasks(tripletex_data):
	"""
	Extract the relevant  the Tripletex entry for each shot's sequence. Each entry shows all
	the hours worked and all the artists for each step on the sequence, and is
	formatted like this:

	**This comment is slightly out of date**
	::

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
	assert isinstance(tripletex_data, TripletexReader)
	import qshot.api as api
	#assert isinstance(steps, (list,tuple)), TypeError('steps should be list')

##	changes = {}
##	# Fetch shots and tasks from database.
##	shots = api.find('Shot', project=projectname)
##	isinstance(shots, api.ShotList)
##	shots.fetch_tasks()

	ttasks = dict((x['id'],x) for x in tripletex_data.tasks)
	#task_ids = [x['id'] for x in tripletex_data.tasks]
	db_tasks = m.Task.find(m.Task.id.in_(ttasks.keys()))
	#dict((x.id, x) for x in m.Task.find(m.Task.id.in_(task_ids)))

	UPDATES = {}
	updates_text = []
	for dbtask in db_tasks: # ttask = tripletex_data.tasks[0]
		ttask = ttasks.get(dbtask.id)
		if ttask:
			UPDATES[dbtask.id] = {'entity_type': 'Task',
						          'id': dbtask.id}
			tasksum = ttask['metadata']

			# total_hours is the sum of all timelog entries per task
			# which gives us the total number of days worked on it
			worked = round(tasksum['total_hours'] / HOURS_DAY, 1)

			if worked != dbtask.worked:
				updates_text.append("{0:<20} Change 'worked' from {1} to {2}"\
								    .format(dbtask.code+':', dbtask.worked, worked))
				UPDATES[dbtask.id]['worked'] = worked
				dbtask.worked = worked

##			# On tasks that have no worked days, we should still have bid_days
##			# (initial/default number of days alotted to task).
##			# But if bid_days haven't been set, there's nothing more to do
##			# TODO: Not entirely sure about this
##			if not dbtask.bid_days or not dbtask.worked:
##				dbtask # breakpoint 2016-06-01
##				continue

			if dbtask.bid_days and dbtask.worked:
				# Calculate work remaining on task. This is done by taking the
				# logged days and subtracting it from the bid days. If the number
				# of days exceed the bid days, it means the task is overdue and
				# it will be marked as such in the gui
				remaining = round(dbtask.bid_days - dbtask.worked, 1)

				if dbtask.remaining != remaining:
					updates_text.append("{0:<20} Change 'remaining' from {1} to {2}" \
										.format(dbtask.code+':', dbtask.remaining, remaining))
					UPDATES[dbtask.id]['remaining'] = remaining

			metadata = {'total_hours': tasksum['total_hours'],
						'days': tasksum['days'],
						'summary': tasksum['summary']}
			dbtask._metadata = str(metadata)

		else:
			# Not sure if this is actually reached - we might wanna fetch
			# ALL tasks for project/enttype and

			# No Tripletex data exists, so just copy Task.bid_days value to
			# Task.remaining, since appearently no work has been done.
			# Do not do this if the task is final/omit - usually this happens with
			# tasks that were finished before we started logging hours on each
			# seq/step in Tripletex
			if dbtask.remaining != dbtask.bid_days \
			   and dbtask.status not in ('fin','omt'):
				step_changes.append('Copy bid_days to remaining (%s)' % dbtask.bid_days)
				UPDATES.append({'entity_type': 'Task',
								'id': dbtask.id,
								'remaining': dbtask.bid_days})

			if step_changes:
				task_code = dbtask.code[:6]+'_'+dbtask.step
				if task_code != dbtask.code: # breakpoint 2016-06-01
					print 'Wrong task name: %s - should be %s' % (dbtask.code,task_code)
				changes[task_code] = step_changes


	UPDATES = [x for x in UPDATES.values() if len(x)>2]
	date = Path(tripletex_data._csv_path).modified().datetime

	if UPDATES:
		print 'CHANGES:'
		print '\n'.join(updates_text)
##		text = []
##		for k in sorted(changes.keys()):
##			print '{0:<15} {1}'.format(k, changes[k])
##		print '-'*50
		if RAW_INPUT:
			print '\n' + '-'*80
			raw_input('\nPress Enter to submit changes to database')
	else:
		if RAW_INPUT:
			print '\n' + '-'*80
			print('\nNO CHANGES.')
			for i in (5,4,3,2,1):
				print '.'*i
				time.sleep(1)
		sys.exit(0)

	activity = m.Activity(code = 'tripletex_update_task_'+date.strftime('%Y-%m-%d_%H.%M.%S'),
		                  name = 'Tripletex update task',
		                  project_id = db_tasks[0].project_id,
		                  projectname = db_tasks[0].projectname,
		                  text = ('Exported from Tripletex %s - %i changes.'
		                          % (date.strftime('%Y-%m-%d %H.%M.%S'),
		                             len(updates_text))),
		                  data = {'source': tripletex_data._csv_path,
		                          'source_date': date,
		                          'changes': updates_text})
	#activity.add_to_session()

	result = db.batch_update2(UPDATES)
	activity.commit()
	return UPDATES, result

if __name__=='__main__':
	import time
	#seqs = read_tripletex_csv(sched_dir + '/tripletex_odd_shots.csv', ['anim'])
	#apply_timelogs_to_tasks('odd', seqs, ['anim'], "S:/Schedule/tripletex_odd_shots.csv")
	reader = TripletexReader('elias',
		                     CSV_DIR + '/tripletex_elias.csv')
	#                         steps=['layout','block','anim'])
	preview = reader.preview()
	preview._repr_html_()
	reader.task_summaries[0]._repr_html_()
	# apply_timelogs_to_tasks(reader)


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