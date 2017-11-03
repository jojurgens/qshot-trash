# -*- coding: latin1-*-
# Encosing must be Latin1 because Microsoft
"""
**Project VBA reference:**
https://msdn.microsoft.com/en-us/library/office/ee861523.aspx

**Application**
https://msdn.microsoft.com/en-us/library/office/ff865152.aspx

**Task**:
https://msdn.microsoft.com/en-us/library/office/ff866495.aspx
"""
from __future__ import division
__all__ = ['TaskList', 'MsToQshot', '_ChangeEntry']

import time
import datetime as dt
import warnings
import pywintypes
import qshot
from qshot import Path, sdict, odict, LoggedInUser
LoggedInUser.set_user('MsProject')

import qshot.programs.msproject as msproject
import config as appconfig
import qshot.lib.helpers as h
import qshot.sql.model as m

import qshot.loggers as _loggers
_LOGNAME = _loggers.get_logname(__file__)
HOURS_PER_DAY = 7.5 # dbconfig
DECIMAL_POINTS = 2
DOT = ','

t1 = '0   '
t1 = '1      '
t2 = '2         '

class TaskList(object):
	_log = _loggers.register_logger(_LOGNAME+'.TaskList')
	"""Fetches tasks from MsProject and Qshot and matches them"""
	def __init__(self, entity_type, projectname, lazy=False, date_format=None,
	             verbosity=1, start_time=None, APPX=None):
		self.entity_type = entity_type
		self.projectname = projectname
		try:
			self._qshot_app = qshot.core.connect_to_app2(self, APPX, 'TaskList') # FIXME: adds to App.registry.connected_widgets, even though it's not a widget
			import app as ms_app
			isinstance(self._qshot_app, ms_app.MsSyncApp)
		except:
			self._qshot_app = APPX

		self.date_format = date_format
		self.verbosity = 5
		self.start_time = start_time
		self.msproject = None
		self.active_project = None
		self.warnings = []

		# FIXME: Having to get tasks and users from app, since we need Ms task
		# ids in order to get Qshot tasks We should completely separate MsTasks
		# to its own class. If so, get MsTasks first then Qshot tasks, then pass
		# both to this class
		self._users = {
		    'users': self._qshot_app.get_qshot_users(),
		    'by_shortname': self._qshot_app.get_qshot_users('by_shortname'),
		    'by_ms_name': self._qshot_app.get_qshot_users('by_ms_name')}
		self._unresolved = {'ms_user':[], 'qs_user': []}

		if not lazy:
			self.connect()
			self.main()


	def connect(self):
		"""Connect to MsProject, using ``win32com``"""
		self.msproject, self.active_project = msproject.connect(self.verbosity, self.start_time)


	def main(self):
		"""
		* Call ``get_ms_tasks()`` to get tasks from MsProject
		* Call ``get_qshot_tasks()`` to get database records for tasks and users from qshot
		* Call ``match_tasks()`` to find matches between the two, orphan Qshot tasks and orphan Ms tasks

		This should be refactored so that Qsot fetching is done separately, probably by app

		Sets bunch of properties:

		  * `ms_tasks` (dict) - All ms tasks that have a Qshot task id, as dict keyed by Qshot id
		  * `ms_task_orphans` (list) - Ms task that have no Qshot task id.
		  * `matches` (dict) - Ms and Qs tasks with matching Qshot task ids, as dict keyed by Qshot id
		  * `ms_retired_tasks` (list) - Ms tasks that *do* have a Qshot id, but no match
		     found in Qshot - most likely because the Qshot task has been retired.
		  * `orphans_db` - Qshot tasks with no matching task found in MsProject

		This method is called automatically by ``__init__`` unless ``lazy`` is False"""
		if not self.msproject:
			self.connect()

		# get tasks from MsProject
		self.ms_tasks, self.ms_task_orphans = self.get_ms_tasks()

		# get database records for tasks and users from qshot
		self.db_users, self.db_tasks = \
		    self._qshot_app.get_qshot_tasks(self.entity_type, self.projectname)

		# match up with task records
		self.matches, self.ms_retired_tasks, self.orphans_db = \
		    self.match_tasks()

	def get_ms_tasks(self, filtered=True, skip_inactive=appconfig.SKIP_INACTIVE, row_range=None):
		# TODO: this should be a class on its own
		tm = time.time()
		self.log(1, 'Find Ms tasks')
		if row_range:
			if not isinstance(row_range, (list, tuple))\
			   or row_range and len(row_range)!= 2\
			   or not isinstance(row_range[0], (int,long)) \
			   or not isinstance(row_range[1], (int,long)):
				raise TypeError('row_range must be list with 2 ints')

		ms_tasks = {}
		orphans = [] # tasks with no Qshot id

		if filtered:
			# Project loop through filtered tasks
			# http://answers.microsoft.com/en-us/msoffice/forum/msoffice_project-mso_winother/project-loop-through-filtered-tasks/a364cd55-0b16-4f8c-bc1a-9b6192c96179
			skip_inactive = False
			self.msproject.SelectAll()
			selected_tasks = self.msproject.ActiveSelection.Tasks
			if not selected_tasks:
				return {}, {}
			tasks = [x for x in self.msproject.ActiveSelection.Tasks]
		else:
			tasks = self.active_project.Tasks
		#print [(t.Name, t.Text3, t.ResourceNames) for t in tasks]

		ROW_RANGE = None
		for i,obj in enumerate(tasks):
			# t is a COMObject/CDispatch object
			if row_range and i < row_range[0]+1:
				continue
			elif row_range and i > row_range[1]-2:
				row_range
				break
			elif not obj:
				print 'task is None'
				continue
			elif skip_inactive and not obj.Active:
				continue

			mstask = msproject.MsTask(obj)
			task_id = mstask.qs_task_id
			if task_id in (None, ''):
				self.add_warning('Missing Qshot Task Id: %s (%s, %s)' \
				                 % (mstask.Name, mstask.get_step(), mstask['UniqueID']))
				orphans.append(mstask)
			else:
				if task_id in ms_tasks:
					self.add_warning('Duplicate Qshot Task Id: %s' % task_id)
					ms_tasks[task_id] = None # will probably fail elsewhere but deal with that later
					#raise RuntimeError('More than row has Qshot Task Id %s' % task_id)
				ms_tasks[task_id] = mstask
				mstask.id = task_id

		message = 'Found %i Ms tasks in %s seconds' % (len(ms_tasks), round(time.time()-tm, 1))
		self.log(1, message)
