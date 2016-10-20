# -*- coding: utf-8-*-
"""
**Project VBA reference:**
https://msdn.microsoft.com/en-us/library/office/ee861523.aspx

**Task**:
https://msdn.microsoft.com/en-us/library/office/ff866495.aspx
"""

from __future__ import division
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

# Lookup Qshot column names to corresponding internal Project column name
COLUMNS = {
    'step': 'Text4',
    'entity_id': 'Text1',
    'task_id': 'WBS'
}

STEPS = {'01 MODEL':    'model',
         '02 TEXTURE':  'texture',
         '03 LOOK':     'look',
         '04 RIG':      'rig',
         '05 SHAPES':   'shapes',
         '06 SETDRESS': 'setdress',
         '07 FUR':      'fur'}


STATUS_BY_NAME = {
    'omt':	'0%',
    'wtg':	'0%',
    'hld':	'0%',
    'rdy':	'0%',
    'rej':	'80%',
    'ip':	'50%',
    'rev':	'90%',
    'apr':	'95%',
    'tfix':	'96%',
    'tchk':	'99%',
    'fin':	'100%'}

STATUS_BY_PERCENTAGE = {
    '0%': 'wtg/omt/hld',
    '80%': 'rej',
    '50%': 'ip',
    '90%': 'rev',
    '95%': 'apr',
    '100%': 'fin'}

DATE_FORMAT = '%Y-%m-%d %H:%M'
DATE_FORMAT2 = '%Y-%m-%d'
API = True
VERBOSITY = 1
SKIP_INACTIVE = True
SAVEPOINTS = r'S:\pipeline\qscripts\savepoints'
KNUTSEN = False

import time
import datetime as dt
from qshot import Path, sdict, odict, LoggedInUser
LoggedInUser.set_user('MsProject')

from qshot.api._base import resolve_entity

# ------------------------------------------------------------------------------

from qshot.sql.model import Task, User
##import qshot.sql.events
##qshot.sql.events.NO_EVENTS = False

def query_callback(statement_str, statement, parameters, result):
	statement_str

##import qshot.sql.session
##qshot.sql.session.ECHO = True
##QUERIES = qshot.sql.session.QUERIES
##qshot.sql.session.QUERY_CALLBACK = query_callback

# ------------------------------------------------------------------------------
##TEXT_FIELDS = {
##    'QshotName': 'Text26'
##}


import time
import traceback
def _log(prefix, level, text, verbosity, start_time=0, stack=-2):
	tb = traceback.extract_stack()
	line = tb[stack][1]

	if level <= verbosity:
		if start_time:
			print '[{0}] {1:>3}  {2:>5}: {3}'\
			      .format(prefix, tb[-3][1], round(time.time()-start_time, 2), text)
		else:
			print '[%s] %s' % (prefix, text)


def _log_dict(level, data, verbosity):
	if level <= verbosity:
		print '-'*100
		for k in sorted(data.keys()):
			_log('', 2, '{0:>16} - {1}'.format(k, data[k]), verbosity)
		print '-'*100

def connect(verbosity=3, start_time=None):
	_log('', 1, 'Connect to MsProject', verbosity, start_time, -2)
	import win32com.client
	import pythoncom
	try:
		application = win32com.client.Dispatch('MSProject.Application')
	except:
		raise RuntimeError('Coul not connect to Project application')
	try:
		project = application.ActiveProject
	except:
		raise RuntimeError('Could not find active project document')
	_log('', 1, 'Connected to MsProject', verbosity, start_time, -2)
	return application, project


