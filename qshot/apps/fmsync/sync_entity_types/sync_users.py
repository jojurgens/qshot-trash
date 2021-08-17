import fm_sync as sync
from qshot.sql.model import User

DRY_RUN = False
sync.DRY_RUN = DRY_RUN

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
	#sync_emails()
	syncer = sync.EmployeeSyncSpec()
	syncer.self_test()