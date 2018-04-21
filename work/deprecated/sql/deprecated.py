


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
	            ('anaconda', 'Continuum' in env['python_version']),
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