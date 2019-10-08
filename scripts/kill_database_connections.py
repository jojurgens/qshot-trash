#from qshot.api import execute
import sys
import socket
sys.path.append(r'C:\qvisten_pipeline\qshot_testing\qshot-3')
import MySQLdb
import MySQLdb.cursors
import qshot
import qshot.sql.helpers as sqh

def get_connections(hosts=None):
	processes = sqh.execute('SHOW PROCESSLIST')
	print('Found %i open connections' % len(processes))

	hosts = {}
	for proc in processes:
		name = proc['Host'].split('.')[0]
		hosts.setdefault(name, [])
		hosts[name].append(proc)

	count = []
	for name, procs in hosts.items():
		#if name != 'STASJON109':
		#	continue
		##print name, len(procs)
		count.append((len(procs), name))
	count.sort()
	count.reverse()
	return hosts, count

def kill(hosts, count, my_machine=False):
	dbconfig = qshot.database_config
	dbconfig.init('api.db.connect')
	dbconfig = {
		    'host':        dbconfig._mysql_hostname,
		    'port':        dbconfig._mysql_port,
		    'user':        dbconfig._mysql_user,
		    'passwd':      dbconfig._mysql_password,
		    'db':          dbconfig._db_name,
		    'use_unicode': True,
		    'charset':    'utf8',
		    #'cursorclass': MySQLdb.cursors.DictCursor
	}

	connection = MySQLdb.connect(**dbconfig)
	cursor = connection.cursor()

	if my_machine:
		name = socket.gethostname()
		_do_kill(len(hosts[name]), name, hosts, cursor)
		return
	else:
		for num, name in count:
			_do_kill(num, name, hosts, cursor)

def _do_kill(num, name, hosts, cursor):
	print('Do you want to kill %i connections on %s?' % (num, name))
	if raw_input('Enter 1 to kill, 0 to continue.\n') == '1':
		for proc in hosts[name]:
			try:
				cursor.execute('KILL %i' % proc['Id'])
				print('Killed %i;' % proc['Id'])
			except:
				pass

if __name__=='__main__':
	hosts, count = get_connections()
	kill(hosts, count, my_machine=True)
	while 1:
		hosts, count = get_connections()
		kill(hosts, count, my_machine=False)
		print('Done. Running again...\n\n\n')