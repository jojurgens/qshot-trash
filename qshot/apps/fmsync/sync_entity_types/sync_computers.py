from __future__ import print_function

from . import fm_sync as sync
from qshot.sql.model import User

if __name__ == '__main__':
	syncer = sync.ComputersSyncSpec()
	syncer.self_test() # oh man...

	# The above code is just ridiculously over-engineered.
	# We need to join computer owner's name from another table,
	# so we just do that separately rather than trying to modify
	# the original script

	import pymysql
	import qshot.apps.fmsync.credentials as cr
	connection = pymysql.connect(cr.HOST, cr.USER, cr.PASSWORD, cr.DATABASE,
								 cursorclass=pymysql.cursors.DictCursor,
								 charset="utf8")
	cursor = connection.cursor()
	querystr = ("SELECT empl.shortname as username, empl.id AS employee_id, ws.*"
				" FROM `qa_workstations` AS ws"
				" LEFT JOIN `qa_employees` AS empl ON  empl.workspace_id = ws.workspace_id")
	cursor.execute(querystr)
	fm_result = {x['id']: x for x in cursor.fetchall()}


	from qshot.sql.model import Computer
	pooters = Computer.find()
	for puter in pooters:
		fm = fm_result.get(puter.fm)
		if fm:
			owner = fm['username']
			if owner:
				owner = owner.replace('  ', ' ')
			if puter.primary_owner_name != owner:
				print('%s: %s' % (puter.name, owner))
				puter.primary_owner_name = owner
	puter.commit()
