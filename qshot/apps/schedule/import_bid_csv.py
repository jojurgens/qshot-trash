# 2018-06-08 - imported from S:\Schedule\bids\2018-06-08_sabeltann_bid3_beforeAnimatic3intoQshot_v002b.csv
from __future__ import print_function

import os
import time
import csv
csv.register_dialect('tabarooni', delimiter='\t', quotechar='"')

if __name__=='__main__':
	import os, sys, imp
	print(__file__)
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

tm = time.time()
import qshot
from qshot.qsix import raw_input
from qshot import api
if qshot._API2:
	from qshot.api2.util import bulk_create_assets, bulk_create_tasks
else:
	from qshot.api.util import bulk_create_assets, bulk_create_tasks

from qshot import loggers
LOG = loggers.getLogger('qshot.ttex.update_bid')
_sql_logger = loggers.getLogger('qshot.api.sql.model')
loggers.setLevel(loggers.NAG)

loggers.addSocketHandler()
LOG.critical('CLEAR_LOG')
LOG.info('Running '+__file__)
LOG.info('Imported modules in {0:.2f}s'.format(time.time()-tm))

ASSETS = []

def _read_csv(csv_path, headers):
	"""Extract each row in the csv to a dict"""
	with open(csv_path, 'rt') as f:
		reader = csv.reader(f, dialect='tabarooni')
		raw_rows = [row for row in reader]
	rows = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]
	for row in rows:
		row['step'] = row['step'].lower()
		for k in ('bid_days', 'worked', 'remaining'):
			if k in row:
				row[k] = float(row[k])
	LOG.debug('Found %i rows in csv %s' % (len(rows), csv_path))
	return rows

def import_bid(projectname, csv_path='', filter_function=None):
	tm = time.time()
	import_rows, qs_tasks = _resolve_all(projectname, csv_path)
	_validate(import_rows, qs_tasks)
	print('Updating tasks...')
	for key in sorted(import_rows.keys()):
		if key in qs_tasks:
			row = import_rows[key]
			qs_task = qs_tasks[key]
			if filter_function and not filter_function(qs_task, row):
				continue
			for col in ['bid_days','worked', 'remaining']:
				if col in row:
					if qs_task[col] != row[col] and row[col] is not qshot.NULL:
						msg = ('%s: %s = %s > %s' % (key, col, qs_task[col], row[col]))
						print(msg); LOG.info(msg)
						qs_task.setattr(col, row[col])

	msg = ('Imported ({} tasks) in {:.2f}s from {}'
	       .format(len(qs_task._UPDATES), time.time()-tm, os.path.basename(csv_path)))
	print(msg); LOG.notice(msg)
	qs_task.commit()

# -----------------------------------------------------------------------------

def _resolve_all(projectname, csv_path):
	csvdata =  _read_csv(csv_path, ['asset', 'type', 'step', 'bid_days'])
	import_rows = {}
	no_data = {}
	for row in csvdata:
		entity = row['asset'].lower()
		step = row['step'].split('_')[-1]
		for col in ('bid_days',):#'worked', 'remaining'):
			key = (entity, step)
			if col in row:
				import_rows.setdefault(key, {})
				import_rows[key][col] = row[col]
			else:
				no_data.setdefault(key, [])
				no_data[key].append(col)

	qs_tasks = api._fnd('Task', projectname=projectname, link_type='Asset')
	qs_tasks.assets

	qs_tasks = dict(((x.asset.code.lower(), x.step.lower()), x) for x in qs_tasks)
	qs_orphans = [x for x in qs_tasks.keys() if x not in import_rows]
	return import_rows, qs_tasks

def _validate(import_rows, qs_tasks):
	qs_resolved, qs_missing, qs_duplicates = [], [], []
	for key in import_rows:
		if key not in qs_tasks:
			LOG.warn('Missing task: %s/%s' % key)
			qs_missing.append(key)
		else:
			if key in qs_resolved:
				qs_duplicates.append(key)
				LOG.warn('Duplicate task: %s/%s' % key)
			else:
				qs_resolved.append(key)

	if qs_duplicates:
		raise Exception('Duplicate tasks in Qshot')
	if qs_missing:
		LOG.critical('Missing tasks in Qshot')

def create_missing_entities(entity_type, projectname, csv_path):
	csvdata =  _read_csv(csv_path, ['asset', 'type', 'step', 'bid_days'])
	entities = api._fnd(entity_type, projectname=projectname)
	entities = [x.code.lower() for x in entities]

	missing = []
	for row in csvdata:
		if row['asset'].lower() not in entities:
			missing.append((row['type'], row['asset']))
	missing = [{'type': x[0], 'code': x[1]} for x in sorted(set(missing))]
	if missing:
		print('\nMISSING ASSETS:')
		print('\n'.join(['{type:<5} {code}'.format(**x) for x in missing]))

		inp = raw_input('\nEnter 1 to create the missing assets listed above, or any other key to skip.\n')
		if inp=='1':
			assets = bulk_create_assets.run(projectname, missing)
			tasks = bulk_create_tasks.run('Asset', assets[0]['project_id'])



if __name__=='__main__':
	#loggers.addStdoutHandler()
	#loggers.setLevel(loggers.DEBUG)

	try:
		projectname = sys.argv[1]
		csv_path = sys.argv[2]
	except:
		raw_input('Error: Call script with python import_bid_csv.py <projectname> <csv_path>')
		sys.exit(1)
	if not os.path.exists(csv_path):
		raw_input('cannot find file %s' % csv_path)

	from qshot import Path
	logfile = Path(csv_path.lower().replace('.csv','.LOG')).append_date(now=True)
	loggers.addFileHandler(LOG, logfile, format_template='%(message)s')

	create_missing_entities('Asset', projectname, csv_path)
	import_bid(projectname, csv_path)
	raw_input('Done')