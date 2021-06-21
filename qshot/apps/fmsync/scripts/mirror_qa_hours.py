#!/usr/bin/env python
# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import
import os, sys, imp
reload(sys)
sys.setdefaultencoding('UTF8')

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	_x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()

import qshot
from qshot.api import find
from qshot.sql.model import Qa_hours
import qshot.apps.fmsync.filemaker as fm
DRY_RUN = False

FM_HOURS_QUERY = """
SELECT empl.shortname AS `username`,
       ac.id AS `ac.id`,
       ac.Name AS `activity_name`,
       ac.label AS `activity_label`,
       ac.category_label AS `category_label`,
       hr.*
FROM `qa_hours` AS hr,
     `qa_employees_safe` AS empl,
     `qa_activities` AS ac
WHERE hr.`sheet_employee_id` = empl.id
  AND ac.id=hr.`sheet_activity_id`
""".strip()

def sync_table():
	# FIXME: Look for missing columns
	users = {x.fm: x for x in find('User')}

	fmhours = fm.execute_fm_query(FM_HOURS_QUERY)
	print('.'*100)

	qhours = Qa_hours.find()
	qhours = {h.fm: h for h in qhours}

	#missing_columns = []
	#for col in sorted(fmhours[0]):
	#	if col not in qhours.values()[0].DATA and not col.startswith('sheet_day_'):
	#		missing_columns.append(col)
	#if missing_columns:
	#	print('New columns missing inQshot cache table: %s' % missing_columns)

	fmhours2 = []
	for fh in fmhours:
		fh2 = {}
		for k, v in fh.items():
			fh2[k.replace(' ', '_')] = v
		fh2['fm'] = fh['id']#fh2.pop('id')
		fh2['code'] = ('{sheet_year}/{sheet_month} - {project_name} - '
					   '{username} - {activity_label}'
					   .format(**fh))
		user = users.get(fh['sheet_employee_id'])
		if user:
			fh2['username'] = users[fh['sheet_employee_id']]['shortname']
		fmhours2.append(fh2)

	for fh in fmhours2:
		if fh['fm'] in qhours:
			#continue
			qh = qhours[fh['fm']]
			changes = {}
			for k, v in fh.items():
				if k.endswith('flag') or '.' in k:
					continue
				if v != qh[k]:
					print('   set ',k,qh[k],'>',v)
					changes[k] = v
			if changes and not DRY_RUN:
				for k, v in changes.items():
					qh[k] = v
		else:
			print('Add record for row {fm}: {username}, {project_name}, {activity_label}'.format(**fh))
			if not DRY_RUN:
				hourrecord = Qa_hours(**fh)
				hourrecord.add_to_session()
	if not DRY_RUN:
		Qa_hours.commit()

if __name__ == '__main__':
	sync_table()
	if len(sys.argv)>1:
		print('Done. This window will close pretty soon')
		import time
		time.sleep(int(sys.argv[-1]))

