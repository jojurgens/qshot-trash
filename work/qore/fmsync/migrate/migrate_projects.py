#!/usr/bin/env python
# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import
import os, sys, imp
#from pprint import pprint
reload(sys)
sys.setdefaultencoding('UTF8')

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	_x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()

import qshot
from qshot.qsix import reload
import qshot.sql.model as qmodel

import MySQLdb
import MySQLdb.cursors

META = {
	"qvisten", "project", "ferie"
}
IGNORE = ['drama', 'reklame', 'etterarbeid', 'totalt']

MANUAL_MAP = {
    "ving_cg_assets": "ving_cg_asset",
    "aukrust_accelleratoren": "accellerator"
}

def match_projects(connection=None, test=True):
	updates, create = [], []
	report = {'failed': [], 'update': [], 'match': [], 'missing': []}

	with MySQLdb.connect("10.40.10.1", "qa_filemaker_jo",
	                     "j0k3RKhy10eEvpfinTE4rqsL", "qa_filemaker",
	                     cursorclass=MySQLdb.cursors.DictCursor) as cursor:
		#cursor = connection.cursor()
		cursor.execute("SELECT p.*, services.services_id, services.projects_id, services.note"
	                   "  FROM qa_projects AS p, qa_projects_join_services AS services"
	                   "  WHERE services.projects_id=p.id"
	                   "    AND services.services_id=17"
	                   "    AND services.status != 'disabled'")
		projects = cursor.fetchall()

		print("{:6} {:6} {:20} {:10} {:20} {}".format("Action", "FM ID", "FM Code",
		                                              "Method", "Qs Code", "Qs Project"))
		#for id, code, campaign, mailgroup in l:
		for prj in projects:
			if prj['code'] in IGNORE:
				continue
			#qproj = qmodel.Project.find(qmodel.Project.code==code or qmodel.Project.code==campaign)
			code = prj['code'] or ''
			#fmcode = code
			#qcode = ""
			#qname = ""
			#campaign = prj['campaign']
			#mailgroup = prj['mailgroup']
			source = "code"

			qproj = qmodel.Project.find(qmodel.Project.code==code)
			if len(qproj) == 0 and MANUAL_MAP.has_key(code):
				source = "manual_map"
				qproj = qmodel.Project.find(qmodel.Project.code==MANUAL_MAP[code])
			if len(qproj) == 0 and prj['campaign']:
				source = "campaign"
				qproj = qmodel.Project.find(qmodel.Project.code==prj['campaign'])
			if len(qproj) == 0 and prj['mailgroup']:
				source = "mailgroup"
				mailgroup = prj['mailgroup'].split('@')[0]
				qproj = qmodel.Project.find(qmodel.Project.code==mailgroup)
			if len(qproj) == 0:
				source = "2020-hack"
				new_code = "2020_"+(code or '')
				qproj = qmodel.Project.find(qmodel.Project.code==new_code)
			assert len(qproj) <= 1

			if len(qproj) == 0:
				source = "meta" if code in META else "failed"
				create.append(prj)
				info = "{:6} {:6} {:20} {:10}".format("Create", prj['id'], prj['code'], source)
			else:
				qproj = qproj[0]

				project_entry = {'qshot_project': qproj}
				for qshot_column, value in [('fm', prj['id']),
											('fps', prj['fps']),
											]:
					if qproj[qshot_column] != value:
						project_entry[qshot_column] = value

				if prj['res_width'] and prj['res_height']:
					res = '{res_width}x{res_height}'.format(**prj)
					if res != qproj.resolution:
						project_entry['resolution'] = res

 				if len(project_entry) > 1:
					updates.append(project_entry)
					update_columns = [k for k in project_entry if k!='qshot_project']
					info = "{:6} {:6} {:20} {:10} {:20} {}".format('Update', prj['id'], prj['code'],
						                                            source, qproj.code, qproj.name)
					info = '{} ({})'.format(info, ', '.join(update_columns))
					report['update'].append(info)

				else:
					info = "{:6} {:6} {:20} {:10} {:20} {}".format('None', prj['id'], prj['code'],
						                                            source, qproj.code, qproj.name)


				#qproj = qproj[0]
				#qcode = qproj.code
				#qname = qproj.name
				#if not test:
				#	# ACTUALLY WRITE TO QSHOT
				#	pass
			#if qproj:
			#print("{:6} {:20} {:10} {:20} {}".format(prj['id'], prj['code'], source, qcode, qname))
			print(info)
	#qmodel.Project.commit()
	#connection.close()

if __name__ == '__main__':
	match_projects()
