from __future__ import print_function
from qshot.qsix import reload
"""

"""
import sys
reload(sys)
sys.setdefaultencoding('UTF8')
sys.path.append("C:\\qvisten_pipeline\\qshot\\qshot-dev\\")
import qshot
import qshot.sql.model as qmodel

import MySQLdb as sql
from pprint import pprint as pp

META = {
	"qvisten", "project", "ferie"
}

MANUAL_MAP = {
	
}

def main(test = True):
	with sql.connect("10.40.10.1", "qa_filemaker_jo", "j0k3RKhy10eEvpfinTE4rqsL", "qa_filemaker") as cur:
		cur.execute("SELECT id, name FROM qa_workstations")
		l = cur.fetchall()
		#pp(l)

		print("{:4} {:30} {:10} {:30}".format("ID", "FM Code", "Method", "QShot Code"))
		for id, machine in l:
			machine = machine.decode("cp1252")
			source = "name"
			qcode = ""
			if machine in MANUAL_MAP:
				source = "manual"
				machine = MANUAL_MAP[id]

			res = qmodel.Computer.find(qmodel.Computer.code==machine)
			assert len(res) <= 1
			if len(res) == 0:
				res = None
				source = "failed"
			else:
				res = res[0]
				qcode = res.code
			if 1 or not res:
				print("{:4} {:30} {:10} {:30}".format(id, machine, source, qcode))
			if res and not test:
				# ACTUALLY WRITE TO QSHOT
				res.fm = id
				res.commit()

if __name__ == '__main__':
	main()
