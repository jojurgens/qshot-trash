from __future__ import print_function
"""


		DOES NOT ACTUALLY MIGRATE PROJECT yet


"""
import sys
reload(sys)
sys.setdefaultencoding('UTF8')
sys.path.append("C:\\code\\qshotdev\\qshot\\")
import qshot
import qshot.sql.model as qmodel

import MySQLdb as sql
from pprint import pprint as pp

META = {
	"qvisten", "project", "ferie"
}

MANUAL_MAP = {
	"ving_cg_assets": "ving_cg_asset"
}

def main(test=True):
	with sql.connect("10.40.10.1", "qa_filemaker_jo", "j0k3RKhy10eEvpfinTE4rqsL", "qa_filemaker") as cur:
		cur.execute("SELECT id, code, campaign, mailgroup"
					" FROM qa_projects"
					" WHERE status='accepted'"
					" AND type NOT IN ('admin', 'internal')")
		l = cur.fetchall()
		#pp(l)

		print("{:4} {:20} {:10} {:20} {}".format("ID", "FM Code", "Method", "QShot Code", "QShot Project"))
		for id, code, campaign, mailgroup in l:
			#qproj = qmodel.Project.find(qmodel.Project.code==code or qmodel.Project.code==campaign)
			fmcode = code
			qcode = ""
			qname = ""
			source = "code"
			qproj = qmodel.Project.find(qmodel.Project.code==code)
			if len(qproj) == 0 and MANUAL_MAP.has_key(code):
				source = "manual_map"
				qproj = qmodel.Project.find(qmodel.Project.code==MANUAL_MAP[code])
			if len(qproj) == 0:
				source = "campaign"
				qproj = qmodel.Project.find(qmodel.Project.code==campaign)
			if len(qproj) == 0 and mailgroup:
				source = "mailgroup"
				mailgroup = mailgroup.split('@')[0]
				qproj = qmodel.Project.find(qmodel.Project.code==mailgroup)
			if len(qproj) == 0:
				source = "2020-hack"
				new_code = "2020_"+(code or '')
				qproj = qmodel.Project.find(qmodel.Project.code==new_code)
			assert len(qproj) <= 1
			if len(qproj) == 0:
				qproj = None
				source = "meta" if code in META else "failed"
			else:
				qproj = qproj[0]
				qcode = qproj.code
				qname = qproj.name
				if not test:
					# ACTUALLY WRITE TO QSHOT
					pass
			if 1 or qproj == None:
				print("{:4} {:20} {:10} {:20} {}".format(id, fmcode, source, qcode, qname))

if __name__ == '__main__':
	main()
