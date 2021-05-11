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

TEST = True
ASSERTS = True


# Verbosity 1: Print when creating/updating users
#           2: Print ignored/invalid entries
#           3: Print entries with no changes
VERBOSITY = 1
TEST_DATABASE = True
DRY_RUN = False

TODAY = datetime.now().date()
TODAY_STR = TODAY.strftime('%Y-%m-d')



class SQLCredentials:
	if TEST_DATABASE:
		from qshot.sql.database import DATABASE_SETTINGS
		ip = DATABASE_SETTINGS['mysql_hostname']
		user = DATABASE_SETTINGS['mysql_user']
		pw = DATABASE_SETTINGS['mysql_password']
		db = 'qshot4_dev'
	else:
		ip = "10.40.10.1"
		user = "qa_filemaker_jo"
		pw = "j0k3RKhy10eEvpfinTE4rqsL"
		db = "qa_filemaker"
	args = (ip, user, pw, db)

TASKWORK_QUERY = """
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

FM_HOUR_UPDATE = ("UPDATE `qa_hours` SET `sheet_day {day:02}` = {hours},"
				  " `sheet_day {day:02} text` = '{comment}'"
				  " WHERE `id` = '{fm_hours_id}'")

if TEST:
	from sync_hours_testdata import FM, QS
else:
	import MySQLdb
	import MySQLdb.cursors

	import qshot
	from qshot import api

	#m.TaskWork.find_one(m.TaskWork.id==39321)
	#from decimal import Decimal
	#connection = MySQLdb.connect(cursorclass=MySQLdb.cursors.DictCursor, *SQLCredentials.args)
	#cursor = connection.cursor()
	#cursor.execute("SELECT * from qa_hours WHERE id=175")
	#projects = cursor.fetchall()

	#tw = m.TaskWork.find_one(m.TaskWork.date=='2021-05-11')
	tw = api.execute_query(TASKWORK_QUERY.format(date=TODAY_STR))


"""


	def fm_query(self, text):
		pass

	def qs_query(self, text):
		pass

	def fm_user(self):
		# SELECT id, fm, code FROM USER WHERE shortname='jo' # 375
		return 375 # jo

	def fm_project(self):
		# SELECT id, fm, code from Project WHERE id=1008 # 135
		return 135
"""

class ActivityEntry(object):
	""" ::
	  SELECT id,fm,CODE FROM Project WHERE id=1008 # 138
	  SELECT id,fm,CODE FROM USER WHERE shortname='jo' # 375

	  SELECT id, project_id, `Name`, `type`, `step` FROM `qa_activities` WHERE project_id=138 AND step='rig' AND `type`='prop' # 595

	  SELECT `id`,`activity name`,`project name`,`project_id`,`sheet_activity ID`,`sheet_employee ID`, `sheet_year`,`sheet_month`,`sheet_day 11`,`sheet_day 11 text`
	   FROM qa_hours WHERE project_id=138 AND `sheet_employee ID`=375 AND `sheet_activity ID`=595 AND `sheet_year`=2021 AND `sheet_month`=5 # 175
	"""
	def __init__(self, taskworks):
		self.taskworks = taskworks
		for k in ('project_id', 'user_id', 'Asset.type', 'step', 'date'):
			value = self._get_value_from_all(k)
			setattr(self, k, value)

		self.key = _key(taskworks[0])


		self.hours = sum([x['hours'] or 0 for x in self.taskworks])
		self.comments = []
		for tw in taskworks:
			#hour_str = _format_hour(tw['hours'])
			tw['hours'] = tw['hours'] or 0

			if tw['comment']:
				self.comments.append('{code}: {hours:.1f}h - {comment}'.format(**tw))
			else:
				self.comments.append('{code}: {hours:.1f}h'.format(**tw))

	def __repr__(self):
		return "<%s %s at %s>" % (self.__class__.__name__,
								  self.key, hex(int(id(self))))


	def update_fm_statement(self):
		fm_row = self.fm_hours_row()
		statement = FM_HOUR_UPDATE.format(day=self.date.day,
										  hours=self.hours,
										  comment='; '.join(self.comments),
										  fm_hours_id=fm_row['id'])
		print(statement)

	def _get_value_from_all(self, k):
		values = set([tw[k] for tw in self.taskworks])
		if len(values) > 1:
			raise Exception('Found more than value for key %s in %i entries'
							% (key, len(self.taskworks)))
		return list(values)[0]

	def _assert_user():
		pass

	def fm_hours_row(self):
		# SELECT id, project_id, `Name`, `type`, `step` FROM `qa_activities`
		# WHERE project_id=138 AND step='rig' AND `type`='prop' # 595
		return FM

	#def fm_hours(self):
	#	# SELECT `id`,`activity name`,`project name`,`project_id`,`sheet_activity ID`,`sheet_employee ID`, `sheet_year`,`sheet_month`,`sheet_day 11`,`sheet_day 11 text`
	#	# FROM qa_hours WHERE project_id=138 AND `sheet_employee ID`=375
	#	#   AND `sheet_activity ID`=595 AND `sheet_year`=2021 AND `sheet_month`=5 # 175
	#	return 175

	def add_activity(self):
		# INSERT INTO `qshot4_dev`.`qa_hours`
		#       (`sheet_month`, `sheet_activity ID`, `sheet_employee ID`, `sheet_year`, `activity name`, `project name`, `activity_type`, `billable`, `project_id`)
		#VALUES ('5',           '595',               '375',               '2021',        'PROP: RIG',    'Kardemommeby', '1',              '0',        '138');
		# UPDATE `qshot4_dev`.`qa_hours` SET `created` = '2021-05-11 13:47:12' WHERE `id` = '176';
		raise NotImplemented('Activities must be created in Qore first')

	def create_hour_entry(self):
		# UPDATE `qa_hours` SET `sheet_day 11` = '0.1' , `sheet_day 11 text` = 'jo tester dritten' WHERE `id` = '175';
		statement = "UPDATE `qa_hours` SET `sheet_day {day:02}` = {hours} , `sheet_day {day:02} text` = '{comment}' WHERE `id` = '{hour_id}'"

def _key(tw):
	return tuple([typ(tw[k]) for typ, k in ((int, 'project_id'),
											(int, 'user_id'),
											(str, 'Asset.type'),
											(str, 'step'),
											(str, 'date'))])

def get_taskhours(user_id, date=None):
	if not date:
		date = TODAY
	taskhours = api.find('TaskWork', user_id=user_id, date=date)
	return taskhours

def sort_hours(taskworks):
	data = {}
	for tw in taskworks:
		if tw['Asset.id']:
			key = _key(tw)
		data.setdefault(key, [])
		data[key].append(tw)
	return data

if __name__=="__main__":
	sorted_entries = sort_hours(QS)
	shitbangs = map(ActivityEntry, sorted_entries.values())
	ac = [ac for ac in shitbangs if ac.key==(1008, 15, 'Prop', 'rig', '2021-05-11')][0]

	isinstance(ac, ActivityEntry)
	print(ac)
	ac.update_fm_statement()
	ac