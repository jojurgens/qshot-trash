#!/usr/bin/env python
# -*- coding: utf-8 -*-
from __future__ import print_function, absolute_import, unicode_literals
import six

import os, sys, imp, time
reload(sys)
sys.setdefaultencoding('UTF8')

if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	_x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	imp.load_module('startup', *imp.find_module('startup', [_x])).startup()

import qshot
from qshot.qsix import reload, raw_input
from qshot.api import find
from qshot.sql.model import Qa_activities
import qshot.apps.fmsync.filemaker as fm
from qshot.sql import events
events.NO_EVENTS2 = True

DRY_RUN = False


def sync_table():
	# Get all activities with project name from qa_projects
	QA_ACTIVITIES_QUERY = """
	SELECT prj.name AS fm_projectname, ac.*
	FROM `qa_activities` AS ac
	LEFT JOIN `qa_projects` AS prj
	ON ac.project_id = prj.id
	""".strip()

	# FIXME: Look for missing columns
	qprojects = {x.fm: x for x in find('Project')}

	fmactivities = fm.execute_fm_query(QA_ACTIVITIES_QUERY +\
									   ' ORDER BY category_label, label')
	print('.'*100)

	qactivities = Qa_activities.find()
	qactivities = {ac.fm: ac for ac in qactivities}

	#missing_columns = []
	#for col in sorted(fmactivities[0]):
	#	if col not in qactivities.values()[0].DATA and not col.startswith('sheet_day_'):
	#		missing_columns.append(col)
	#if missing_columns:
	#	print('New columns missing inQshot cache table: %s' % missing_columns)

	fmhours2 = []
	for fac in fmactivities:
		qproject = qprojects.get(fac['project_id'])
		if fac['category_label']:
			code = '%s - %s' % (fac['category_label'], fac['label'] or fac['Name'])
		else:
			code = fac['label'] or fac['Name']

		if fac['id'] in qactivities:
			record = qactivities[fac['id']]
		else:
			try:
				print(u'Create %s (%s)' % (code, qproject))
			except:
				print('unicode eror')
			if not DRY_RUN:
				record = Qa_activities(code=code, fm=fac['id'])
				record.add_to_session()

		if qproject:
			record.qs_projectname = qproject.code
		for k, v in fac.items():
			if k in record.columns(relationships=False):
				record[k] = v
	if not DRY_RUN:
		Qa_activities.commit()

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


