#!/usr/bin/python
# -*- coding: utf-8-*-
"""
Sync Qshot data with csv's from OmniPlan. This package is decrepated and
unsupported. Only MsProject is supported these days.

http://msdn.microsoft.com/en-us/library/office/microsoft.projectserver.client.task_di_pj14mref_members(v=office.15).aspx

"""

import time
import datetime as dt
from qshot import Path, odict, LoggedInUser
LoggedInUser.set_user('MsProject')
SAVEPOINTS = r'S:\pipeline\qscripts\savepoints'

from qshot.api._base import resolve_entity
#import qshot.schedule.msproject as msproject

# ------------------------------------------------------------------------------

from qshot.sql.model import Task, User
import qshot.sql.events
qshot.sql.events.NO_EVENTS = False

def query_callback(statement_str, statement, parameters, result):
	statement_str

##import qshot.sql.session
##qshot.sql.session.ECHO = True
##QUERIES = qshot.sql.session.QUERIES
##qshot.sql.session.QUERY_CALLBACK = query_callback

# ------------------------------------------------------------------------------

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
API = True



def connect():
	import win32com.client
	import pythoncom
	app = win32com.client.Dispatch('MSProject.Application')
	project = app.ActiveProject
	return app, project


class MsTask(object):
	_date_format = '%m/%d/%y %H:%M:%S' # 2014-2-5 9:00:00 AM # USE REPR!
	def __init__(self, task, date_format=None):
		self.date_format = date_format or self._date_format

		self._task = task
		self.Name = task.Name
		self.Work = task.Work
		self.ResourceNames = task.ResourceNames

		self.Start = self.get('Start')#dt.datetime.strptime(str(task.Start), date_format)
		self.Finish = self.get('Finish')#dt.datetime.strptime(str(task.Finish), date_format)

		self.work_hours = round(self.Work / 60, 2)
		self.work_days  = round(self.Work / 60 / 7.5,  2)


	def get(self, key):
		value = getattr(self._task, key)
		if 'PyTime' in repr(value):
			value = dt.datetime.strptime(str(value), self.date_format)
		return value
	__getitem__ = get

	def set(self, key, value):
		if key in self.task._prop_map_get_.keys():
			setattr(self._task, key, value)
			if key in self.__dict__.keys():
				self.__dict__[key] = value
		else:
			raise AttributeError("MsProject.Task has no attribute named '%s'"%key)
	__setitem__ = set


