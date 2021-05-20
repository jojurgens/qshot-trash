import MySQLdb
import MySQLdb.cursors
from sync_hours_helpers import _log1, _log2, _log3, _log_error, _log_warn

CURSOR = None
CONNECTION = None

class Credentials(object):
	@classmethod
	def qshot_test(cls):
		from qshot.sql.database import DATABASE_SETTINGS
		ip = DATABASE_SETTINGS['mysql_hostname']
		user = DATABASE_SETTINGS['mysql_user']
		pw = DATABASE_SETTINGS['mysql_password']
		db = 'qshot4'#+'_dev'
		return [ip, user, pw, db]

	@classmethod
	def fm(cls):
		raise RuntimeError('slkdlsdlskldkd')
		ip = "10.40.10.1"
		user = "qa_filemaker_jo"
		pw = "j0k3RKhy10eEvpfinTE4rqsL"
		db = "qa_filemaker"
		return [ip, user, pw, db]

	@classmethod
	def fm_test(cls):
		raise RuntimeError('slkdlsdlskldkd')
		x = cls.fm()
		x[-1] = 'qa_filemaker_test'
		return x

def connect_fm():
	global CURSOR, CONNECTION
	CONNECTION = MySQLdb.connect(cursorclass=MySQLdb.cursors.DictCursor,
	                             *Credentials.qshot_test())

	CURSOR = CONNECTION.cursor()
	return CONNECTION

def execute_fm_query(querystr, commit=False, use_default_connection=True):
	if use_default_connection:
		if not CURSOR:
			connect_fm()
		cursor = CURSOR
		connection = CONNECTION
		close = False
	else:
		connection = connect_fm()
		cursor = connection.cursor()
		close = True

	cursor.execute(querystr)
	result = cursor.fetchall()

	querystr = querystr.replace('\n', ' ').replace('\t', ' ')
	if querystr.lower().startswith('select'):
		_log3('Found %i rows in FileMaker with query "%s"' % (len(result), querystr))
	else:
		_log3('Executed query "%s"' % querystr)

	if commit:
		connection.commit()

	if close:
		connection.close()
	return result