class MsTask(object):
	_date_format = '%m/%d/%y %H:%M:%S' # 2014-2-5 9:00:00 AM # USE REPR!
	def __init__(self, task, date_format=DATE_FORMAT):
		self.date_format = date_format
		#self._task = task
		self.obj = task
		self.entity_type = 'Asset'

	def __getstate__(self):
		data = self.__dict__.copy()
		del(data['obj'])
		return data

	def __setstate__(self, memo):
		#obj = self.__class__(self, task=None, entity_type=None)
		self.__dict__.update(memo)


	def _get_cached_attr(self, key, datatype=None):
		attr = '_'+key.lower()
		if not hasattr(self, attr):
			value = getattr(self.obj, key)
			if datatype:
				value = datatype(value)
			setattr(self, attr, value)
			return value
		return getattr(self, attr)


	def _get_date(self, key):
		value = self._get_cached_attr(key, int)
		if 'PyTime' in repr(value):
			#value = dt.datetime.strptime(str(value), self.date_format)
			"""The pywin32 extensions package includes an external PyTime type to
			handle time values coming back from COM objects. It was built before the
			Python standard library had the datetime types. If your datetime value is
			"sane" (ie is anywhere between 1970 and 2038) you can use the datetime's
			.from_timestamp constructor method. If not, you'll have to use PyTime's
			individual properties to construct the datetime object.
			http://timgolden.me.uk/python/win32_how_do_i/use-a-pytime-value.html
			"""
			value = dt.datetime.fromtimestamp(int(value))
			attr = '_'+key.lower()
			setattr(self, attr, value)
		return value

	@property
	def Active(self):
		return self._get_cached_attr('Active')

	@property
	def Name(self):
		return self._get_cached_attr('Name')

	@property
	def Work(self):
		return self._get_cached_attr('Work')

	@Work.setter
	def Work(self, value):
		if value is None:
			value = 0
		self.obj.Work = value

	@property
	def Start(self):
		return None
		return self._get_date('Start')

	@property
	def Finish(self):
		return None
		return self._get_date('Finish')

	@property
	def ResourceNames(self):
		value = self._get_cached_attr('ResourceNames')
		# qvisten hacks
		if 'verlie' in value:
			value = 'Morten Overlie'
		if 'Tangseth' in value:
			value = 'Oyvind Tangseth'
		return value


	# qvisten/qshot specific methods:
	@property
	def taskname(self):
		self._code = '%s_%s' % (self.Name, self.step)
		return self._code

	@property
	def task_id(self):
		return self._get_cached_attr(COLUMNS['task_id'], int)

	@property
	def step(self):
		step = self._get_cached_attr(COLUMNS['step'])
		if step in STEPS:
			step = STEPS[step]
		self._step = step
		return step

	@property
	def entity(self):
		data = {'entity_type': self.entity_type,
		        'code':        self.Name,
		        'id':          self._get_cached_attr(COLUMNS['entity_id'], int)}
		self._entity = data
		return data

	@property
	def task(self):
		data = {'entity_type': 'Task',
		        'code':         self.taskname,
		        'id':           self.task_id}
		self._task = data
		return data


	@property
	def work_hours(self):
		hours = round(self.Work / 60, 2)
		self._work_hours = hours
		return hours

	@property
	def work_days(self):
		hours = round(self.Work / 60 / 7.5,  2)
		self._work_days = hours
		return hours


##	@property
##	def Text10(self):
##		return getattr(self.obj, 'Text10')
##	@Text10.setter
##	def Text10(self, value):
##		setattr(self.obj, 'Text10', value)
##
##	@property
##	def ID(self):
##		return int(self.obj.ID)
##
##	@property
##	def Priority(self):
##		return int(self.obj.Priority)
##	@Priority.setter
##	def Priority(self, value):
##		self.obj.Priority = value


	def get(self, key):
		value = getattr(self.obj, key)
		if 'PyTime' in repr(value):
			#value = dt.datetime.strptime(str(value), self.date_format)
			"""The pywin32 extensions package includes an external PyTime type to
			handle time values coming back from COM objects. It was built before the
			Python standard library had the datetime types. If your datetime value is
			"sane" (ie is anywhere between 1970 and 2038) you can use the datetime's
			.from_timestamp constructor method. If not, you'll have to use PyTime's
			individual properties to construct the datetime object.
			http://timgolden.me.uk/python/win32_how_do_i/use-a-pytime-value.html
			"""
			value = dt.datetime.fromtimestamp(int(value))
		return value
	__getitem__ = get

	def set(self, key, value):
		if key in self.obj._prop_map_get_.keys():
			setattr(self.obj, key, value)
			if key in self.__dict__.keys():
				self.__dict__[key] = value
		else:
			raise AttributeError("MsProject.Task has no attribute named '%s'"%key)
	__setitem__ = set