##		self.get_all_shitfuckers(ms_tasks)
		return ms_tasks, orphans

	def log(self, level, message):
		msproject._log('', 1, message, self.verbosity, self.start_time, -4)
		return message

	def add_warning(self, message):
		self.warnings.append(message)
		self._log.warn(message)
		self.log(1, message)


	def match_tasks(self):
		self.log(2, 'match_tasks')
		UPDATES = []
		orphans_ms = []
		orphans_db = []
		matches = {}
		tm = time.time()

		for i, (task_id, ms_task) in enumerate(self.ms_tasks.items()):
			if self.entity_type=='Shot':
##				raise NotImplementedError('shot')
				if '(' in ms_task.entity:
					shotnames = []
##					print id(shotnames)
					shotnames = _resolve_shot_range(ms_task.entity, None, shotnames)
##					print id(shotnames)

					db_tasks = []
					ms_task.SEQUENCE_SHOT_TASKS = []
					for t in self.db_tasks.values():
						task_shotname = t.code[:13]
						if task_shotname in shotnames and t.step==ms_task.step:
							#print '#', ms_task.entity,  t.code
							db_tasks.append(t)
					ms_task.SEQUENCE_SHOT_TASKS = sorted(db_tasks, key=lambda x: x['code'])
					for qs_task in db_tasks:
						qs_task.ms_tasks = ms_task
						matches[qs_task.code] = (ms_task, qs_task)

				else:
					# get all shot tasks for current sequence
					db_tasks = []
					for t in self.db_tasks.values():
						if t.code.startswith(ms_task.entity) and t.step==ms_task.step:
							db_tasks.append(t)
					ms_task.SEQUENCE_SHOT_TASKS = sorted(db_tasks, key=lambda x: x['code'])
					for qs_task in db_tasks:
						qs_task.ms_tasks = ms_task
						matches[qs_task.code] = (ms_task, qs_task)
			else:
				qs_task = self.db_tasks.get(task_id)

				if qs_task:
					ms_task.qs_task = qs_task
					qs_task.ms_task = ms_task
					matches[task_id] = (ms_task, qs_task)
				else:
					ms_task.qs_task = None
					orphans_ms.append(ms_task)
			if i%10 == 0:
				self.log(3, 'Matched %i of %i Ms tasks' % (i, len(self.ms_tasks)))


		for t in self.db_tasks.values():
			if not hasattr(t, 'ms_task'):
				orphans_db.append(t)

		# there shouldnt be any ms orphans; they've been filtered out by
		# get_ms_tasks() already
		# Oh no it totally does
		for t in self.ms_tasks.values():
			if not hasattr(t, 'ms_task'):
				orphans_ms.append(t)


		message = 'Found %i matches, %s ms orphans, %i db orphans in %s seconds'\
		    % (len(matches), len(orphans_ms), len(orphans_db), round(time.time()-tm, 1))

		self.log(2, message)
		return matches, orphans_ms, orphans_db



