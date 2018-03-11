# Various session error messages
'''
2016-09
sqlalchemy.orm.exc.DetachedInstanceError:
 Parent instance <Asset at 0xe132e10> is not bound to a Session; lazy load
 operation of attribute 'project' cannot proceed

--

Lost connection to MySQL server during query
Can't reconnect until invalid transaction is rolled back

This Session's transaction has been rolled back due to a previous exception
during flush. To begin a new transaction with this Session, first issue
Session.rollback(). Original exception was: (OperationalError) (1205, 'Lock
wait timeout exceeded; try restarting transaction'

InvalidRequestError: This Session's transaction has been
rolled back due to a previous exception during flush. To begin a new
transaction with this Session, first issue Session.rollback(). Original
exception was: (OperationalError) (1048, "Column 'start' cannot be null")

StatementError: Can't reconnect until invalid transaction is
rolled back (original cause: InvalidRequestError: Can't reconnect until
invalid transaction is rolled back) 'SELECT `Shot`.id AS `Shot_id`, `Shot`.sg...

OperationalError: (OperationalError) (1205, 'Lock wait timeout
exceeded; try restarting transaction') 'INSERT INTO `Shot` (id, sg, code,

OperationalError: (OperationalError) (2013, 'Lost connection to MySQL server during query')

ResourceClosedError: This transaction is closed

InvalidRequestError: This transaction is inactive
This session is in 'prepared' state; no further SQL can be emitted within this transaction."
'''

# EVENTS

"""
SELECT entity_type, COUNT(entity_type), attribute_name, COUNT(attribute_name)
FROM eventlog GROUP BY entity_type,attribute_name ORDER BY entity_type,attribute_name


DELETE FROM eventlog WHERE attribute_name='_thumbnail';
DELETE FROM eventlog WHERE  USER = 'qshot(refresh_takes) 9257';
DELETE FROM eventlog WHERE old_value IS NULL AND new_value = "''"

SELECT  entity_type, attribute_name, COUNT(attribute_name) FROM eventlog GROUP BY entity_type, attribute_name


SELECT * FROM EventLog where entity_type='Version' AND attribute_name='path_base'

SELECT entity_type, attribute_name, COUNT(attribute_name) FROM eventlog /*WHERE attribute_name='projectname'*/ GROUP BY entity_type, attribute_name

SELECT entity_type, attribute_name, COUNT(attribute_name) FROM eventlog WHERE entity_type='Version' AND attribute_name='path_base' AND old_value!="''" GROUP BY entity_type, attribute_name

SELECT entity_type, attribute_name, COUNT(attribute_name) FROM eventlog WHERE old_value="''" GROUP BY entity_type, attribute_name

DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='age_difference';
DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='seqname';
DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='shotname';
DELETE  FROM EventLog WHERE entity_type='Shot' AND attribute_name='seqname';
DELETE  FROM EventLog WHERE attribute_name='projectname';
DELETE  FROM EventLog WHERE entity_type='Task' AND attribute_name='projectname';
DELETE  FROM EventLog WHERE entity_type='Activity' AND attribute_name='sequence_code';

DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='path_base' AND old_value="''";
DELETE  FROM EventLog WHERE entity_type='Version' AND attribute_name='path_root' AND old_value="''";

"""
"""

SELECT * FROM eventlog WHERE description LIKE "%'created_by_str'%";
SELECT * FROM eventlog WHERE description LIKE "%'path_thumbnail'%";
SELECT * FROM eventlog WHERE description LIKE "%'updated_by_str'%";
SELECT * FROM eventlog WHERE description LIKE "%'updated_at'%";
SELECT * FROM eventlog WHERE description LIKE "%'created_at'%";
SELECT * FROM eventlog WHERE description LIKE "%'retired' ON %s '%s' FROM NONE TO 0%";
SELECT * FROM eventlog WHERE description LIKE "%'comment' on Task 'solan/%";
SELECT * FROM eventlog WHERE description LIKE "%on Media%";


DELETE FROM EventLog WHERE attribute_name='_thumbnail';
DELETE FROM EventLog WHERE attribute_name='_metadata';
DELETE FROM EventLog WHERE attribute_name='projectname';
DELETE FROM EventLog WHERE attribute_name='_path_meta';
DELETE FROM EventLog WHERE entity_type='Version' AND attribute_name IN ('size','age_difference','_filetypes');
/*
audio_offset
length_real
*/
SELECT entity_type, COUNT(attribute_name), attribute_name FROM EventLog GROUP BY entity_type, attribute_name ORDER BY entity_type, COUNT(attribute_name) DESC

SELECT entity_type, COUNT(entity_type), attribute_name, COUNT(attribute_name)
FROM eventlog GROUP BY entity_type,attribute_name ORDER BY entity_type,attribute_name

DELETE FROM eventlog WHERE attribute_name='_thumbnail';
DELETE FROM eventlog WHERE  USER = 'qshot(refresh_takes) 9257';
DELETE FROM eventlog WHERE old_value IS NULL AND new_value = "''"

"""