class TaskList(object):
	"""Fetches tasks from MsProject and Qshot and matches them"""
	def __init__(self, entity_type, projectname, lazy=False, date_format=None,
	             verbosity=1, start_time=None):
		self.entity_type = entity_type
		self.projectname = projectname
		self.date_format = date_format
		self.verbosity = 5
		self.start_time = start_time
		self._app = None
		self._ms_project_file = None

		if not lazy:
			self.connect()
			self.main()

	def connect(self):
		self._app, self._ms_project_file = connect(self.verbosity, self.start_time)


	def main(self):
		if not self._app:
			self.connect()

		# get tasks from MsProject
		self.ms_tasks = self.get_ms_tasks()

		# get database records for tasks and users from qshot
		self.db_users, self.db_tasks = self.get_db_records(self.entity_type, self.projectname)

		# match up with task records
		self.matches, self.orphans_ms, self.orphans_db = self.match_tasks()
		self
##		# not in use yet
##		self.orphans_db_by_step = {}
##		self.orphans_ms_by_step = {}
##		self.orphans_db_xomt = dict((t.code, t) for t in self.orphans_db.values() if t.status!='omt')
##		self.orphans_db_xomt_usr = dict(((t.code,t.usernames), t) for t in self.orphans_db.values() if t.status!='omt')
##		for code, task in self.orphans_db.items():
##			self.orphans_db_by_step.setdefault(task.step, [])
##			if task.status!='omt':# or task.asset.type==1:
##				self.orphans_db_by_step[task.step].append(task.code)
##		for code, task in self.orphans_ms.items():
##			self.orphans_ms_by_step.setdefault(task.step, [])
##			self.orphans_ms_by_step[task.step].append(code)
##		self


	def get_ms_tasks(self, skip_inactive=SKIP_INACTIVE):
		tm = time.time()
		self.log(1, 'Find Ms tasks')
		ms_tasks = {}
		tasks = self._ms_project_file.Tasks
		ROW_RANGE = (200, 300)
		ROW_RANGE = None
		for i,obj in enumerate(tasks):
			# t is a COMObject/CDispatch object
			if ROW_RANGE and i < ROW_RANGE[0]+1:
				continue
			if ROW_RANGE and i > ROW_RANGE[1]-2:
				ROW_RANGE
				break
			if not obj:
				print 'task is None'
				continue
			if skip_inactive and not obj.Active:
				continue

			mstask = MsTask(obj)
			ms_tasks[mstask.task_id] = mstask


		message = 'Found %i Ms tasks in %s seconds' % (len(ms_tasks), round(time.time()-tm, 1))
		self.log(1, message)
		return ms_tasks


	def log(self, level, message):
		_log('', 1, message, self.verbosity, self.start_time, -4)


	def get_db_records(self, entity_type, projectname):
		tm = time.time()
		self.log(1, 'Find Qshot tasks')
		task_ids = self.ms_tasks.keys()
		db_tasks = Task.find(Task.id.in_(task_ids),
		                     joinedload = ['users'],#,'asset'],
		                     precommit = False)
		db_tasks = dict((t.id, t) for t in db_tasks)
		db_tasks = sdict(db_tasks)
		db_users = dict((usr.name, usr) for usr in User.find(precommit=False))
		message = 'Found %i Qshot tasks/%i users in %s seconds' % (len(db_tasks), len(db_users), round(time.time()-tm, 1))
		self.log(1, message)
		return db_users, db_tasks


	def match_tasks(self):
		self.log(2, 'match_tasks')
		UPDATES = []
		orphans_ms = {}
		orphans_db = {}
		matches = {}
		tm = time.time()

		i = 0

		for i, (task_id, ms_task) in enumerate(self.ms_tasks.items()):
			if self.entity_type=='Shot':
				#raise NotImplementedError('shot')
				if '(' in ms_task.entity:
					shotnames = []
					##print id(shotnames)
					shotnames = resolve_shot_range(ms_task.entity, None, shotnames)
					##print id(shotnames)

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
				#if '5003s' in ms_task.Name:
				#	print '    skip shot', ms_task.Name
				#	continue
				qs_task = self.db_tasks.get(task_id)

				if qs_task:
					ms_task.qs_task = qs_task
					qs_task.ms_task = ms_task
					matches[task_id] = (ms_task, qs_task)
				else:
					ms_task.qs_task = None
					orphans_ms[task_id] = ms_task

			for t in self.db_tasks.values():
				if not hasattr(t, 'ms_task'):
					orphans_db[t.code] = t

			if i%10 == 0:
				self.log(3, 'Matched %i of %i Ms tasks' % (i, len(self.ms_tasks)))

		message = 'Found %i matches, %s ms orphans, %i db orphans in %s seconds'\
		    % (len(matches), len(orphans_ms), len(orphans_db), round(time.time()-tm, 1))

		self.log(2, message)
		return matches, orphans_ms, orphans_db