class MsToQshot(TaskList):
	_log = _loggers.register_logger(_LOGNAME+'.MsToQshot')
	def diff(self, columns=None, error_callback=None):
		debug, info = self._log.debug, self._log.info
		self.changes = []
		if not columns:
##			sync_columns = [x for x in appconfig.SYNC_COLUMNS if x[1] in columns]
##			debug('Syncing colummns %s' % ','.join(columns))
##		else:
			#columns = [x['qs_key'] for x in appconfig.SYNC_COLUMNS2]
			columns = appconfig.SYNC_COLUMNS2

		self._log.info('Get ms/qs diff on %i columns' % len(columns))

##		self._different = dict((x,{}) for x in columns)
##		self._same = dict((x,{}) for x in columns)

		if self.entity_type == 'Shot':
			raise NotImplemented('sync shots')
			for ms_task in self.ms_tasks.values():
				if not hasattr(ms_task, 'SEQUENCE_SHOT_TASKS'):
					continue
				for qs_task in ms_task.SEQUENCE_SHOT_TASKS:
					#print ms_task.code, ms_task.ResourceNames, '---', qs_task.code, qs_task.usernames, qs_task.step

					SOME_FUCKED_UP_EVENTS_BUG = [
						qs_task.start_date, qs_task.due_date, qs_task.usernames]
					self._do_attr('ms>db', ms_task, 'Start',          qs_task, 'start_date')
					self._do_attr('ms>db', ms_task, 'Finish',         qs_task, 'due_date')
					self._do_attr('ms>db', ms_task, 'ResourceNames',  qs_task, 'users')
					self._do_attr('ms>db', ms_task, 'Work',           qs_task, 'duration')

		else:
			break_ = False
			for task_id, (ms_task, qs_task) in self.matches.items():
				info('diff %s' % qs_task.code)
				if break_:
					break
##				SOME_FUCKED_UP_EVENTS_BUG = [
##					qs_task.start_date, qs_task.due_date, qs_task.usernames]
##				SYNC_COLUMNS = [
##				    #('to_ms', 'time',        'worked',      'ActualWork',    'Actual Work',   'actual'),
##				    ('to_ms', 'time',        'remaining',   'RemainingWork', 'Remaining',     'remain'),
##				    ('to_ms', 'floatstr',    'bid_days',    'Text10',        'Bid Days',      'bid'),
##				    ('to_ms', 'float',       'days_adjust', 'Number12',      'Days Adjust',   'adjust'),
##				    ('to_ms', 'floatstr',    'worked',      'Text11',        'Days Worked',   'worked'),
##				    ('to_ms', 'str',         'status',      'Text6',         'Status',        'status'),
##				    ('both',  'int',         'priority',    'Priority',      'Priority',      'prio'),
##				    ('both',  'entity',      'usernames',   'ResourceNames', 'ResourceNames', 'user')
##				    ]
##				#('to_ms', 'int',         'id',          'Text2',         'Task ID',       'task_id'),
##				#('to_ms', 'time',        'bid/adjust',  'Work',          'Work',          'bid'),

				for column in columns:
