from __future__ import print_function
import sys
import socket

sys.path.append(r'C:\qvisten_pipeline\qshot\qshot-master')
import _qshot_bootstrap
_qshot_bootstrap.CustomImports.sqalchemy()

import MySQLdb
import MySQLdb.cursors

import qshot
import qshot.sql.helpers as sqh
from qshot.qsix import raw_input

DRY_RUN = False

def get_connections(hosts=None):
	processes = sqh._sq_exe('SHOW PROCESSLIST', auto_replace_session=False)
	print('Found %i open connections' % len(processes))

	hosts = {}
	for proc in processes:
		name = proc['Host'].split('.')[0]
		hosts.setdefault(name, [])
		hosts[name].append(proc)

	count = []
	for name, procs in hosts.items():
		count.append((len(procs), name))
	count.sort()
	count.reverse()
	return hosts, count

def kill(hosts, count, my_machine=False, instakill=False):
	dbconfig = qshot.database_config()
	dbconfig.init('api.db.connect')
	dbconfig = {
		'host':        dbconfig.hostname,
		'port':        dbconfig.port,
		'user':        dbconfig.user,
		'passwd':      dbconfig.password,
		'db':          dbconfig.db_name,
		'use_unicode': True,
		'charset':    'utf8',
		#'cursorclass': MySQLdb.cursors.DictCursor
	}

	connection = MySQLdb.connect(**dbconfig)
	cursor = connection.cursor()

	if my_machine:
		name = socket.gethostname()
		_do_kill(len(hosts[name]), name, hosts, cursor, instakill)
		return
	else:
		for num, name in count:
			_do_kill(num, name, hosts, cursor, instakill)

def _do_kill(num, name, hosts, cursor, instakill=False):
	def killarooni(proc_id, hostname):
		try:
			if DRY_RUN:
				print(
					'Would have killed %i (%s) (DRY_RUN is True, so not doing shit)' % (
					proc_id, hostname
				))
			else:
				cursor.execute('KILL %i' % proc_id)
				print('Killed %i (%s)' % (proc_id, hostname))
		except Exception as err:
			print('ERROR: failed to kill %i (%s)' % (proc_id, hostname))
			print(repr(err))

	if instakill:
		print(
			'Found %i open connections to %s'
			% (len(hosts[name]), hosts[name][0]['Host'])
		)
		for proc in hosts[name]:
			killarooni(proc['Id'], hosts[name][0]['Host'])
	else:
		print('Do you want to kill %i connections on %s?' % (num, name))
		if raw_input('Enter 1 to kill, 0 to continue.\n') == '1':
			for proc in hosts[name]:
				killarooni(proc['Id'], hosts[name][0]['Host'])

if __name__=='__main__':
	import argparse
	parser = argparse.ArgumentParser()
	parser.add_argument('-instakill', action='store_true')
	parser.add_argument('-dry_run', action='store_true')
	args = parser.parse_args()

	if args.dry_run:
		DRY_RUN = True

	if not args.instakill:
		instant_death = raw_input(
			'\nEnter 666 if you want to kill ALL database connections'
			' IMMEDIATELY, or press Enter to continue...\n'
		)
		if instant_death== '666':
			args.instakill = True

	if args.instakill:
		hosts, count = get_connections()
		#kill(hosts, count, my_machine=True, instakill=True)
		#time.sleep(2)
		kill(hosts, count, my_machine=False, instakill=True)
		raw_input('Done, you can close this window now')
	else:
		while 1:
			hosts, count = get_connections()
			kill(hosts, count, my_machine=True)
			kill(hosts, count, my_machine=False)
			print('Done. Running again...\n\n\n')