class TaskList(object):
	"""Fetches tasks from MsProject and Qshot and matches them"""
	def __init__(self, entity_type, projectname, lazy=False, date_format=None):
		self._entity_type = entity_type
		self._projectname = projectname
		self._date_format = date_format
		if not lazy:
			self.connect()
			self.main()

	def connect(self):
		self._app, self.PROJECT = connect()

	def main(self):

		# get tasks from Project
		self.ms_tasks = self.get_ms_tasks()

		# get database records for tasks and users from qshot
		self.db_users, self.db_tasks = self.get_db_records('Asset', 'knutsen')

		# match up with task records
		self.matches, self.orphans_ms, self.orphans_db \
		    = self.match_tasks()

		# not in use yet
		self.orphans_db_by_step = {}
		self.orphans_ms_by_step = {}
		self.orphans_db_xomt = dict((t.code, t) for t in self.orphans_db.values() if t.status!='omt')
		self.orphans_db_xomt_usr = dict(((t.code,t.usernames), t) for t in self.orphans_db.values() if t.status!='omt')
		for code, task in self.orphans_db.items():
			self.orphans_db_by_step.setdefault(task.step, [])
			if task.status!='omt':# or task.asset.type==1:
				self.orphans_db_by_step[task.step].append(task.code)
		for code, task in self.orphans_ms.items():
			self.orphans_ms_by_step.setdefault(task.step, [])
			self.orphans_ms_by_step[task.step].append(code)
		self


	def get_ms_tasks(self):
		tm = time.time()
		ms_tasks = {}
		tasks = self.PROJECT.Tasks
		for t in tasks:
			if not t:
				print 'task is None'
				continue
			if '-' not in t.Name:
				continue
			code = t.Name.split('-')[1]
			mstask = MsTask(t)

			mstask.code = code
			mstask.entity = '_'.join(mstask.code.split('_')[:-1])
			mstask.step = mstask.code.split('_')[-1]
			ms_tasks[code] = mstask
		print 'Fetched %i MsProject tasks in %s seconds' % (len(tasks), round(time.time()-tm, 1))
		return ms_tasks


	def get_db_records(self, entity_type, projectname):
		tm = time.time()
		db_tasks = Task.find(Task.projectname==projectname,
		                     Task.link_type==entity_type,
		                     joinedload = ['users','asset'],
		                     precommit = False)
		db_tasks = dict((t.code, t) for t in db_tasks)
		db_users = dict((usr.name, usr) for usr in User.find(precommit=False))
		print 'Fetched %i qShot tasks/%i users in %s seconds' % (len(db_tasks), len(db_users), round(time.time()-tm, 1))
		return db_users, db_tasks


	def match_tasks(self):
		UPDATES = []
		orphans_ms = {}
		orphans_db = {}
		matches = {}

		for code, ms_task in self.ms_tasks.items():
			db_task = self.db_tasks.get(code)

			if db_task:
				ms_task.db_task = db_task
				db_task.ms_task = ms_task
				matches[code] = (ms_task, db_task)
			else:
				ms_task.db_task = None
				orphans_ms[code] = ms_task

		for t in self.db_tasks.values():
			if not hasattr(t, 'ms_task'):
				orphans_db[t.code] = t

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

		for name, (ms_task, db_task) in self.matches.items():
			SOME_FUCKED_UP_EVENTS_BUG = [
		        db_task.start_date, db_task.due_date, db_task.usernames]

			#start_date, due_date, usernames = None, None, None

			change_start_date = self._do_attr('ms>db', ms_task, 'Start', db_task, 'start_date')
			change_due_date   = self._do_attr('ms>db', ms_task, 'Finish',  db_task, 'due_date')
			change_user       = self._do_attr('ms>db', ms_task, 'ResourceNames',  db_task, 'users')
			change_duration_str=self._do_attr('ms>db', ms_task, 'Work',  db_task, 'duration')
			#change_TIME_str=self._do_attr('ms>db', ms_task, 'Time',  db_task, 'TIME')

			### set duration
			##start = dt.datetime.strptime(ms_task['Start'], DATE_FORMAT)
			##end   = dt.datetime.strptime(ms_task['End'], DATE_FORMAT)
			##duration =  (end - start).seconds / 60.0 / 60.0
			##prinxt ms_task['Title'], ms_task['Effort'], duration
			##
			##if duration != db_task.duration:
			##	self.changes.append({'db_task': db_task,
			##                    'omni_ms_task': ms_task,
			##                    'direction': 'ms>db',
			##                    'task_name': ms_task['Title'],
			##                    'ms_key': 'Effort',
			##                    'db_key': 'duration',
			##                    'old_value': db_task.duration,
			##                    'new_value': duration
			##                    })
		self



	def _do_attr(self, direction, ms_task, ms_key, db_task, db_key):
		if db_key == 'users':
			if db_task.users:
				db_value = db_task.users[0].name
			else:
				db_value = None
		else:
			db_value = db_task.get(db_key) #

		if ms_key=='Work':
			ms_value = ms_task.work_days
		else:
			ms_value = ms_task[ms_key]

		if ms_value == 0.0 and db_value==None:
			#self._same[db_key][db_task.code] = (ms_value, db_value)
			return

		if ms_value == '':
			ms_value = None

		if db_value == ms_value\
		   or (ms_value=='' and db_value==None)\
		   or (ms_value==None and db_value==''):
			self._same[db_key][db_task.code] = (ms_value, db_value)
			return

		if db_key == 'usernames':
			db_user = self.db_users.get(ms_value)
			if db_user and db_user.shortname == ms_value:
				ms_value = 'X '+db_user

		self._different[db_key][db_task.code] = (ms_value, db_value)

		change =  {'atttribute': '%s %s > %s' % (ms_task.Name,ms_key,db_key),
	               'task_name': ms_task.code,
	               'direction': direction,
		           'db_task':   db_task,
	               'ms_task':   ms_task,
	               'ms_key':    ms_key,
	               'db_key':    db_key,
		           'old_value': db_value,
		           'new_value': ms_value,
		           'comment':   ''}

		if db_key == 'usernames' and ms_value:
			if ',' in ms_value:
				raise ValueError("Multiple users not supported ('%s' on task '%s')"%(ms_value, db_task.code))
			db_task.users
			user = self.db_users.get(ms_value)
			if not user:
				raise Exception("qShot has no user named '%s'"%ms_value)

		self.changes.append(change)

