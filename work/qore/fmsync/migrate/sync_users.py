from __future__ import print_function
import os, sys, time, imp


if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '':
		_here = os.getcwd()
	_x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()
	del _here, _x, imp

from qshot.qsix import raw_input
import qshot.apps.fmsync.sync_entity_types.fm_sync as sync
from qshot.sql.model import User

def sync_emails():
	with sync.fm_sql_connect() as cur:
		cur.execute('SELECT employees_id, username, emailwork FROM `qa_employees_join_services`'
					' WHERE services_id=20 AND emailwork IS NOT NULL')
		emails = cur.fetchall()
		emails = {x[0]: {'username': x[1], 'emailwork': x[2]} for x in emails}

	qs_users = User.find(User.fm is not None)

	changes = []
	for usr in qs_users:
		if usr.fm:
			fmuser = emails.get(usr.fm)
			if fmuser:
				#if fmuser['emailwork'].split('@')[0] != usr.login:
				#	print(fmuser['emailwork'].split('@')[0], usr.login)
				if fmuser['emailwork'] != usr.email:
					print("{usr[shortname]:<20}{usr[email]:30} > {fmuser[emailwork]:<20}"
						  .format(**locals()))
					changes.append([usr, fmuser['emailwork'].replace(' ', '')])

	if changes and not DRY_RUN:
		for record, mail in changes:
			record.email = mail
		User.commit()


if __name__ == '__main__':
	print('Looking for changes...\n')
	sync.DRY_RUN = True
	syncer = sync.EmployeeSyncSpec()
	syncer.self_test()

	raw_input('\nPress Enter to apply changes...\n')
	sync.DRY_RUN = False
	syncer = sync.EmployeeSyncSpec()
	syncer.self_test()

	raw_input('\nDone. Press Enter to close this window\n')
	print('Bye')
	time.sleep(0.5)
