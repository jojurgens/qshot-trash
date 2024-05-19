from __future__ import print_function
import sys
import pymysql
from qshot import api
import qshot.apps.qclock.api.credentials as cr
from qshot.apps.fmsync.sync_entity_types import fm_sync as sync
from qshot.sql.model import User
from sqlalchemy.orm import relation

def sync_computers():
	syncer = sync.ComputersSyncSpec()
	syncer.self_test() # oh man...

	# The above code is just ridiculously over-engineered.
	# We need to join computer owner's name from another table,
	# so we just do that separately rather than trying to modify
	# the original script

	import pymysql
	import qshot.apps.qclock.api.credentials as cr

	connection = pymysql.connect(
		cursorclass=pymysql.cursors.DictCursor,
		charset="utf8",
		**cr.very_secret_login
	)
	cursor = connection.cursor()
	querystr = (
		"SELECT empl.shortname as employee_name, empl.id AS employee_id, ws.*"
		" FROM `qa_workstations` AS ws"
		" LEFT JOIN `qa_employees` AS empl ON  empl.workspace_id = ws.workspace_id"
	)
	cursor.execute(querystr)
	fm_puters = {x['id']: x for x in cursor.fetchall()}
	qshot_users = {usr['fm']: usr for usr in User.find()}


	from qshot.sql.model import Computer
	qs_puters = Computer.find()
	for puter in qs_puters:
		puter.user = None
		puter.username = ''
		if puter.fm:
			fm_puter = fm_puters.get(puter.fm)
			if fm_puter:
				if fm_puter['employee_id']:
					qs_user = qshot_users.get(fm_puter['employee_id'])
					if qs_user:
						puter.user = qs_user
						puter.username = qs_user.shortname
						print('Set user - %s: %s' % (puter.code, qs_user.shortname))
					else:
						puter.user = None
			else:
				puter
		else:
			print('qshot orphan:', puter)

	puter.commit()

	qs_puters_by_fm = {puter.fm: puter for puter in qs_puters}
	for fm, fm_puter in fm_puters.items():
		if fm not in qs_puters_by_fm:
			print('fm orphan:', fm_puter['name'])

if __name__=='__main__':
	sync_computers()
	try:
		sync_computers()
		if len(sys.argv)>1:
			print('Done. This window will close pretty soon (press Control-C to close it now)')
			import time
			time.sleep(int(sys.argv[-1]))
	except Exception as err:
		import traceback
		ex_type, ex, tb = sys.exc_info()
		print(traceback.format_exc(tb))
		if not os.getenv('WINGDB_ACTIVE'):
			raw_input('')
		# Raise the actual exception. This is so we can do further debug when
		# running in Wing/PyCharm
		six.reraise(*sys.exc_info())