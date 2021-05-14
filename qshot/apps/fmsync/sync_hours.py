# -*- coding: utf-8 -*-

##from sync_hours_helpers import *
##from sync_hours_helpers import _log1, _log2, _log3, _log_error, _log_warn

from __future__ import print_function, absolute_import
import os, sys
from datetime import datetime, date
import decimal


if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	del _here, _x, _imp

from qsix import *
import qshot
from qshot import api, loggers

# ------------------------------------------------------------------------------

# loggers

_LOG = loggers.getLogger('qshot.sync_hours')
_LOG.setLevel(loggers.DEBUG)
loggers.addSocketHandler()
loggers.addStdoutHandler(_LOG, '%(levelname)5s %(lineno)3s: %(message)s  #  %(funcName)s - ')

LOGLEVEL = loggers.DEBUG

def _log1(msg):
	if LOGLEVEL <= loggers.INFO:
		_LOG._log(loggers.INFO, msg, None)
def _log2(msg):
	if LOGLEVEL <= loggers.DEBUG:
		_LOG._log(loggers.DEBUG, '    '+msg, None)
def _log3(msg):
	if LOGLEVEL <= loggers.NAG:
		_LOG._log(loggers.NAG, '        '+msg, None)
def _log_error(msg):
	if LOGLEVEL <= loggers.ERROR:
		_LOG._log(loggers.ERROR, 'ERROR: '+msg, None)
def _log_warn(msg):
	if LOGLEVEL <= loggers.ERROR:
		_LOG._log(loggers.ERROR, 'WARN: '+msg, None)

# ------------------------------------------------------------------------------

# globals

##CURSOR = None
TEST = False
ASSERTS = True

TEST_DATABASE = False
DRY_RUN = False

#TODAY = datetime.now().date()
TODAY = datetime(2021, 5, 14).date()
TODAY_STR = TODAY.strftime('%Y-%m-%d')

# ------------------------------------------------------------------------------

# SQL query strings

SELECT_QS_HOURS = """
SELECT TaskWork.code, TaskWork.name, TaskWork.date, TaskWork.id,
    TaskWork.task_id, Task.id as id_task, TaskWork.step, Task.step as step_task,
    TaskWork.hours, TaskWork.comment,
	TaskWork.user_id, User.shortname AS 'User.shortname', User.fm AS 'User.fm',
	TaskWork.project_id, Project.code AS 'Project.code', Project.fm AS 'Project.fm',
	Task.id AS 'Task.id', Task.code AS 'Task.code', Task.step AS 'Task.step',
	Asset.id AS 'Asset.id', Asset.code AS 'Asset.code', Asset.type AS 'Asset.type',
	Sequence.id AS 'Sequence.id', Sequence.code AS 'Sequence.code'
FROM TaskWork
	LEFT OUTER JOIN Project  ON TaskWork.project_id = Project.id
	LEFT OUTER JOIN `User`   ON TaskWork.user_id = `User`.id
	LEFT OUTER JOIN Task     ON TaskWork.task_id = Task.id
	LEFT OUTER JOIN Sequence ON Sequence.id = Task.sequence_id
	LEFT OUTER JOIN Asset    ON Asset.id = Task.asset_id
WHERE TaskWork.retired = FALSE
	AND TaskWork.date = '{date}'
	ORDER BY TaskWork.code DESC"""

SELECT_FM_ACTIVITY = ("SELECT id, project_id, Name, type, step"
					  " FROM qa_activities"
					  " WHERE project_id={fm_project_id}"
					  "  AND step = '{step}'"
					  "  AND type LIKE '%{_asset_types}%'")

SELECT_FM_HOURS = ("SELECT * from qa_hours"
				   " WHERE project_id={fm_project_id}"
				   " AND `sheet_activity ID`={fm_activity[id]}"
				   " AND sheet_year={year} AND sheet_month={month}")

FM_HOURS_UPDATE = ("UPDATE `qa_hours` SET `sheet_day {day:02}` = {hours},"
				   " `sheet_day {day:02} text` = '{comment}'"
				   " WHERE `id` = {fm_hours_id}")

# ------------------------------------------------------------------------------

# and now, the fun stuff...



from filemaker import execute_fm_query, connect_fm

