#!/usr/bin/python
# -*- coding: utf-8-*-
import time
import datetime as dt

from qshot import Path, odict, LoggedInUser
LoggedInUser.set_user('OmniPlan')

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

class OmniDump(object):
	def __init__(self, entity_type, projectname,
	             csv_path, date_format=DATE_FORMAT, lazy=False):
		self.entity_type = entity_type
		self.projectname = projectname,
		self.date_format = date_format,
		self.csv_path = Path(csv_path)

		# get database records for tasks and users from qshot
		self.get_qshot_data(entity_type, projectname)

		# get rows from csv
		self.omni_headers, self.omni_rows = self.read_csv()

		# match up with task records
		self.matches, self.orphan_rows, self.orphan_records \
		    = self.match_records_to_rows()

		# not in use yet
		self.orphan_records_by_step = {}
		for code, task in self.orphan_records:
			self.orphan_records_by_step.setdefault(task.step, [])
			self.orphan_records_by_step.setdefault(task.step, [])
			if task.status!='omt':
				self.orphan_records_by_step[task.step].append(task)
		for step, codes in self.orphan_records_by_step.items():
			self.orphan_records_by_step[step] = sorted(set(codes))



		self.CHANGES = []

		if not lazy:
			self.parse()

		from qshot.lib.helpers import time_pretty

		#self.CHANGES = sorted(self.CHANGES, key=lambda x: (x['task_name'],x['qshot_key']))
		#self.changes_all = self.CHANGES
		#self.CHANGES = []
		for c in self.CHANGES:
			c['code'] = '{task_name}-{qshot_key}'.format(**c)

# extra comments while debuging the time/effort bug
##			#print c['code'], c['qshot_key'], c['old_value'], c['new_value']
##			if c['qshot_key'] == 'duration_str':
##				start = dt.datetime.strptime(c['omni_row']['Start'], DATE_FORMAT)
##				end   = dt.datetime.strptime(c['omni_row']['End'],   DATE_FORMAT)
##				if c['qshot_task'].duration_str != c['new_value']\
##				   and c['qshot_task'].status not in ('wtg','rdy'):
##					c['comment'] = 'Old: %s New: %s (%s)' % (str(c['qshot_task'].duration_str).ljust(13),
##					                                          str(c['new_value']).ljust(13),
##					                                          c['qshot_task'].status)
##
##					print c['qshot_task'].code.ljust(20), c['comment']
##				else:
##					c['comment'] = c['qshot_task'].status
##				#self.CHANGES.append(c)



	def get_qshot_data(self, entity_type, projectname):
		self.task_records = Task.find(Task.projectname==projectname,
	                                  Task.link_type==entity_type,
	                                  joinedload = ['users'],
	                                  precommit = False)
		self.task_records = dict((t.code, t) for t in self.task_records)
		self.user_records = dict((usr.name, usr) for usr in User.find(precommit=False))


	def read_csv(self):
		text = Path(self.csv_path).read()
		lines = text.strip().split('\n')
		headers = lines[0].split(',')
		data = [headers]
		wsb_length = []

		for line in lines[1:]:
			values = line.split(',')
			row = odict()
			for i, k in enumerate(headers):
				try:
					row[k] = values[i]
				except:
					print 'ERROR', i, len(values)

			# OmniPlan rows are numbered as 1.1.2.3 etc. The highest wsb number
			# tells us which level contains the actual tasks
			row['_wsb_depth'] = len(row['WBS Number'].split('.'))
			wsb_length.append(row['_wsb_depth'])
			data.append(row)

		wsb_depth = sorted(wsb_length)[-1]
		for row in data[1:]:
			row = self._read_csv__extract_shit_from_row(row, wsb_depth)

		return headers, data


	def _read_csv__extract_shit_from_row(self, row, wsb_depth):
		if row['_wsb_depth'] == wsb_depth:
			#try:
			task_name = row['Title']
##			if '-' not in task_name and '_' not in task_name:
##				# this looks like a group row
##				for k in ('_production_number', '_entity', '_step', '_taskname'):
##					row[k] = None
##				return row
			project, task = task_name.split('-')
			row['_production_number'] = int(project)
			row['_entity'] = '_'.join(task.split('_')[:-1])
			row['_step'] = task.split('_')[-1]
			row['_taskname'] = task
