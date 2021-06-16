#!/usr/bin/env python
# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import, unicode_literals
import os, sys, imp, time
import datetime as dt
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
from qshot.sql.model import Work
import qshot.apps.fmsync.filemaker as fm

DRY_RUN = False


def get_fm_rows(filters=None, qshot_activities=False):
	"""
	Get all qa_hours rows and normalize them into a list of dicts with
	per-day entries
	"""
	#fm_hours = fm.get_hours(qshot_activities=False)
	tm = time.time()
	fm_hours = fm.get_hours(qshot_activities=False,
							sheet_employee_id=employee_id,
							**filters)

	migrate = []
	for row in fm_hours:
		row_entries = []
		for d in range(1, 32):
			hours = row['sheet_day_%i' % d]
			comment = (row['sheet_day_%i_text' % d] or '').strip()
			if hours or comment:
				data = {
					'fm':                row['id'],
					'code':              row['code'],
					'date':              dt.date(row['sheet_year'], row['sheet_month'], d),
					'year':              row['sheet_year'],
					'month':             row['sheet_month'],
					'day':               d,
					'hours':             hours,
					'comment':           comment,
					'status':            'inserted',
					'fm_activity_id':    row['sheet_activity_id'],
					'fm_activity_label': row['activity']['label'],
					'fm_category_label': row['activity']['category_label'],
					'fm_project_id':     row['project_id'],
					'fm_employee_id':    row['sheet_employee_id'],
					'fm_project_name':   row['project_name'],
					'fm_username':       row['employee']['nickname'],
					'user_id':           row['qshot_user']['id']
				}
				data['key'] = (int(row['id']), d)
				row_entries.append(data)
		migrate.extend(row_entries)

	for row in migrate:
		print(u'{month}-{day}: {fm_username} - {fm_project_name}/{fm_activity_label}'
			  ' -- {hours}h   {comment}'.format(**row))
	print('Got FM stuff in %s' % (time.time()-tm))
	return migrate

def sync_table():
	"""Creates qshot Work entries for each row/day in Filemaker's qa_hours table"""
	fm_hours = get_fm_rows()
	qs_work = {(int(w.fm), int(w.day)): w for w in Work.find()}
	print('.'*100)

	changes = []
	for fh in fm_hours:
		#key = (fh['fm'], fh['day'])
		if fh['key'] in qs_work:
			qw = qs_work[fh['key']]
			record_changes = {}
			for k, v in fh.items():
				if k !='key' and v != qw[k]:
					print('   set ', k, qw[k], '>', v)
					record_changes[k] = v
			if record_changes:
				changes.append((qw.id, 'update', record_changes))
		else:
			try:
				print(u'Create %s' % fh['code'])
			except:
				print('unicode eror')
			changes.append((None, 'insert', fh))

	if changes:
		for fm_id, operation, data in changes:
			if operation=='update':
				record = qs_work[fm_id]
				for k, v in data.items():
					record[k] = v
			else:
				record = Work(**data)
				if not DRY_RUN:
					record.add_to_session()

		if not DRY_RUN:
			Work.commit()

##		for k, v in fh.items():
##			if k in record.columns(relationships=False):
##				record[k] = v
##	Qa_activities.commit()

if __name__ == '__main__':
	sync_table()
	if len(sys.argv)>1:
		print('Done. This window will close pretty soon')
		import time
		time.sleep(int(sys.argv[-1]))