# SELECT USER, entity_type, projectname, entity_name FROM eventlog WHERE created_at > '2013-12-01' GROUP BY entity_id, USER, entity_type, projectname, entity_name


if __name__=='__main__':
	# execute once to open first connection to db.
	# This is slower, so we don't want it to affect the numbers
	# Same session is 6 times faster on local machine
	USERS = execute('SELECT id, `code`, `name` FROM `User` ORDER BY active DESC, firstname', scoped_session=True)
	USERS = dict((u['id'], u) for u in USERS)
	name = USERS[12]['name'].decode('utf8').encode('iso-8859-1')
	name = killgremlins(USERS[12]['name'])#.encode('utf8')
	print name

	print '\n'.join([unicode(u) for u in USERS])
	print
	# test speed of 100 queries with individual sessions per query, and same session
	for scoped in(True, False):
		TM = time.time()
		for i in range(100):
			tm = time.time()
			execute('SELECT id, code, name FROM Project', scoped_session=scoped)
			#prinxt i, round(time.time()-tm, 5)
		print ('Same Session:', 'Individual Sessions:')[scoped], time.time()-TM


def _save_session_info():
	"""Saves connection_id, time connection was established, etc.
	Not terribly useful any longer, since we're deprecating long running connections."""
	import time
	import qshot
	tm = time.time()
	env = get_environment()
	import qshot.api.db as db
	import qshot.sql.session as sess
	data = [('code', 'qshot'),
	        ('version', qshot.__detailed_version__),
	            ('hostname', _SESSION['hostname']),
	            ('username', qshot.USERNAME),
	            ('started', str(_SESSION['started'])),
	            ('connection_id', sess.SESSION._CONNECTION_ID),
	            ('connection_opened', str(sess.SESSION._OPENED)),
	            ('eventlog_connection_id', sess.EVENTLOG_SESSION._CONNECTION_ID),
	            ('path', qshot.ROOT),
	            ('result', '')]
	cols, values = [],[]
	for col, value in data:
		cols.append(col)
		if isinstance(value, basestring):
			values.append("'%s'" % value)
		else:
			values.append(str(value))
	statement = 'INSERT INTO sessions (%s) VALUES (%s)' \
	    % (','.join(cols), ','.join(values))
	try:
		result = db.execute(statement, query_name = 'q::_save_session_info')
	except Exception as err:
		print 'Save db session error:',repr(err)
		print '   '+statement
		return
##	print '_save_session_info', round(time.time()-tm, 3)

	_SESSION['id'] = result
	return result

def _update_session_info(column, value):
	try:
		import qshot.api.db as db
		closed = ''
		if value in ('closed','restart'):
			closed = ", closed='%s'" % dt.datetime.now()
			statement = "UPDATE sessions set %s='%s'%s WHERE id=%i" \
			    % (column, value, closed, _SESSION['id'])
		print statement
		db.execute(statement)
	except:
		pass