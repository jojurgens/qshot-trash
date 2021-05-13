# -*- coding: utf-8 -*-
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
import MySQLdb
import MySQLdb.cursors

import qshot
from qshot import api, loggers
import settings

# ------------------------------------------------------------------------------

# loggers

_LOG = loggers.getLogger('qshot.sync_hours')
_LOG.setLevel(1)
loggers.addSocketHandler()
loggers.addStdoutHandler(_LOG, '%(lineno)3s: %(message)s  #  %(funcName)s - ')

LOGLEVEL = loggers.NAG

def log1(msg):
	if LOGLEVEL <= loggers.INFO:
		_LOG._log(loggers.INFO, msg, None)
def log2(msg):
	if LOGLEVEL <= loggers.DEBUG:
		_LOG._log(loggers.DEBUG, '    '+msg, None)
def log3(msg):
	if LOGLEVEL <= loggers.NAG:
		_LOG._log(loggers.NAG, '        '+msg, None)
def log_error(msg):
	if LOGLEVEL <= loggers.ERROR:
		_LOG._log(loggers.ERROR, 'ERROR: '+msg, None)

# ------------------------------------------------------------------------------

# globals

CURSOR = None
TEST = False
ASSERTS = True

TEST_DATABASE = False
DRY_RUN = False

#TODAY = datetime.now().date()
TODAY = datetime(2021, 5, 11).date()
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

		self._all_hours = [x['hours'] or 0 for x in self.taskworks]
		self.hours = sum(self._all_hours)
		self.comments = []
		for tw in taskworks:
			tw['hours'] = tw['hours'] or 0
			if tw['comment']:
				self.comments.append('{code}: {hours:.1f}h - {comment}'.format(**tw))
			else:
				self.comments.append('{code}: {hours:.1f}h'.format(**tw))

		log1(self.__repr__())

		if not lazy:
			self._get_fm_stuff()

	def _get_fm_stuff(self):
		self.fm_activity    = self.get_fm_activity()
		if self.errors:
			return
		self.fm_hours       = self.get_fm_hours_row()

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

	def get_fm_activity(self):
		"""
		While Qshot tasks have steps that are just a text string, FM has
		corresponding activites on a per project basis. For assets, these are
		grouped by asset tyoe, so that we have separate activiities for char:model,
		char:rig, and so on. So we need to match on just step for sequences -
		and asset type + step for assets"""

		query = SELECT_FM_ACTIVITY.format(**self.__dict__)
		result = execute_fm_query(query)
		logmsg =  'for project/step/type {fm_project_id}/{step}{_asset_types}'.format(**self.__dict__)
		if not result:
			log3('Found no fm activity %s. Once more, with feeling...' % logmsg)
			query2 = SELECT_FM_ACTIVITY.format(_asset_types='prop',
											   step=self.step,
											   fm_project_id=self.fm_project_id)
			result = execute_fm_query(query2)
##			print(query)
##			cursor.execute(query)
##
##		self.fm_activity = activities[0]
		if len(result) > 1:
			self.errors.append('Found more than one matching activity %s' % logmsg)
			log_error(self.errors[-1])
			return
		if not result:
			self.errors.append('Found no matching activity %s' % logmsg)
			log_error(self.errors[-1])
			return

		log2('Found fm activity %s %s' % (result[0]['Name'], logmsg))
		return result[0]

	def get_fm_hours_row(self):
		"""Get the qa_hours row that corresponds to current project/step/user/day"""
		query = SELECT_FM_HOURS.format(year=self.date.year,
									   month=self.date.month, **self.__dict__)
		result = execute_fm_query(query, 'get_fm_hours_row')
		if result:
			assert len(result)==1
			return result[0]

	def create_hour_entry(self):
		params = [
		    ('sheet_year',         self.date.year),
		    ('sheet_month',        self.date.month),
		    ('sheet_activity ID',  self.fm_activity['id']),
		    ('sheet_employee ID',  self.fm_user_id),
		    ('activity name',      self.fm_activity['Name']),
		    ('project name',       "self.fm_aproject['Name']"),
		    ('activity_type',      1),
		    ('billable',           0),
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
				values.append('Activities must be created in Qore first')

	def update_fm_hours_row(self):
		fm_hours = self.fm_hours or self.get_fm_hours_row()
		if not fm_hours:
			fm_hours = self.create_hour_entry()

		statement = FM_HOURS_UPDATE.format(day=self.date.day,
										   hours=self.hours,
										   comment='; '.join(self.comments),
										   fm_hours_id=self.fm_hours['id'])
		print(statement)


def _key(tw):
	return tuple([typ(tw[k]) for typ, k in ((int, 'project_id'),
											(int, 'user_id'),
											(str, 'Asset.type'),
											(str, 'step'),
											(str, 'date'))])

def get_taskworks(date=None):
	if not date:
		date = TODAY_STR
	taskworks = api.execute_query(SELECT_QS_HOURS.format(date=TODAY_STR))

	data = {}
	for tw in taskworks:
		if tw['Asset.id']:
			key = _key(tw)
		data.setdefault(key, [])
		data[key].append(tw)
	return data

def connect_fm():
	connection = MySQLdb.connect(cursorclass=MySQLdb.cursors.DictCursor,
	                             *settings.Credentials.fm())
	return connection

def execute_fm_query(querystr, what=''):
	if CURSOR:
		cursor = CURSOR
		close = False
	else:
		connection = connect_fm()
		cursor = connection.cursor()
		close = True

	cursor.execute(querystr)
	result = cursor.fetchall()
	#if what:
	#	log2('%s - Found %i rows - %s' % (what, len(result), querystr))
	#else:
	#	log2('Found %i rows with query: %s' % (len(result), querystr))
	log3('Found %i rows in FileMaker with query "%s"' % (len(result), querystr))
	if close:
		connection.close()
	return result


if __name__=="__main__":
	connection = connect_fm()
	CURSOR = connection.cursor()

	qs_taskworks = get_taskworks()
	objects = []
	for key in sorted(viewkeys(qs_taskworks)):
		print('')
		objects.append(HourEntry(qs_taskworks[key]))

##		HourEntry(taskworks)
##	objects = map(HourEntry, qs_taskworks.values())
	ac = [ac for ac in objects if ac.key==(1008, 15, 'Prop', 'rig', '2021-05-11')][0]

	ac.update_fm_hours_row()

	connection.close()