##		if db_key=='usernames':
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
				entry['db_task'] = entry['db_task'].id
				entry['ms_task'] = entry['ms_task'].get('Guid')
				pickleable.append(entry)
			import pprint
			fullname = Path(self.PROJECT.FullName)
			modified = fullname.modified().format('%Y-%m-%d_%H.%M.%S')
			savepoint = Path(fullname.parent, 'savepoints',
			                 fullname.stem + '_' + modified + '.py')
			savepoint.write('import datetime\n\nTASKS = '+pprint.pformat(pickleable))
		except Exception as err:
			print 'SAVEPOINT ERROR', err


	def save(self):
		tm = time.time()
		import qshot.api.task as api
		print 'GO_BABY_GO'
		taskchanges = odict()
		TASKS = []
		self.savepoint()

		for entry in self.changes:
			taskchanges.setdefault(entry['task_name'], [])
			taskchanges[entry['task_name']].append(entry)

		for task in taskchanges.values():
			changeset = {}
			for entry in task:
				key = entry['db_key']
				value = entry['new_value']
				if key=='users':
					key = 'artist'
					if not value:
						value = []
					else:
						value = value

				changeset[key] = value
			TASKS.append((entry['db_task'], changeset))
		for task, changes in TASKS:
			api.update(task,  user_records=self.db_users.values(), commit=False, **changes)

		Task.commit()
		return 'Updated %i values on %i tasks' \
		       % (len(self.changes), len(taskchanges))


class QshotToMs(TaskList):

	def parse(self):
		self.changes = []
		headers = self.omni_headers[:]
		headers.append('qshot_id')
		headers.append('qshot_status')
		self.write_omni_rows = []

