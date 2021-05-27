#!/usr/bin/env python
# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import
import os, sys, imp
reload(sys)
sys.setdefaultencoding('UTF8')

"""
 Målet med realtime studio ]
 Dette er for å ha sm live i 3d
 OptiTrack kameraene girt oss live intnn i 3d

 Dette er teknologi som git oss helt nye muligheter til å kombinere tradisjonell dukkefilm-teknikk med avansert digital animasjon.
 Det er en løsning som såvidt vi vet aldri har blitt brukt tidligere, hvor vi har måttet kombinere flere tekniske løsninger og fremgangsmåter på en helt ny måte.
 Løsningen er for første gang tatt i bruk på Kardemommeby-filmen som nå er i produksjon, men vi vil også bruke den på fremtidige langfilmer, såvel som relamefilm.

 OptiTrack-utstyret er en helt sentral del av denne løsningen. Vi har spesialtilpasset teknolgi som er ment for andre formål til å registere posisjonene til alle kameraer og kulisser under opptak slik at disse lett kan kombineres
"""

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	_x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()

import qshot
from qshot.api import find
from qshot.sql.model import Qa_hours
from filemaker import execute_fm_query

FM_HOURS_QUERY = """
SELECT empl.shortname AS `username`,
       ac.label AS `activity_label`,
       ac.category_label AS `category_label`,
       hr.*
FROM `qa_hours` AS hr,
     `qa_employees_safe` AS empl,
     `qa_activities` AS ac
WHERE hr.`sheet_employee ID` = empl.id
  AND ac.id=hr.`sheet_activity ID`
""".strip()

def sync_table():
	# FIXME: Look for missing columns
	users = {x.fm: x for x in find('User')}

	fmhours = execute_fm_query(FM_HOURS_QUERY)
	print('.'*100)
	qhours = Qa_hours.find()
	qhours = {h.fm: h for h in qhours}

	fmhours2 = []
	for fh in fmhours:
		fh2 = {}
		for k, v in fh.items():
			fh2[k.replace(' ', '_')] = v
		fh2['fm'] = fh['id']#fh2.pop('id')
		fh2['code'] = ('{sheet_year}/{sheet_month} - {project name} - '
					   '{username} - {activity_label}'
					   .format(**fh))
		user = users.get(fh['sheet_employee ID'])
		if user:
			fh2['username'] = users[fh['sheet_employee ID']]['shortname']
		fmhours2.append(fh2)

	for fh in fmhours2:
		if fh['fm'] in qhours:
			#continue
			qh = qhours[fh['fm']]
			changes = {}
			for k, v in fh.items():
				if v != qh[k]:
					print('   set ',k,qh[k],'>',v)
					changes[k] = v
			if changes:
				for k, v in changes.items():
					qh[k] = v

		else:
			print('Add record for row {fm}: {username}, {project_name}, {activity_label}'.format(**fh))
			hourrecord = Qa_hours(**fh)
			hourrecord.add_to_session()
	Qa_hours.commit()

if __name__ == '__main__':
	sync_table()
	if len(sys.argv)>1:
		print('Done')
		import time
		time.sleep(int(sys.argv[-1]))