##					if datatype !='time':#not in ('floatstr','int'):
##						continue
					result = self._do_attr(column['datatype'], ms_task, column['ms_key'],
					                       qs_task, column['qs_key'], error_callback)
			self.changes = sorted(self.changes,
			                      key=lambda x: (x.qs_task.code.lower(), x.qs_key))


	def _do_attr(self, datatype, task_ms, ms_key, task_qs, qs_key, error_callback):
		debug, info, nag, nag2 = self._log.debug, self._log.info, self._log.nag, self._log.nag2
		nag(t1+'%s/%s sync' % (qs_key,ms_key))
		# get the default columns from Ms that we always want

		task_attrs = {'Name': task_ms.Name, 'UniqueId': task_ms['UniqueId']}
		qs_value = task_qs[qs_key]
		try:
			ms_value = task_ms[ms_key]
		except pywintypes.com_error as err:
			self.warnings.append(("Failed to read '%s' on Ms Task '%s/%s (UniqueId: %s)':\n%s" \
			                     % (ms_key, task_ms.Name, task_ms.get_step(False), task_ms['UniqueId'], err)))
			return

		compare = Compare(datatype, ms_key, qs_key,
	                      task_ms[ms_key], task_qs[qs_key],
	                      self._users,
	                      **{'atttribute':      '%s/%s %s > %s' % (task_attrs['Name'],
		                                                           task_attrs['UniqueId'],
		                                                           ms_key, qs_key),
	                         'entity_type':     'MsSyncEntry',
	                         'ms_task_name':    task_ms.Name,
	                         'ms_task_id':      task_ms.qs_task_id,
	                         'qshot_task_name': task_qs.code,
	                         'qshot_task_id':   task_qs.id,
	                         'step':            task_qs.step,
	                         'qs_task':         task_qs,
	                         'int1':            task_attrs['UniqueId'],
	                         'ms_task':         task_ms
	                         })
		self.changes.append(compare)

	def days_to_minutes(self, days):
		if not days:
			return 0
		return days * 60 * 7.5

