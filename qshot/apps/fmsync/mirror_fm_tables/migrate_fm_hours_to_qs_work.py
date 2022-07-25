#!/usr/bin/env python
# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import, unicode_literals
import os, sys, imp, time
import datetime as dt
from qshot.qsix import reload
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


def sync_table():
	"""Creates qshot Work entries for each row/day in Filemaker's qa_hours table"""
	fm_hours = fm.normalize_hours()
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
				changes.append((fh['key'], 'update', record_changes))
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

