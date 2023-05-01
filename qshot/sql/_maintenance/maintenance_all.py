# MERGE MESS
from __future__ import division, print_function

import os
import sys

# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import time
import datetime
import qshot
from qshot.qsix import map2
from qshot import Path
import qshot.api as api
import qshot.api.db as db
import qshot.sql.model as m
import qshot.sql.helpers as sqh
import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True

# FINAL FUCKING FIXES
def version_set_cached_names():
	projects = api.execute_query('SELECT project_id AS id, projectname AS code'
								 ' FROM Version'
								 ' WHERE Version.retired=0'
								 ' GROUP BY project_id')
	for project in projects:
		version_set_cached_names(project)

def _do_version_set_cached_names(project, events=False):
	shots = m.Shot.find(
		m.Shot.project_id == project['id'],
		joinedload=['versions']
	)
	changes = 0
	for s in shots:
		for v in s.versions:
			# faen!
			solan3 = 1000
			if project['id'] == solan3 and v.step == 'animatic':
				continue
			if v.seqname != s.seqname:  # or s.code!=v.shotname:
				print("Version.seqname: %s - '%s' > '%s'"
					  % (v.code, v.seqname, s.seqname))
				setattr(v, 'seqname', s.seqname)
				changes += 1
			if v.shotname != s.code:
				print("Version.shotname: %s - '%s' > '%s'"
					  % (v.code, v.shotname, s.code))
				setattr(v, 'shotname', s.code)
				changes += 1
			if v.projectname != project['code']:
				print("Version.projectname: %s - '%s' > '%s'"
					  % (v.code, v.projectname, project['code']))
				setattr(v, 'projectname', project['code'])
				changes += 1

	if changes:
		print('Commit %i changes on %s' % (changes, project['code']))
		m.Shot.commit()
	qshot.sql.events.NO_EVENTS2 = False

"""
import datetime as dt
WRONGYNESSES1 = {}
WRONGYNESSES2 = []
HAPPI = []
def fix_thumbnail_dates():
	from qshot.sql.helpers import json_decode
	offset = 0
	while 1:
		versions = api.execute_query(
			'SELECT id, _thumbnail FROM Version'
			' WHERE projectname = "spermageddon"'
			' LIMIT 1000 OFFSET %i' % offset
		)
		if not versions:
			break
		for v in versions:
			if v['_thumbnail']:
				thumb = json_decode(v['_thumbnail'], errors='strict')
				keys = ('created_at', 'thumbnail_created_at', 'filmstrip_created_at')
				for k in keys:
					if k in thumb:
						datestr = thumb.get(k) # type: str

						try:
							date = dt.datetime.strptime(
								datestr, '%Y-%m-%d %H:%M:%S.%f'
							)
							print(date)
							HAPPI.append((v, k, datestr))
						except:
							try:
								date = dt.datetime.strptime(
									datestr, '%Y-%m-%d%H:%M:%S.%f'
								)
								WRONGYNESSES1.setdefault(v['id'], {})
								WRONGYNESSES1[v['id']][k] = date
							except:
								#date = dt.datetime(1940, 4, 9, 8, 0, 0)  # Use a default date if parsing fails
								WRONGYNESSES2.append((2, v, k, datestr))


				#for k in keys:
				#	if thumb.
		offset += 999

if __name__=='__main__':
	fix_thumbnail_dates()
	WRONGYNESSES1
"""