##class SyncToProject(object):
##	_log = _loggers.register_logger(_LOGNAME+'.SyncToProject')
##	def __init__(self, changes, lazy=False):
##		self.changes = changes
##		self._messages = {'change_entries': [],
##		                  'message': '',
##		                  'result': None}
##		if not lazy:
##			self.sync()

	def sync_to_project(self, changes=None):
		tm = time.time()
		log = self._log
		#debug, info, nag, nag2 = self._log.debug, self._log.info, self._log.nag, self._log.nag2
		#columns = columns or [x[1] for x in appconfig.SYNC_COLUMNS] # default: ['days_adjust', 'worked', 'remaining', 'bid/adjust', 'status', 'priority', 'usernames']

		changes = changes or self.changes
		# Stupid: Since data is passed to this method by the gui, we're actually
		# getting the grid data dicts. We've just added them to the grid data for
		# the time being
		# Oh, and this isn't ALWAYS the case - appearently only when doing
		# Sync Selected. Buggeti Bug
		if all([isinstance(x, dict) for x in changes]):
			changes = [x['_compare'] for x in changes]

		self._messages = {'change_entries': [],
		                  'message': '',
		                  'errors': [],
		                  #'columns': columns,
		                  #'activity': None,
		                  #'updates': UPDATES,
		                  'result': None
		                  }
		change_entries = self._messages['change_entries']

		self._log.critical('CLEAR_LOG')
		log.info('Syncing %s change entries to Project' % len(changes))

		for i, entry in enumerate(changes):
			if not entry.change:
				continue
			ms_key = entry.ms_key
			_DEBUG = {'qshot_task_id': entry.qshot_task_id,
			          'qs_key': entry.qs_key,
			          'qshot_task_name': entry.qshot_task_name} # Rollbar

			# Each Compare object holds two resolved values: The current Ms value
			# and the current Qs value. Each is represented by a ResolveValue
			# instance, which holds both the Ms and Qs version of the same value -
			# for example a text string for Ms.ResourceNames and an entity for
			# Qs.user - or minutes for Ms `worked` values, and number of days for
			# equivalent Qs values.

			# When syncing to Ms, we use Compare.resolved_qs.res_value_ms.
			# When syncing to Qs, we use Compare.resolved_ms.res_value_qs.
			old_ms_value = (entry.resolved_ms.res_value_ms
			                if entry.resolved_ms else '')

			new_ms_value = (entry.resolved_qs.res_value_ms
			                if entry.resolved_qs else '')

			if isinstance(new_ms_value, float):
				new_ms_value = round(new_ms_value, DECIMAL_POINTS)

			#if entry.datatype=='floatstr':
			## Value is float, but will be applied to a Text column.
			## Please email georg@qvisten.no for an explanation
			##setattr(entry.ms_task.obj, ms_key, floatstr(new_ms_value))
			##else:
			if entry.datatype in ('float','floatstr'):
				new_ms_value = floatstr(new_ms_value)
			try:
				setattr(entry.ms_task.obj, ms_key, new_ms_value)
			except pywintypes.com_error:
				change_entries.append(u"CONVERSION ERROR:\nFailed to set %s (%s) to '%s' on %s"
			                          % (ms_key, entry.qs_key, new_ms_value, entry.qshot_task_name))
				continue
			except Exception as err:
				change_entries.append(u"SHIT GOT SICK (%s):\nFailed to set %s (%s) to '%s' on %s:\n%s"
			                          % (err.__class__.__name__, ms_key, entry.qs_key, new_ms_value,
			                             entry.qshot_task_name, unicode(err)))
				continue

			change_entries.append(u"set ms value: {0:<20} {1:<20} = {2} (was {3})" \
		                          .format(entry.qshot_task_name,
		                                  '%s/%s' % (entry.qs_key, ms_key),
		                                  new_ms_value, old_ms_value))

	def sync_to_qshot(self, changes):
		tm = time.time()
		debug, info, nag, nag2 = self._log.debug, self._log.info, self._log.nag, self._log.nag2

		changes = changes or self.changes

		# Stupid: Since data is passed to this method by the gui, we're actually
		# getting the grid data dicts. We've just added them to the grid data for
		# the time being
		# Oh, and this isn't ALWAYS the case - appearently only when doing
		# Sync Selected. Buggeti Bug
		if all([isinstance(x, dict) for x in changes]):
			changes = [x['_compare'] for x in changes]

		self._messages = {'change_entries': [],
		                  'message': '',
		                  'activity': None,
		                  'updates': {},
		                  'result': None}
		change_entries = self._messages['change_entries']

		self._log.critical('CLEAR_LOG')
		info('Syncing %s change entries to Qshot' % len(changes))

		taskchanges = odict()
		UPDATES = self._messages['updates']
		attrs = []
		for entry in changes:
			if not entry.change:
				entry
				continue
			if entry.qs_key=='usernames':
				continue

			UPDATES.setdefault(entry['qshot_task_id'],
			                   {'entity_type': 'Task',
			                    'id': entry['qshot_task_id'],
			                    '__code': entry['qshot_task_name']})
			update_entry = UPDATES[entry['qshot_task_id']]


			# Each Compare object holds two resolved values: The current Ms value and
			# the current Qs value. Each is represented by a ResolveValue instance,
			# which holds both the Ms and Qs version of the same value - for example
			# a text string for Ms.ResourceNames and an entity for Qs.user - or
			# minutes for Ms worked values, and number of days for equivalent Qs
			# values.
			#
			# When syncing to Ms, we use Compare.resolved_qs.res_value_ms.
			# When syncing to Qs, we use Compare.resolved_ms.res_value_qs.
			old_qs_value = (entry.resolved_qs.res_value_qs
			                if entry.resolved_qs else '')
			new_qs_value = (entry.resolved_ms.res_value_qs
			                if entry.resolved_ms else '')

			# Shit, man - `remaining` is given in minutes in Ms and days in Qs
			# It's currently set to minutes res_value_qs. Should maybe improve that
			# Actually, I dont think we're supposed to sync Remaining to Qs ever,
			# thoug it;s the same issue with a couple of other Ms columns as well.
			if entry.qs_key=='remaining' and new_qs_value != 0:
				new_qs_value = (new_qs_value / 60 / HOURS_PER_DAY)
			if isinstance(new_qs_value, float):
				new_qs_value = round(new_qs_value, DECIMAL_POINTS)
			update_entry[entry.qs_key] = new_qs_value

			change_entries.append(u"set qs value: {id}/{name:<30} {ms_qs_key:<25} = {new_qs_value} (was {old_qs_value})" \
			                      .format(id = entry['qshot_task_id'],
			                              name = entry['qshot_task_name'],
			                              ms_qs_key = '%s > %s' % (entry['ms_key'], entry['qs_key']),
			                              old_qs_value = old_qs_value,
			                              new_qs_value = new_qs_value))
			attrs.append(entry['qs_key'])
			print change_entries[-1]
			#entry.messages'] = change_entries[-1]


		# Ok, now set the users - must mega fix this Task.user setting mess
		user_changes = [x for x in changes if x.qs_key=='usernames']
		if user_changes:
			task_ids = set([x.qshot_task_id for x in changes])
			user_ids = set([x.resolved_ms.res_value_qs.id for x in changes if x.resolved_ms])
			tasks = dict((x.id, x) for x in m.Task.find(m.Task.id.in_(task_ids)))
			users = dict((x.id, x) for x in m.User.find(m.User.id.in_(user_ids)))
			for change in user_changes:
				task = tasks[change.qshot_task_id]
				user = users[change.resolved_ms.res_value_qs.id]
				change_entries.append("TASK USER HACK: Change %s from %s to %s" % (task, task.users, [user]))
				task.users = [user]
			task.commit()

		attrs = len(set(attrs))
		self._messages['message'] = ('Synced %i attribute%s/%i values on %i tasks from Ms Project to Qshot'
		                             % (attrs, ('s' if attrs>1 else ''), len(changes), len(UPDATES)))
		info(self._messages['message'])


		if UPDATES:

			result = api.batch_update2(UPDATES.values(),
			                           batch_update_activity={'group':'sync_msproject_to_qshot',
			                                                  'projectname': 'kutoppen',
			                                                  'text': self._messages['message'],
			                                                  'project_id': changes[0]['qs_task'].project_id},
			                           commit_for_real = True)

			import pprint
			pprint.pprint(UPDATES)
			self._messages['result'] = result


		else:
			print 'No changes'


