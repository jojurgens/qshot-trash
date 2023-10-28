#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Mirrors data from Filemaker's qa_hours table to duloiate in Qshot database
"""

from __future__ import print_function, absolute_import
import six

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
from qshot.qsix import reload
from qshot.qsix import raw_input
from qshot.api import find
from qshot.sql.model import Qa_hours
import qshot.apps.fmsync.filemaker as fm
from qshot.apps.qproject.qore_sync.qcock
 import qore_readers
from qshot.sql import events
events.NO_EVENTS2 = True

DRY_RUN = False

def _ignore_column(col, value):
	return any([col=='id',
	            col.endswith('flag'),
	            isinstance(value, dict),
	            col not in Qa_hours.columns()])

def sync_table(dry_run=DRY_RUN):
	fmhours = qore_readers.get_hours(get_qshot_projects=True,
	                                 get_qshot_users=True)

	# Find existing Qshot qa_hours
	qhours = Qa_hours.find()
	qhours = {h.fm: h for h in qhours}

	changes = []
	for fh in fmhours:
		fh.update({
		    "username": fh['employee']['nickname'],
		    'fm': fh['id']})

		if fh['id'] in qhours:
			qh = qhours[fh['id']]
			record_changes = {}
			for k, v in fh.items():
				if not _ignore_column(k, v) and v != qh[k]:
					print('   set ', k, qh[k], '>', v)
					record_changes[k] = v
			if record_changes:
				changes.append((qh.fm, 'update', record_changes))
		else:
			print('Add record for row {id}: {employee[nickname]}, {project_name}, {activity_label}'.format(**fh))
			data = {k: v for k, v in fh.items()
					if not _ignore_column(k, v)
			        and v is not None}
			data['fm'] = fh['id']
 			changes.append((None, 'insert', data))

	if changes:
		for fm_id, operation, data in changes:
			if operation=='update':
				record = qhours[fm_id]
				for k, v in data.items():
					record[k] = v
			else:
				if not DRY_RUN:
					record = Qa_hours(**data)
					record.add_to_session()

		if not DRY_RUN:
			Qa_hours.commit()
	else:
		print('No changes')


if __name__ == '__main__':
	try:
		sync_table()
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