class ShitShakerSync(object):
	def __init__(self, user_id, date):
		self.qs_hours = get_taskworks()
		self.fm_hours = []
		for key in sorted(viewkeys(self.qs_hours)):
			print('')
			ho = HourEntry(self.qs_hours[key])
			self.fm_hours.append(ho)

	def report(self):
		from qshot.lib.prettytable import PrettyTable
		ac = self.fm_hours[0]

		headers = ['status', 'project', 'user', 'activity', 'step', 'asstype', 'hours', 'errors']
		table = PrettyTable(headers)
		#table.sortby = 'time'
		#table.reversesort = True
		for k in headers:
			table.align[k] = 'l'
		table.align['hours'] = 'r'

		for ho in self.fm_hours:
			isinstance(ho, HourEntry)
			rowdata = [ho.status(), ho.fm_project_id, ho.fm_user_id]
			if ho.fm_activity:
				rowdata.extend(['%s (%i)' % (ho.fm_activity['Name'],
											 ho.fm_activity['id']),
				                ho.fm_activity['step'],
				                ho.fm_activity['type']])
			else:
				rowdata.extend(['','',''])
			rowdata.append(ho.hours)
			rowdata.append('\n'.join(ho.errors))
			table.add_row(rowdata)
		return table

	def sync(self):
		print('\nSyncing shit')
		for ho in self.fm_hours:
			ho.sync()