def floatstr(value, ndigits=1, remove_zero=True):
	text = str(round(value, ndigits))
	if remove_zero and (text.endswith('.0') or text.endswith(',0')):
		text = str(int(value))
	if DOT==',':
		text = text.replace('.',',')
	else:
		text = text.replace(',','.')
	return text

class ResolvedValue(object):
	def __init__(self, datatype, ms_key, qs_key, value, original_qs_timevalue=None):
		self.ms_key = ms_key
		self.qs_key = qs_key
		self.datatype = datatype
		self.original_qs_timevalue = original_qs_timevalue
		# temp calling attrs res_value_ms/qs to make easier to search for in code
		if datatype=='floatstr':
			# Float shown in text field. Perhaps this should be resolved when
			# reading from Project, but anyway...
			if isinstance(value, basestring):
				if value=='':
					value = 0.0
				else:
					value = float(value.strip().replace(',','.'))

		if qs_key=='usernames':
			self.res_display_qs = value.shortname
			self.res_display_ms = value.ms_project_name
			self.res_value_ms = value.ms_project_name
			self.res_value_qs = value

		elif datatype == 'time':
			self.res_value_ms = self.res_value_qs = value

			hours = value / 60
			days  = hours / HOURS_PER_DAY
			if value==0:
				text = '0'
			else:
				text = ('%s min (%sh/%sd)'
				        % (floatstr(value), floatstr(hours), floatstr(days)))
			self.res_display_ms = self.res_display_qs = text