class MsToQshot(TaskList):
	def diff(self):

		self.changes = []
		self._different = {
		    'start_date': {},
		    'due_date': {},
		    'users': {},
		    'duration': {}}
		self._same = {
		    'start_date': {},
		    'due_date': {},
		    'users': {},
		    'duration': {}}

		if self.entity_type == 'Shot':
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
			for task_id, (ms_task, qs_task) in self.matches.items():
				# task_id = self.matches.keys()[0]; ms_task, qs_task =self.matches[task_id]
				SOME_FUCKED_UP_EVENTS_BUG = [
					qs_task.start_date, qs_task.due_date, qs_task.usernames]

				self._do_attr('ms>db', ms_task, 'Start',          qs_task, 'start_date')
				self._do_attr('ms>db', ms_task, 'Finish',         qs_task, 'due_date')
				self._do_attr('ms>db', ms_task, 'ResourceNames',  qs_task, 'users')
				self._do_attr('ms>db', ms_task, 'Work',           qs_task, 'duration')

				### set duration
				##start = dt.datetime.strptime(ms_task['Start'], DATE_FORMAT)
				##end   = dt.datetime.strptime(ms_task['End'], DATE_FORMAT)
				##duration =  (end - start).seconds / 60.0 / 60.0
				##prinxt ms_task['Title'], ms_task['Effort'], duration
				##
				##if duration != qs_task.duration:
				##	self.changes.append({'qs_task': qs_task,
				##                    'omni_ms_task': ms_task,
				##                    'direction': 'ms>db',
				##                    'ms_task_name': ms_task['Title'],
				##                    'ms_key': 'Effort',
				##                    'qs_key': 'duration',
				##                    'old_value': qs_task.duration,
				##                    'new_value': duration
				##                    })
		self.changes = sorted(self.changes, key=lambda x: x['qshot_task_name'])