class HourEntry(object):
	"""
	Translate multiple hour entries referring to a project/step/user/day in QShot,
	to a day entry in the corresponding Filemaker row
	row"""
	def __init__(self, taskworks, lazy=False):
		self.taskworks = taskworks
		self.errors = []
		self.key = _key(taskworks[0])

		self._project_id_qs = self._get_value_from_all('project_id')
		self.fm_project_id  = self._get_value_from_all('Project.fm')
		self._user_id_qs    = self._get_value_from_all('user_id')
		self.fm_user_id     = self._get_value_from_all('User.fm')
		self._asset_types   = self._get_value_from_all('Asset.type')
		self.step           = self._get_value_from_all('Task.step')
		self.date           = self._get_value_from_all('date')

		##if FM_REFACTOR:
		##	from filemaker_reactor import FileMaker
		##	self.fm = FileMaker(fm_project_id=self.fm_project_id,
		##						fm_user_id=self.fm_user_id,
		##						_asset_types=self._asset_types,
		##						step=self.step, date=self.date)
		##	print('{self[_project_id_qs]}, {fm[fm_project_id]}'.format(self=self, fm=self.fm))

		self._all_hours = [x['hours'] or 0 for x in self.taskworks]
		self.hours = sum(self._all_hours)
		self.comments = []
		for tw in taskworks:
			tw['hours'] = tw['hours'] or 0
			if tw['comment']:
				self.comments.append('{code}: {hours:.1f}h - {comment}'.format(**tw))
			else:
				self.comments.append('{code}: {hours:.1f}h'.format(**tw))

		_log1(self.__repr__())

		if not lazy:
			self._get_fm_stuff()
			##if FM_REFACTOR:
			##	self.fm._get_fm_stuff()
			##	self

	def __getitem__(self, key):
		return self.__dict__[key]

	def _get_fm_stuff(self):
		self.fm_project = self.get_fm_project()
		if not self.fm_project:
			self.errors.append('Found no project in FileMaker')
			return

		self.fm_activity = self.get_fm_activity()
		if self.errors:
			#self.fm_hours = None
			return

		self.fm_hours = self.get_fm_hours_row()

	def __repr__(self):
		return "<%s %s at %s>" % (self.__class__.__name__,
								  self.key, hex(int(id(self))))

	def _get_value_from_all(self, k):
		"""Assert that certain columns have the same value in each TaskHour entry"""
		values = set([tw[k] for tw in self.taskworks])
		if len(values) > 1:
			raise Exception('Found more than value for key %s in %i entries'
							% (key, len(self.taskworks)))
		return list(values)[0]

	def get_fm_project(self):
		query = 'SELECT * FROM qa_projects WHERE id=%s' % self.fm_project_id
		project = execute_fm_query(query)
		if project:
			return project[0]

	def get_fm_activity(self):
		"""
		While Qshot tasks have steps that are just a text string, FM has
		corresponding activites on a per project basis. For assets, these are
		grouped by asset tyoe, so that we have separate activiities for char:model,
		char:rig, and so on. So we need to match on just step for sequences -
		and asset type + step for assets"""
		query = SELECT_FM_ACTIVITY.format(**self.__dict__)
		result = execute_fm_query(query)
		logmsg =  'for {fm_project[name]}/{step}/{_asset_types}'.format(**self.__dict__)
		if not result:
			if self._asset_types in ('char', 'set', 'prop'):
				self.errors.append('Found no fm activity for type/step %s/%s'
								   % (self._asset_types, self.step))
				_log2(self.errors[-1])
				return
			else:
				_log3('Found no fm activity %s. Trying again with asset type prop instead' % logmsg)
				query2 = SELECT_FM_ACTIVITY.format(_asset_types='prop',
												   step=self.step,
												   fm_project_id=self.fm_project_id)
				result = execute_fm_query(query2)

		if len(result) > 1:
			self.errors.append('Found more than one matching activity %s' % logmsg)
			_log_error(self.errors[-1])
			return
		if not result:
			self.errors.append('Found no matching activity %s' % logmsg)
			_log_error(self.errors[-1])
			return

		_log2('Found fm activity %s %s' % (result[0]['Name'], logmsg))
		return result[0]

	def get_fm_hours_row(self):
		"""Get the qa_hours row that corresponds to current project/step/user/day"""
		if self.errors:
			self.errors.append('Unable to get fm hours row')
			_log1(self.errors[-1])
			return

		query = SELECT_FM_HOURS.format(year=self.date.year,
									   month=self.date.month, **self.__dict__)
		result = execute_fm_query(query, 'get_fm_hours_row')
		if result:
			assert len(result)==1
			return result[0]

	def insert_hour_row(self):
		params = [
		    ('sheet_year',         self.date.year),
		    ('sheet_month',        self.date.month),
		    ('sheet_activity ID',  self.fm_activity['id']),
		    ('sheet_employee ID',  self.fm_user_id),
		    ('activity name',      self.fm_activity['Name']),
		    ('project name',       self.fm_project['name']),
		    ('activity_type',      1),
		    ('billable',           1),
		    ('project_id',         self.fm_project_id)
		    ]

		columns = ['`%s`' % x[0] for x in params]
		values = []
		for col, val in params:
			if isinstance(val, basestring):
				values.append("'%s'" % val)
			elif val is None:
				values.append('NULL')
			else:
				values.append(str(val))
		_log2('Insert fm hour row')
		statement = ('INSERT INTO qa_hours\n(%s)\nVALUES (%s)'
					 % (', '.join(columns),  ', '.join(values)))
		execute_fm_query(statement, commit=True)
		"""
		INSERT INTO `qshot4_dev`.`qa_hours`
		(`sheet_month`, `sheet_activity ID`, `sheet_employee ID`, `sheet_year`, `sheet_day 1`, `sheet_day 1 text`, `activity name`, `project name`, `sheet_Sum`, `activity_type`, `billable`, `project_id`) VALUES
		('5',           '666',                '666',               '2021',      '666',         '666',              '666',            '666',          '666',       '1',             '1',        '666');

		"""
		self.fm_hours = self.get_fm_hours_row()
		_log1('Inserted row %i' % self.fm_hours['id'])

	def sync(self):
		if self.status == 'nochange':
			_log2('No changes on %s' % self) # also gotta check comment!
			return

		if self.errors:
			self.errors.append('Unable to sync QShot entry to FM: %s' % self)
			_log_warn(self.errors[-1])
			self.result = 'abort'
			return

		_log3('Sync %s' % self)
		fm_hours = self.fm_hours or self.get_fm_hours_row()
		if not fm_hours:
			# Found no matching hours entry in qa_hours table. Create the row
			fm_hours = self.insert_hour_row()

		diff = self.diff()
		if diff['hours']['change']:
			_log1('Change hours from {hours[fm]} to {hours[qs]}'
				  .format(**self.diff()))

			statement = FM_HOURS_UPDATE.format(day=self.date.day,
											   hours=self.hours,
											   comment='; '.join(self.comments),
											   fm_hours_id=self.fm_hours['id'])
			execute_fm_query(statement, commit=True)
		else:
			_log2('No change')

	def diff(self):
		day_hour_column = 'sheet_day %i' % self.date.day
		fm = self.fm_hours[day_hour_column]
		qs = self.hours
		diff = {
			'hours': {
				'qs': self.hours,
				'fm': self.fm_hours[day_hour_column],
		}}
		if diff['hours']['qs'] in (None, 0) and diff['hours']['fm'] in (None, 0):
			diff['hours']['change'] = False
		else:
			diff['hours']['change'] = float(diff['hours']['qs']) != float(diff['hours']['fm'])
		return diff

	def status(self):
		if self.errors:
			return 'error'
		elif self.fm_hours:
			diff = self.diff()
			if diff['hours']['change']:
				# also gotta check comment!
				return 'update'
			else:
				return 'nochange'
		else:
			return 'insert'

def _key(tw):
	return tuple([typ(tw[k]) for typ, k in ((int, 'project_id'),
											(int, 'user_id'),
											(str, 'Asset.type'),
											(str, 'step'),
											(str, 'date'))])

def get_taskworks(date=None):
	if not date:
		date = TODAY_STR
	query = SELECT_QS_HOURS.format(date=TODAY_STR)
	taskworks = api.execute_query(SELECT_QS_HOURS.format(date=TODAY_STR))

	data = {}
	for tw in taskworks:
		if tw['Asset.id']:
			key = _key(tw)
			data.setdefault(key, [])
			data[key].append(tw)
	return data


if __name__=="__main__":
	connection = connect_fm()

	syncer = ShitShakerSync(qshot.LoggedInUser.id, TODAY)
	report = syncer.report()
	print(report)
	syncer.sync()

	connection.close()