##			if original_qs_timevalue:
##				# Qshot time values are converted from days to minutes
##				valuestr_qs = str(value)
##				if valuestr_qs.endswith('.0'):
##					valuestr_qs = int(value)
##				if str(original_qs_timevalue).endswith('.0'):
##					original_qs_timevalue = int(original_qs_timevalue)
##				self.res_display_qs = '%s min (%s d)'  % (valuestr_qs, original_qs_timevalue)
##			else:
##				self.res_display_qs = 'ANAL'

		elif isinstance(value, (int,long,float) or value is None):
			self.res_display_ms = self.res_display_qs = str(value)
			self.res_value_ms = self.res_value_qs = value

		else:
			self.res_display_ms = self.res_display_qs = \
			    self.res_value_ms = self.res_value_qs = value

		if self.res_display_ms.endswith('.0'):
			self.res_display_ms = self.res_display_ms.replace('.0', '')
		if self.res_display_qs.endswith('.0'):
			self.res_display_qs = self.res_display_ms.replace('.0', '')

		self.ms = {'key': ms_key,
		           'value': self.res_value_ms,
		           'display': self.res_display_ms}
		self.qs = {'key': qs_key,
		           'value': self.res_value_qs,
		           'display': self.res_display_qs}

	def __repr__(self):
		address = h.address(self)
		if self.qs_key == 'usernames':
			return '<ResolvedValue (user=`%s/%s`) at %s>' % (self.res_display_ms, self.res_display_qs, address)
		else:
			return '<ResolvedValue (%s=`%s`) at %s>' % (self.qs_key, self.res_display, address)

RESOLVE_ERROR = object()