##		for c in self.changes:
##			print c['ms_task'].code, c['qs_task'].code


	def _do_attr(self, direction, ms_task, ms_key, qs_task, qs_key):
		if qs_key == 'users':
			if qs_task.users:
				db_value = qs_task.users[0].name
			else:
				db_value = None
		else:
			db_value = qs_task[qs_key]#

		if ms_key=='Work':
			ms_value = ms_task.work_days
		else:
			ms_value = ms_task[ms_key]

		if ms_value == 0.0 and db_value==None:
			#self._same[qs_key][qs_task.code] = (ms_value, db_value)
			return

		if ms_value == '':
			ms_value = None

		if db_value == ms_value\
		   or (ms_value=='' and db_value==None)\
		   or (ms_value==None and db_value==''):
			self._same[qs_key][qs_task.code] = (ms_value, db_value)
			return

		if qs_key == 'usernames':
			db_user = self.db_users.get(ms_value)
			if db_user and db_user.shortname == ms_value:
				ms_value = 'X '+db_user

		self._different[qs_key][qs_task.code] = (ms_value, db_value)

		# hackadoodledey
		if ms_value==u'Morten Øverlie':
			raise Exception('Morten Overlie')
		if ms_value==u'Øyvind Tangseth':
			raise Exception('Oyvind Tangseth')

		# compare dates regardless of timezone haaaaack
		if isinstance(db_value, dt.datetime) or isinstance(ms_value, dt.datetime):
			if isinstance(db_value, dt.datetime):
				db_value = db_value.strftime('%Y-%m-%d %H:%M:%S')

			if isinstance(ms_value, dt.datetime):
				ms_value = ms_value.strftime('%Y-%m-%d %H:%M:%S')

		if ms_value	== db_value:
			return


		change =  {'atttribute': '%s %s > %s' % (ms_task.Name,ms_key,qs_key),
		           'ms_task_name': ms_task.Name,
		           'ms_task_id': ms_task.task_id,
		           'qshot_task_name': qs_task.code,
		           'qshot_task_id': qs_task.id,
	               'direction': direction,
		           'step':      qs_task.step,
		           'qs_task':   qs_task,
	               'ms_task':   ms_task,
	               'ms_key':    ms_key,
	               'qs_key':    qs_key,
		           'qs_value': db_value,
		           'ms_value': ms_value,
		           'comment':   ''}

		if qs_key == 'usernames' and ms_value:
			if ',' in ms_value:
				raise ValueError("Multiple users not supported ('%s' on task '%s')"%(ms_value, qs_task.code))
			qs_task.users
			user = self.db_users.get(ms_value)
			if not user:
				raise Exception("Qshot has no user named '%s'"%ms_value)

		self.changes.append(change)

##		if qs_key=='usernames':
##			if ms_value and db_value:
##				change.update({'old_value': db_value,
##			                   'new_value': ''})
##				self.changes.append(change)
##				change = change.copy()
##
##				return change
##			elif ms_value:
##				#user = resolve_entity('User', ms_value, records=self.db_users)
##				user = self.db_users.get(ms_value)
##				if not user:
##					raise Exception("qShot has no user named '%s'"%ms_value)
##				if not db_value or user != db_value[0]:
##					change.update({'old_value': db_value,
##				                   'new_value': [user]})
##					self.changes.append(change)
##					return change
##			return None
##
####		if direction == 'ms>db' and ms_key=='Time':
####			change.update({'old_value': None,
####		                   'new_value': ms_value,
####		                   })
####			self.changes.append(change)
##		if direction == 'ms>db' and ms_value != db_value:
##			change.update({'old_value': db_value,
##		                   'new_value': ms_value})
##			self.changes.append(change)
##			return change
##		else:
##			return None


	def savepoint(self):
		try:
			pickleable = []
			for change in self.changes:
				entry = change.copy()
				del(entry['comment'])
				entry['qs_task'] = entry['qs_task'].id
				entry['ms_task'] = entry['ms_task'].get('Guid')
				pickleable.append(entry)
			import pprint
			fullname = Path(self._ms_project_file.FullName)
			modified = fullname.modified().format('%Y-%m-%d_%H.%M.%S')
			savepoint = Path(fullname.parent, 'savepoints',
			                 fullname.stem + '_' + modified + '.py')
			savepoint.write('import datetime\n\nTASKS = '+pprint.pformat(pickleable))
			print savepoint
		except Exception as err:
			print 'SAVEPOINT ERROR', err


	def sync_to_project(self):
		tm = time.time()
		import qshot.api as api
		print 'GO_BABY_GO'
		taskchanges = odict()
		TASKS = []
		self.savepoint()
		daterstr = dt.datetime.now().strftime('%Y-%m-%d %H.%M.%S')

##		if self.entity_type=='Shot':
##			# not sue waht all tat assset saving stuff is good for
##			return

