from __future__ import print_function, division

import os
import time
import csv
csv.register_dialect('commatose', delimiter=',')
"""
ASSETS	(FRA TASKS)			(TIL SEKVENS)
omniplan naming csv column	qID	assigned	effort (hours)	priority
q-shot column	task id	username	bid_days	priority
152251	simon	32	200
"""

HOURS_PER_DAY = 7.5

if __name__=='__main__':
	import os, sys, imp
	print(__file__)
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

tm = time.time()
import qshot
from qshot.qsix import unicode, raw_input
from qshot import api
if qshot._API2:
	from qshot.api.util import bulk_create_assets, bulk_create_tasks
else:
	from qshot.api.util import bulk_create_assets, bulk_create_tasks
import qshot.sql.model as m

from qshot import loggers
LOG = loggers.getLogger(__name__)
loggers.setLevel(loggers.INFO)
LOG.setLevel(loggers.NAG)
loggers.addSocketHandler()

LOG.critical('CLEAR_LOG')
LOG.info('Running '+__file__)
LOG.info('Imported modules in {0:.2f}s'.format(time.time()-tm))

ASSETS = []
import qshot.sql.events
qshot.sql.events._FUCKING_USERNAME_HACKSHIT = 'OmniPlan'


class TaskImporter(object):
	def __init__(self, csv_path, hours_per_day=HOURS_PER_DAY, lazy=False):
		self._csv_path = csv_path
		self._hours_per_day = hours_per_day
		self._column_mapping = self._column_mapping()
		self.errors, self.warnings = [], []
		self._changes = {}
		if not lazy:
			self.run()

	def run(self, commit=True):
		self.omni_rows, self.qshot_rows = self._read_csv()
		self.qshot_tasks = self._resolve_qshot_entities()
		self._users = m.User.find()
		# figure out missing stuff here
		self.sync_values()
		if commit:
			self.update_qshot()

	def _column_mapping(self):
		COLUMN_MAPPING = {
			# Omniplan Name         # qshot column, import, mapper, validator
			'qID':                  ('id',          False, int),
			'Title':                ('code',        False),
			'Effort (hours)':       ('bid_days',    True,  lambda v: hours_to_days(v, self._hours_per_day)),
			'Assigned':             ('usernames',   True), #, lambda *x: resolve_user(*x)),
			'Priority':             ('priority',    True, int), # push to seq
		}
		"""
			#'WBS Number':           ('',            False),
			#'Start':                ('start_date',  False),
			#'End':                  ('due_date',    False),
			#'Time (hours)':         ('',            False),
			#'Duration':             ('',            False),
			#'Effort':               ('',            False),
			#'Completed':            ('',            False),
			#'Task Cost':            ('',            False),
			#'Planned Start':        ('',            False),
			#'Start Variance':       ('',            False),
			#'Planned End':          ('',            False),
			#'End Variance':         ('',            False),
			#'Start After':          ('',            False),
			#'End Before':           ('',            False),
			#'Prerequisites':        ('',            False),
			#'Notes':                ('',            False),
			#'Resources Cost':       ('',            False),
			#'Total Task Cost':      ('',            False),
			#'qshot_id':             ('',            False),
			#'budget_days':          ('',            False),
			#'budget_costs':         ('',            False),
			#'left':                 ('',            False),
			#'center':               ('',            False),
			#'right':                ('',            False),
			#'dep':                  ('',            False),
			#'print':                ('',            False),
			#'qWorked':              ('worked',      False, lambda *x: compare(*x)),
			#'qStatus':              ('status',      False, lambda *x: compare(*x)),
			#'qBid':                 ('bid_days',    False, lambda *x: compare(*x)),
			#'qRemain':              ('remaining',   False, lambda *x: compare(*x)),
			#'qStep':                ('step',        False, lambda *x: fail_if_different(*x)),
			#'qAdjust':              ('days_adjust', False),
			#'qAssetName':           ('asset.code',  False, lambda *x: compare(*x)),
			#'qAssetType':           ('asset.type',  False, lambda *x: compare(*x)),
			#'inQS':                 ('',            False)
		"""
		for k, conf in COLUMN_MAPPING.items():
			mapping = {'omni_column': k, 'qshot_column': conf[0],
					   'import': conf[1], 'mapper': None, 'validator': None}
			if len(conf)==3:
				mapping['mapper'] = conf[2]
			if len(conf)==4:
				mapping['validator'] = conf[3]
			COLUMN_MAPPING[k] = mapping
			del k, conf, mapping
		return COLUMN_MAPPING

	def _read_csv(self):
		"""Extract each row in the csv to a dict"""
		with open(self._csv_path, 'rt') as f:
			reader = csv.reader(f, dialect='commatose')
			raw_rows = [row for row in reader]

		qshot_rows = []
		headers = raw_rows[0]
		omni_rows = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]

		for i, omni_row in enumerate(omni_rows[1:]):
			rowdata = {}#'_omniplan': omni_row}
			qshot_rows.append(rowdata)
			for omni_col, mapping in self._column_mapping.items():
				qshot_col = mapping['qshot_column']

				if qshot_col:
					if mapping['mapper']:
						value = mapping['mapper'](omni_row[omni_col])
					else:
						value = omni_row[omni_col]
					rowdata[qshot_col] = value
			omni_row['_line'] = rowdata['_line'] = i+1
		LOG.debug('Found %i rows in csv %s' % (len(qshot_rows), csv_path))
		#assert sorted([om['qID'] for om in omni_rows]) \
		#       == sorted(map(str, [qs['id'] for qs in qshot_rows]))
		return omni_rows, qshot_rows

	def _resolve_qshot_entities(self):
		task_ids = [x['id'] for x in self.qshot_rows]

		qs_tasks = api._fnd('Task', id=task_ids)
		# Fetch assets on tasks - need sequences/shots eventually
		qs_tasks.assets

		qs_tasks = dict((x.id, x) for x in qs_tasks)
		#qs_orphans = [x for x in qs_tasks.k eys() if x not in import_rows]
		return qs_tasks

	def sync_values(self, commit=True):
		print('--------------------------------------------------------------------------------------------')
		print('line                                     task  column         old       new (omniplan value)')
		qshot_mapping = dict((col['qshot_column'], col['omni_column'])
		                     for col in self._column_mapping.values() if col['import'])
		for row in self.qshot_rows:
			if row['id'] not in self.qshot_tasks:
				self.warnings.append("Can't find matching task in Qshot: %i/%s" % (row['id'], row['code']))
				print(self.warnings[-1])
				continue
			task = self.qshot_tasks[row['id']]
			#if task_id not in self.qshot_tasks:
			#	print('Missing task %i' task_i)
			for qs_col in qshot_mapping.keys():
				task_name = row['code']
				om_col   = qshot_mapping[qs_col]
				om_value = row[qs_col]
				qs_value = task[qs_col]

				if qs_col=='usernames':
					self._set_users(qs_col, row, task)
				else:
					om_value = row[qs_col]
					qs_value = task[qs_col]
					if self._is_different(om_value, qs_value):
						self._changes.setdefault(task.id, {})
						self._changes[task.id][qs_col] = om_value
						args=locals().copy(); del args['self']; self._print_line(**args)
						#task.setattr(qs_col, om_value)

		if self._changes:
			print('Updating %i tasks in Qshot' % len(self._changes))
			self.update_qshot()
		else:
			msg = 'No changes to save'
			print(msg); LOG.info(msg)
		return self._changes

	def _is_different(self, om_value, qs_value):
		if ((qs_value in (None, '') and  om_value in (0, 0.0, ''))
		    or (qs_value is None and om_value == 0)):
			return False
		else:
			return unicode(om_value).lower() != unicode(qs_value).lower()

	def _set_users(self, qs_col, row, task):
		om_value = row[qs_col].lower()
		qs_value = task[qs_col].lower()
		if om_value == qs_value:
			return
		elif om_value=='stig':
			# Let's hope we never employ anyone named Stig,
			# then his hours won't be tracked!
			return
		elif om_value == '':
			self._changes.setdefault(task.id, {})
			self._changes[task.id]['users'] = []
			#self._changes[task.id]['usernames'] = ''
			args=locals().copy(); del args['self']; self._print_line(**args)
		else:
			try:
				user = api.resolve_user(om_value, self._users)
			except Exception as err:
				print(repr(err))
				self.errors.append(repr(err))
			else:
				if om_value=='simon' and qs_value=='simon.d':
					return
				self._changes.setdefault(task.id, {})
				self._changes[task.id]['users'] = [user]
				#self._changes[task.id]['usernames'] = [user.shortname]
				args=locals().copy(); del args['self']; self._print_line(**args)
				sum

	def _print_line(self, **kwargs):
		for k in ('om_value', 'qs_value'):
			if kwargs[k] == '':
				kwargs[k] = '<none>'
		print('{row[_line]:4} {task[code]:>40}  {qs_col:<10} {qs_value:>11} / {om_value}'.format(**kwargs))


	def update_qshot(self):
		user_changes = {}
		for task_id, changes in self._changes.items():
			task = self.qshot_tasks[task_id]
			for k, v in changes.items():
				if k=='users':
					user_changes[task_id] = v
				else:
					task.setattr(k, v)
		m.commit()

		if user_changes:
			# Setting relations isn't supported in Qshot 3.0 - only in 3.1/3.5 alpha
			# So we need to do it separately with SqlAlchemy
			#user_ids = set([tsk[0]['id'] for tsk in user_changes.values() if x])
			user_changes_ids = list(user_changes)
			db_tasks = m.Task.find(m.Task.id.in_(user_changes_ids),
			                       precommit=qshot.constants.precommit_false)
			db_tasks = dict((tsk.id, tsk) for tsk in db_tasks)
			#db_users = m.User.find(m.User.id.in_(user_ids))
			#db_users = dict((usr.id, usr) for usr in db_users)
			for task_id, change in user_changes.items():
				db_task = db_tasks[task_id]
				db_task.users = change
			m.commit()

