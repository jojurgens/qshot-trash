from __future__ import print_function
import time

def connect(dictcursor=True):
	import qshot
	import MySQLdb, MySQLdb.cursors
	dbconfig = qshot.database_config()
	dbconfig.init('api.db.connect')
	kwargs = {
	    'host':        dbconfig.hostname,
	    'port':        dbconfig.port,
	    'user':        dbconfig.user,
	    'passwd':      dbconfig.password,
	    'db':          dbconfig.db_name,
	    'use_unicode': True,
	    'charset':    'utf8'}
	if dictcursor:
		kwargs['cursorclass'] = MySQLdb.cursors.DictCursor

	connection = MySQLdb.connect(**kwargs)
	return connection

if __name__=='__main__':
	tm = TM = time.time()

	cursor = connect().cursor()
	print('Connect {0:.2f}'.format(time.time()-tm))
	tm = time.time()
	cursor.execute('SHOW PROCESSLIST')
	print('sql {0:.2f}'.format(time.time()-tm))


	tm = time.time()
	import qshot
	print('import qshot {0:.2f}'.format(time.time()-tm))

	tm = time.time()
	from qshot.sql import model
	print('import qshot.sql {0:.2f}'.format(time.time()-tm))

	tm = time.time()
	from qshot.api import find
	print('import qshot.api {0:.2f}\n'.format(time.time()-tm))

	tm = time.time()
	find('Asset', code='knutsen')
	print('find a: {0:.2f}'.format(time.time()-tm))

	tm = time.time()
	find('Asset', code='knutsen')
	print('find b: {0:.2f}'.format(time.time()-tm))
	print('TOTAL {0:.2f}'.format(time.time()-TM))