##			except:
##				for k in ('_production_number', '_entity', '_step', '_taskname'):
##					row[k] = None
			#prinxt ''.join([('%s: %s'%(k,v)).ljust(30)\
			#               for k,v in row.items() if k.startswith('_')])
		else:
			for k in ('_production_number', '_entity', '_step', '_taskname'):
				row[k] = None
		return row


	def match_records_to_rows(self):
		UPDATES = []
		orphan_rows = []
		orphan_records = []
		matches = []

		for row in self.omni_rows[1:]:
			if not row['_taskname']:
				row['_record'] = None
				continue
			TASK = self.task_records.get(row['_taskname'])
			if TASK:
				row['_record'] = TASK
				TASK._omniplan_row = row
				matches.append((TASK.code, row, TASK))
			else:
				row['_record'] = None
				#TASK._omniplan_row = None
				orphan_rows.append((row['_taskname'], row))

		for t in self.task_records.values():
			if not hasattr(t, '_omniplan_row'):
				orphan_records.append((t.code, t))

		matches = sorted(matches)#, key=lambda x: x[0]
		orphan_rows = sorted(orphan_rows)#, key=lambda x: x[0])
		orphan_records = sorted(orphan_records)#, key=lambda x: x[0])

		return matches, orphan_rows, orphan_records



class OmniToQshot(OmniDump):

	def parse(self):
		self.CHANGES = []
		for name, row, record in self.matches:
			SOME_FUCKED_UP_EVENTS_BUG = [
		        record.start_date, record.due_date, record.usernames]

			start_date, due_date, usernames = None, None, None

			change_start_date = self._do_row('omni>qshot', row, 'Start', record, 'start_date')
			change_due_date   = self._do_row('omni>qshot', row, 'End',  record, 'due_date')
			change_user       = self._do_row('omni>qshot', row, 'Assigned',  record, 'users')
			change_duration_str=self._do_row('omni>qshot', row, 'Time',  record, 'duration_str')
			#change_TIME_str=self._do_row('omni>qshot', row, 'Time',  record, 'TIME')

			### set duration
			##start = dt.datetime.strptime(row['Start'], DATE_FORMAT)
			##end   = dt.datetime.strptime(row['End'], DATE_FORMAT)
			##duration =  (end - start).seconds / 60.0 / 60.0
			##prinxt row['Title'], row['Effort'], duration
			##
			##if duration != record.duration:
			##	self.CHANGES.append({'qshot_task': record,
			##                    'omni_row': row,
			##                    'direction': 'omni>qshot',
			##                    'task_name': row['Title'],
			##                    'omni_key': 'Effort',
			##                    'qshot_key': 'duration',
			##                    'old_value': record.duration,
			##                    'new_value': duration
			##                    })




	def _do_row(self, direction, omni_row, omni_key, qshot_task, qshot_key, date_format=DATE_FORMAT):
		qshot_value = qshot_task.get(qshot_key)

		omni_value = omni_row[omni_key]
		if omni_key in ('Start', 'End'):
			omni_value_orig = omni_value
			omni_value = dt.datetime.strptime(omni_value, DATE_FORMAT)
		if omni_value == '':
			omni_value = None

		change =  {'qshot_task': qshot_task,
	               'omni_row': omni_row,
	               'direction': 'omni>qshot',
	               'task_name': omni_row['Title'],
	               'omni_key': omni_key,
	               'qshot_key': qshot_key,
		           'comment': ''}

		if omni_key=='Assigned':
			if not omni_value and qshot_value:
				change.update({'old_value': qshot_value,
			                   'new_value': [],
			                   'code': omni_row['Title']+' '+qshot_key})
				self.CHANGES.append(change)
				return change
			elif omni_value:
				#user = resolve_entity('User', omni_value, records=self.user_records)
				user = self.user_records.get(omni_value)
				if not user:
					raise Exception("Qshot has never heard about anyone named '%s'"%omni_value)
				if not qshot_value or user != qshot_value[0]:
					change.update({'old_value': qshot_value,
				                   'new_value': [user]})
					self.CHANGES.append(change)
					return change
			return None