##		for entry in self.changes:
##			taskchanges.setdefault(entry['qshot_task_name'], [])
##			taskchanges[entry['qshot_task_name']].append(entry)

		for i, entry in enumerate(self.changes):
			#changeset = {}
			ms_task, qs_task = entry['ms_task'], entry['qs_task']
			#for entry in task:
			if entry['ms_key'] == 'Work':
				ms_task.Work = entry['qs_value']
				text = ('bid_days: {bid_days}, duration: {duration}, '
			            'remaining: {remaining}, status: {status}').format(**qs_task.DATA)
				ms_task.obj.Text11 = daterstr
				ms_task.obj.Text10 = text

			if i%10 == 0:
				self.log(3, 'Matched %i of %i properties' % (i+1, len(self.changes)))

##				key = entry['qs_key']
##				value = entry['new_value']
##				if key=='users':
##					key = 'artist'
##					if not value:
##						value = []
##					else:
##						value = value
##
##				changeset[key] = value
##			TASKS.append((entry['qs_task'], changeset))
##		for task, changes in TASKS:
##			api.task.update(task,  user_records=self.db_users.values(), commit=False, **changes)
##
##		Task.commit()
##		return 'Updated %i values on %i tasks' \
##		       % (len(self.changes), len(taskchanges))


	def sync_to_qshot(self):
		tm = time.time()
		import qshot.api as api
		print 'GO_BABY_GO'
		taskchanges = odict()
		TASKS = []
		self.savepoint()

##		if self.entity_type=='Shot':
##			# not sue waht all tat assset saving stuff is good for
##			return

		for entry in self.changes:
			taskchanges.setdefault(entry['qshot_task_name'], [])
			taskchanges[entry['qshot_task_name']].append(entry)

		for task in taskchanges.values():
			changeset = {}
			for entry in task:
				key = entry['qs_key']
				value = entry['new_value']
				if key=='users':
					key = 'artist'
					if not value:
						value = []
					else:
						value = value

				changeset[key] = value
			TASKS.append((entry['qs_task'], changeset))
		for task, changes in TASKS:
			api.task.update(task,  user_records=self.db_users.values(), commit=False, **changes)

		Task.commit()
		return 'Updated %i values on %i tasks' \
		       % (len(self.changes), len(taskchanges))



def resolve_shot_range(text, seqname=None, shotnames=None):
	seqname = seqname or text.split('(')[0]
	if '(' in text:
		shotstring = text.split('(')[1].split(')')[0].strip()
	else:
		shotstring = text
	if ',' in shotstring:
		chunks = shotstring.split(',')
		for x in chunks:
			shotnames = resolve_shot_range(x, seqname, shotnames)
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

##from qshot.sql.model import Task
##tasks = Task.find(Task.projectname=='knutsen')
##for t in tasks:
##	if t.estimate_str != t.duration_str and t.status not in ('wtg','rdy'):
##		print t.code, t.status, t.estimate_str, '>', t.duration_str
##
##Task.commit()
##{'date_format': None,
## 'entity_type': u'Asset',
## 'lazy': True,
## 'projectname': u'elias',
## 'self': <msproject_sync.MsToQshot object at 0x059AA4F0>,
## 'start_time': None,
## 'verbosity': 1}

if __name__=='__main__':
	#tasks = MsToQshot('Asset', 'aukrust_maaneferd')
	start_time = time.time()
	_log(2, 'Start', 3, start_time)
	tasks = MsToQshot('Asset', 'elias',
	                  verbosity=VERBOSITY,
	                  start_time=start_time)

##	# need to actually get data from MsProject in order to pickle shit
##	for t in tasks.ms_tasks.values():
##		data = (t.Active, t.Name, t.Start, t.Finish, t.ResourceNames,
##		       t.entity, t.step, t.task)
##	from qshot import Path
##	pickle = Path(r'c:\qvisten_pipeline\qshot-dev\qshot\apps\schedule\msproject_sync.pcl')
##	pickle.write(tasks.ms_tasks, pickle=True)
##	tits = pickle.read(pickle=True)
	tasks.diff()
	tasks
	if 1:
		tasks.sync_to_project()