class Compare(object):
	_log = _loggers.register_logger(_LOGNAME+'.Compare')
	def __init__(self, datatype, ms_key, qs_key, ms_value, qs_value, users, **kwargs):
		self.datatype, self.ms_key, self.qs_key, self.ms_value, self.qs_value, self._users = \
		    datatype, ms_key, qs_key, ms_value, qs_value, users
		self.__dict__.update(kwargs)

		# `resolved_ms/qs` *may* be the same as value, or it may be values on
		# either side converted to one common format. For example bid days etc in
		# minutes/hours/days (?), users as qshot entities, etc
		# We use the resolved values to figure out what needs to be changed.

		self.same = False
		self.change = False
		self.both_sides_none = False
		self._unresolved = {'ms_user':[], 'qs_user': []}

		if datatype=='entity':
			# Only entity we're syncing qat the moment is users. Maybe in the future
			# we'll need more, such as project
			result = self._compare_users(ms_key, qs_key, ms_value, qs_value)
		elif datatype=='time':
			result = self._compare_time(ms_key, qs_key, ms_value, qs_value) # not implemented
		else:
			result = self._compare(datatype, ms_key, qs_key, ms_value, qs_value)

		self.resolved_ms = result['resolved_ms']
		self.resolved_qs = result['resolved_qs']

		self.both_sides_none = False
		self.change = False

		log = self._log
		if self.resolved_ms == RESOLVE_ERROR\
		   or self.resolved_qs == RESOLVE_ERROR:
			self.change, self.same = False, False
			self.messages = 'Resolve error'
			log.info(t1+'Resolve error on %s/%s' % (qs_key, ms_key))
		elif (self.resolved_ms in (None, '')
		    and self.resolved_qs in (None, '')):
			# TODO: We probably won't allow None on text and number fields.
			# At least not on number
			self.same = True
			self.both_sides_none = True
			self.messages = 'Both sides have no value'
			log.nag2(t2+'Both sides have no value')
		elif (self.resolved_ms in (None, '')
		      or self.resolved_qs in (None, '')):
			self.change = True
			self.messages = 'One side has no value'
			log.nag2(t2+'One side has no value')
		else:
			self.change = self.resolved_ms.res_value_qs != self.resolved_qs.res_value_qs
			self.same = not self.change
			if self.change:
				self.messages = 'Different values'
				log.debug(t1+'Different values on %s: %s/%s' % (kwargs['qs_task']['code'], qs_key, ms_key))
			else:
				self.messages = 'Same values'
				log.nag2(t2+'Same values')


	def __contains__(self, key):
		return key in self.__dict__

	def __getitem__(self, key):
		return self.__dict__[key]

	_marker = object()
	def get(self, key, default=_marker):
		if default:
			return self.__dict__.get(key, default)
		return self.__dict__.get(key)


	def _compare(self, datatype, ms_key, qs_key, ms_value, qs_value):
		log = self._log
		if datatype in ('int', 'floatstr','float'):
			# Numbers can't be empty in MsProject, and we shouldn't allow it in
			# Qshot either - but at the moment, some columns allow NULL
			if qs_value in ('',None):
				qs_value = 0
		resolved_ms = ResolvedValue(datatype, ms_key, qs_key, ms_value)
		resolved_qs = ResolvedValue(datatype, ms_key, qs_key, qs_value)
		return {'resolved_ms': resolved_ms,
		        'resolved_qs': resolved_qs}


	def _compare_time(self, ms_key, qs_key, ms_value, qs_value):
		log = self._log
		if qs_value is None:
			qs_value = qs_value_to_minutes = 0
		else:
			qs_value_to_minutes = qs_value * 7.5 * 60
		resolved_ms = ResolvedValue('time', ms_key, qs_key, ms_value)
		resolved_qs = ResolvedValue('time', ms_key, qs_key, qs_value_to_minutes, qs_value)
		return {'resolved_ms': resolved_ms,
		        'resolved_qs': resolved_qs}


	def _compare_users(self, ms_key, qs_key, ms_value, qs_value):
		log = self._log

		if ms_value=='False':
			MS_VALUE3 = ''
		self._users_resolved = None

		if ms_value:
			userentity = self._users['by_ms_name'].get(ms_value.lower())
			if userentity:
				resolved_ms = ResolvedValue('entity', ms_key, qs_key, userentity)
				log.nag2(t2+'Resolved ms user: %s > %s' % (ms_value, resolved_ms.res_display_ms))
			else:
				self._unresolved['ms_user'].append(ms_value)
				resolved_ms = RESOLVE_ERROR
				self._users_resolved = False
				log.debug(t1+'Resolve error - ms user: %s' % ms_value)
		else:
			resolved_ms = None
			log.nag2(t2+'Ms user is None')

		if qs_value:
			userentity = self._users['by_shortname'].get(qs_value.lower())
			if userentity:
				resolved_qs = ResolvedValue('entity', ms_key, qs_key, userentity)
				log.nag2(t2+'Resolved qs user: %s > %s' % (qs_value, resolved_qs.res_display_qs))
			else:
				self._unresolved['qs_user'].append(qs_value)
				resolved_qs = RESOLVE_ERROR
				log.debug(t1+'Resolve error - qs user: %s' % qs_value)
		else:
			resolved_qs = None
			log.nag2(t2+'Qs user is None')
		return {'resolved_ms': resolved_ms,
		        'resolved_qs': resolved_qs}



def _resolve_shot_range(text, seqname=None, shotnames=None):
	seqname = seqname or text.split('(')[0]
	if '(' in text:
		shotstring = text.split('(')[1].split(')')[0].strip()
	else:
		shotstring = text
	if ',' in shotstring:
		chunks = shotstring.split(',')
		for x in chunks:
			shotnames = _resolve_shot_range(x, seqname, shotnames)
	elif '-' in shotstring:
		first, last = map(int, shotstring.split('-'))
		names = ['%s_s%03d.0' % (seqname, i) for i in range(first, last+1)]
		shotnames.extend(names)
	else:
		try:
			shotnames.append('%s_s%03d.0' % (seqname, int(shotstring)))
		except ValueError:
			x, y = shotstring.split('.')
			shotnames.append('%s_s%03d.%s' % (seqname, int(x), y))
	return shotnames