##		for omni_row in self.omni_rows[1:]:
##			db_task = omni_row['_record']
##			#prinxt db_task, db_task.status
##			rewrite = omni_row.copy()
##			if db_task:
##				rewrite['qshot_id'] = db_task.id
##				status = db_task.status
##				if status not in ('',None,-1,'-1'):
##					rewrite['%Done'] = STATUS_BY_NAME[status]
##					rewrite['qshot_status'] = status
##				else:
##					rewrite['%Done'] = ''
##					rewrite['qshot_status'] = ''
##			self.write_omni_rows.append(rewrite)

		for omni_row in self.omni_rows[1:]:
			omni_row = omni_row.copy()
			db_task = omni_row['_record']

			if not db_task:
				#prinxt 'NO MATCHING TASK', omni_row['Title']
				self.write_omni_rows.append(omni_row)
				continue

			# STATUS
			omni_status = omni_row['%Done']
			qshot_status = db_task.status
			change_status = {'db_task': db_task,
			                 'omni_row':  omni_row,
			                 'direction': 'qshot>omni',
			                 'task_name': omni_row['Title'],
			                 'ms_key':  '%Done',
			                 'db_key': 'status',
			                 'old_value': omni_status,
			                 'new_value': '',
			                 'comment': '',
			                 'changed': False}

			if qshot_status in ('',None,-1,'-1'):
				if omni_status != '0%':
					change_status['changed'] = True
					change_status['new_value'] = '0%'
					change_status['comment'] = 'Remove status'

			else:
				qshot_status = STATUS_BY_NAME[qshot_status]
				if qshot_status != omni_status:
					change_status.update({
				        'changed': True,
				        'new_value': qshot_status})
					if omni_status:
						change_status['comment'] = 'Change status'
					else:
						change_status['comment'] = 'Add status'

			self.changes.append(change_status)


			# --------------------------------------------------------------
			# USER
			omni_user = omni_row['Assigned']
			qshot_user = db_task.users
			if qshot_user:
				qshot_user = qshot_user[0].name

			change_user = {'db_task': db_task,
		                   'omni_row':  omni_row,
		                   'direction': 'qshot>omni',
		                   'task_name': omni_row['Title'],

		                   'ms_key':  'Assigned',
		                   'db_key': 'users',
		                   'old_value': omni_user,
		                   'new_value': '',
		                   'comment': None,
		                   'changed': False}

			if not qshot_user:
				if omni_user:
					change_user['changed'] = True
					change_user['new_value'] = None
					change_user['comment'] = 'Remove user'

			else:
				if qshot_user != omni_user:
					change_user.update({
				        'changed': True,
				        'new_value': qshot_user})
					if omni_user:
						change_user['comment'] = 'Change user'
					else:
						change_user['comment'] = 'Add user'

			self.changes.append(change_user)

			# update the data that will be written to new omniplan csv
			write_omni_row = omni_row.copy()
			if change_user['changed']:
				write_omni_row['Assigned'] = change_user['new_value']
			if change_status['changed']:
				write_omni_row['%Done'] = change_status['new_value']

			self.write_omni_rows.append(write_omni_row)


	def save(self):
		from qshot.sql.util.write_csv import write_csv
		p = self.csv_path.splitext()
		self.csv_write_path = Path(p[0] + '_merge_from_qshot.csv').append_date(now=True)
		cleaned = []
		for row in self.write_omni_rows:
			entry = odict()
			for k,v in row.items():
				if not k.startswith('_'):
					entry[k] = v
			cleaned.append(entry)
		new_csv = write_csv(cleaned[0].keys(),
		                    cleaned,
		                    self.csv_write_path,
		                    delimiter=',')
		for row in new_csv:
			print '\t'.join(row)

		return 'Wrote %i tasks to %s' \
		       % (len(self.write_omni_rows), self.csv_write_path)

"""
for line in open('file'):
	print line










##				# STATUS
##				omni_user = omni_row['Assigned']
##				qshot_user = db_task.users
##
##				if not qshot_user:
##					change.update({
##					    'changed': False,
##					    'ms_key':  'Assigned',
##					    'db_key': 'users',
##					    'old_value': omni_row['Assigned'],
##					    'new_value': ''})
##					if omni_user != '':
##						change['changed'] = True
##						change['comment'] = 'Change user')
##
##				else:
##					qshot_user = qshot_user[0]
##
##					qshot_status = STATUS_BY_NAME[qshot_status]
##					if qshot_user != omni_user:
##						change.update({
##						    'changed': True,
##						    'ms_key':  '%Done',
##						    'db_key': 'status',
##						    'old_value': omni_row['%Done'],
##						    'new_value': qshot_status})
##						change['comment'] = 'Change status')
##					else:
##						change.update({
##						    'changed': False,
##						    'ms_key':  '%Done',
##						    'db_key': 'status',
##						    'old_value': omni_row['%Done'],
##						    'new_value': omni_row['%Done']})




			#else:
			#	change['comment'] = ['No matching qShot task']


			# change the row that will be written to new csv
			#omni_row['%Done'] = change['new_value']

			#self.write_omni_rows.append(omni_row)

		#self.save_csv()
"""

##from qshot.sql.model import Task
##tasks = Task.find(Task.projectname=='knutsen')
##for t in tasks:
##	if t.estimate_str != t.duration_str and t.status not in ('wtg','rdy'):
##		print t.code, t.status, t.estimate_str, '>', t.duration_str
##
##Task.commit()

if __name__=='__main__':
	tasks = MsToQshot('Asset', 'knutsen')
	tasks.diff()
	tasks.save()