##		if direction == 'omni>qshot' and omni_key=='Time':
##			change.update({'old_value': None,
##		                   'new_value': omni_value,
##		                   })
##			self.CHANGES.append(change)
		if direction == 'omni>qshot' and omni_value != qshot_value:
			change.update({'old_value': qshot_value,
		                   'new_value': omni_value})
			self.CHANGES.append(change)
			return change
		else:
			return None


	def savepoint(self):
		try:
			pickleable = []
			for change in self.CHANGES:
				entry = change.copy()
				del(entry['omni_row'])
				entry['qshot_task'] = change['qshot_task'].id
				pickleable.append(entry)
			import pprint
			file = self.csv_path.replace('.csv', '__savepoint.py')
			file.write(pprint.pformat(pickleable))
		except Exception as err:
			print 'SAVEPOINT ERROR', err


	def save(self):
		tm = time.time()
		import qshot.api.task as api
		print 'GO_BABY_GO'
		taskchanges = odict()
		TASKS = []
		self.savepoint()

		for entry in self.CHANGES:
			taskchanges.setdefault(entry['task_name'], [])
			taskchanges[entry['task_name']].append(entry)

		for task in taskchanges.values():
			changeset = {}
			for entry in task:
				key = entry['qshot_key']
				value = entry['new_value']
				if key=='users':
					key = 'artist'
					if not value:
						value = []
					else:
						value = value[0]

				changeset[key] = value
			TASKS.append((entry['qshot_task'], changeset))
		for task, changes in TASKS:
			api.update(task, commit=False, **changes)

		Task.commit()
		return 'Updated %i values on %i tasks' \
		       % (len(self.CHANGES), len(taskchanges))


class QshotToOmni(OmniDump):

	def parse(self):
		self.CHANGES = []
		headers = self.omni_headers[:]
		headers.append('qshot_id')
		headers.append('qshot_status')
		self.write_omni_rows = []

##		for omni_row in self.omni_rows[1:]:
##			qshot_task = omni_row['_record']
##			#prinxt qshot_task, qshot_task.status
##			rewrite = omni_row.copy()
##			if qshot_task:
##				rewrite['qshot_id'] = qshot_task.id
##				status = qshot_task.status
##				if status not in ('',None,-1,'-1'):
##					rewrite['%Done'] = STATUS_BY_NAME[status]
##					rewrite['qshot_status'] = status
##				else:
##					rewrite['%Done'] = ''
##					rewrite['qshot_status'] = ''
##			self.write_omni_rows.append(rewrite)

		for omni_row in self.omni_rows[1:]:
			omni_row = omni_row.copy()
			qshot_task = omni_row['_record']

			if not qshot_task:
				#prinxt 'NO MATCHING TASK', omni_row['Title']
				self.write_omni_rows.append(omni_row)
				continue

			# STATUS
			omni_status = omni_row['%Done']
			qshot_status = qshot_task.status
			change_status = {'qshot_task': qshot_task,
			                 'omni_row':  omni_row,
			                 'direction': 'qshot>omni',
			                 'task_name': omni_row['Title'],
			                 'omni_key':  '%Done',
			                 'qshot_key': 'status',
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

			self.CHANGES.append(change_status)


			# --------------------------------------------------------------
			# USER
			omni_user = omni_row['Assigned']
			qshot_user = qshot_task.users
			if qshot_user:
				qshot_user = qshot_user[0].name

			change_user = {'qshot_task': qshot_task,
		                   'omni_row':  omni_row,
		                   'direction': 'qshot>omni',
		                   'task_name': omni_row['Title'],

		                   'omni_key':  'Assigned',
		                   'qshot_key': 'users',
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

			self.CHANGES.append(change_user)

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
##				qshot_user = qshot_task.users
##
##				if not qshot_user:
##					change.update({
##					    'changed': False,
##					    'omni_key':  'Assigned',
##					    'qshot_key': 'users',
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
##						    'omni_key':  '%Done',
##						    'qshot_key': 'status',
##						    'old_value': omni_row['%Done'],
##						    'new_value': qshot_status})
##						change['comment'] = 'Change status')
##					else:
##						change.update({
##						    'changed': False,
##						    'omni_key':  '%Done',
##						    'qshot_key': 'status',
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
	OmniDump(**{'date_format': '%Y-%m-%d %H:%M',
	            'lazy': False,
	            'entity_type': 'Asset',
	            'projectname': 'Knutsen',
	            'csv_path': r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\schedule\csv\knutsen_asset_v03.csv"})