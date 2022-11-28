# -*- coding: utf-8 -*-
from __future__ import print_function
import sys, time
import datetime as dt
try:
	import pymysql
except ImportError:
	sys.path.append(r'S:\pipeline\qscripts\vendor\python') # fuckit
	import pymysql
from qshot.apps.qclock_old.sync_hours_helpers\
     import _log1, _log2, _log3, _log_error, _log_warn, _log_sql_message

PY3 = sys.version_info.major==3
CURSOR = None
CONNECTION = None
TEST_DATABASE = False
if TEST_DATABASE:
	print('FILEMAKER TEST_DATABASE')



# Shows all qa_hours, with names merged in from qa_employees_safe and qa_activities
FM_HOURS_QUERY = """
SELECT empl.shortname  AS `employee.name`,
       empl.firstname  AS `employee.firstname`,
       empl.middlename AS `employee.middlename`,
       empl.lastname   AS `employee.lastname`,
       empl.shortname  AS `employee.shortname`,
       empl.nickname   AS `employee.nickname`,
       empl.id         AS `employee.id`,
       ac.id    AS `activity.id`,
       ac.Name  AS `activity.name`,
       ac.label AS `activity.label`,
       ac.number AS `activity.number`,
       ac.ended_task AS `activity.ended_task`,
       ac.category_label AS `activity.category_label`,
       ac.qs_entity_type AS `activity.qs_entity_type`,
       ac.qs_asset_type AS `activity.qs_asset_type`,
       ac.qs_step AS `activity.qs_step`,
       hr.*
FROM `qa_hours` AS hr
    LEFT JOIN `qa_employees_safe` AS empl ON  empl.id = hr.sheet_employee_id
    LEFT JOIN `qa_activities`     AS ac   ON  ac.id = hr.sheet_activity_id
""".strip().strip()

# Get all activities with project name from qa_projects
QA_ACTIVITIES_QUERY = """
SELECT prj.name AS fm_projectname, ac.*
FROM `qa_activities` AS ac
LEFT JOIN `qa_projects` AS prj
ON ac.project_id = prj.id
""".strip()
"""
class Credentials(object):
	@classmethod
	def qshot_test(cls):
		from qshot.sql.database import DATABASE_SETTINGS
		ip = DATABASE_SETTINGS['hostname']
		user = DATABASE_SETTINGS['user']
		pw = DATABASE_SETTINGS['password']
		db = DATABASE_SETTINGS['db_name']
		return [ip, user, pw, db]

	@classmethod
	def fm(cls):
		if TEST_DATABASE:
			raise RuntimeError('use TEST_DATABASE')
		ip = "mysql.kvart.no"
		user = "qa_filemaker_jo"
		pw = "j0k3RKhy10eEvpfinTE4rqsL"
		db = "qa_filemaker"
		return [ip, user, pw, db]

	@classmethod
	def fm_test(cls, force=False):
		if not TEST_DATABASE and not force:
			raise RuntimeError('not use TEST_DATABASE')
		ip = "mysql.kvart.no"
		user = "qa_filemaker_jo"
		pw = "j0k3RKhy10eEvpfinTE4rqsL"
		db = 'qa_filemaker_dev'
		return [ip, user, pw, db]

	@classmethod
	def default(cls):
		if PY3:
			return {
				'host': 'mysql.kvart.no',
				'user': 'qa_filemaker_jo',
				'password': 'j0k3RKhy10eEvpfinTE4rqsL',
				'database': 'qa_filemaker'
			}
		if TEST_DATABASE:
			return cls.fm_test()
		else:
			return cls.fm()
"""
def connect_fm(**args):
	# fuck
	from qshot.apps.qclock.api import filemaker
	return filemaker.connect_fm(**args)
"""
	tm = time.time()
	global CURSOR, CONNECTION
	if PY3:
		CONNECTION = pymysql.connect(cursorclass=pymysql.cursors.DictCursor,
									 charset="utf8",
									 **Credentials.default())
	else:
		CONNECTION = pymysql.connect(cursorclass=pymysql.cursors.DictCursor,
									 charset="utf8",
									 *Credentials.default())

	CURSOR = CONNECTION.cursor()
	tm = time.time()-tm
	if tm > 0.09:
		_log_sql_message('FM: Connected in {:.2f} seconds'.format(time.time()-tm))
	return CONNECTION
"""
def reconnect_fm():
	return connect_fm()


def execute_fm_query(querystr, commit=False, use_default_connection=True,
					 use_test_db=False, quiet=False, query_name=''):
	# fuck
	args = locals().copy()
	from qshot.apps.qclock.api import filemaker
	return filemaker.execute_fm_query(**args)
"""
	tm = time.time()
	if use_test_db:
		tm = time.time()
		connection = pymysql.connect(cursorclass=MySQLdb.cursors.DictCursor,
									 charset="utf8",
									 *Credentials.fm_test(True))

		cursor = connection.cursor()
		close = True
		_log2('FM: Connected to test db in {:.2f} seconds'.format(time.time()-tm))
	elif use_default_connection:
		if not CURSOR:
			connect_fm()
		cursor = CURSOR
		connection = CONNECTION
		close = False
	else:
		connection = connect_fm()
		cursor = connection.cursor()
		close = True

	if querystr=='SELECT * FROM qa_employees_safe WHERE id=None':
		raise Exception("User does not exist in Qore, or user's Filemaker id has not been set in Qshot")

	try:
		cursor.execute(querystr)
	except:
		# possibly failed because of disconnect. So make one more attempt
		connect_fm()
		cursor = CURSOR
		connection = CONNECTION
		try:
			cursor.execute(querystr)
		except Exception as err:
			raise Exception('Query error: `%s` - %s' % (querystr, repr(err)))
	result = cursor.fetchall()

	tm = time.time()-tm
	if not quiet:
		queryclean = ' '.join([x.strip() for x in querystr.split('\n')])
		if querystr.lower().startswith('select'):
			resultstr = ''
			if len(result)==1:
				for col in ('code', 'firstname', 'Name', 'id'):
					if col in result[0]: # hack
						resultstr = result[0][col]
						break
			if resultstr:
				resultstr = ' (%s) ' % resultstr
			try:
				_log_sql_message(u'    fm query: {query_name}'
					             u' - Found {count} row{s}{resultstr}'
					             u' in {tm:.2f} sec - "{queryclean}"'
					             .format(count = len(result),
					                     s='' if len(result)==1 else '',
					                     **locals()))
			except:
				_log_sql_message(u'    fm query: {query_name}'
					             u' - Found {count} in {tm:.2f} sec'
					             .format(count = len(result),
					                     s='' if len(result)==1 else '',
					                     **locals()))

		else:
			_log_sql_message(u'    fm query: {query_name} - Executed in {tm:.2f} seconds - "{queryclean}"'
							 .format(**locals()))

	if commit:
		connection.commit()

	if close:
		connection.close()
	return result
"""