##def import_bid(projectname, csv_path='', filter_function=None):
##	tm = time.time()
##	import_rows, qs_tasks = _resolve_all(projectname, csv_path)
##	##missing_entities, missing_tasks = find_missing(import_rows, qs_tasks)
##	print('Updating tasks...')
##	for key in sorted(import_rows.keys()):
##		if key in qs_tasks:
##			row = import_rows[key]
##			qs_task = qs_tasks[key]
##			if filter_function and not filter_function(qs_task, row):
##				continue
##			for col in ['bid_days','worked', 'remaining']:
##				if col in row:
##					if qs_task[col] != row[col] and row[col] is not qshot.NULL:
##						msg = ('%s: %s = %s > %s' % (key, col, qs_task[col], row[col]))
##						print(msg); LOG.info(msg)
##						qs_task.setattr(col, row[col])
##	msg = ('Imported ({} tasks) in {:.2f}s from {}'
##	       .format(len(qs_task._UPDATES), time.time()-tm, os.path.basename(csv_path)))
##	print(msg); LOG.notice(msg)
##	qs_task.commit()


def hours_to_days(value, hours_per_day=HOURS_PER_DAY):
	if value in (None, ''):
		return 0
	else:
		return float(value.replace(',', '.')) / hours_per_day



if __name__=='__main__':
	#loggers.addStdoutHandler()
	#loggers.setLevel(loggers.DEBUG)

	try:
		projectname = sys.argv[1]
		csv_path = sys.argv[2]
	except:
		raw_input('Error: Call script with python import_bid_csv.py <projectname> <csv_path>')
		sys.exit(1)
	if not os.path.exists(csv_path):
		raw_input('cannot find file %s' % csv_path)

	##from qshot import Path
	##logfile = Path(csv_path.lower().replace('.csv','.LOG')).append_date(now=True)
	##loggers.addFileHandler(LOG, logfile, format_template='%(message)s')

	#create_missing_entities('Asset', projectname, csv_path)
	importer = TaskImporter(csv_path, hours_per_day=10)
	#import_bid(projectname, csv_path)
	raw_input('Done')