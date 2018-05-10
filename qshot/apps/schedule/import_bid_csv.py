import os
import time
import csv
csv.register_dialect('Tripletex', delimiter=';', quotechar='"')

if __name__=='__main__':
	import os, sys, imp
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)

tm = time.time()
from qshot.api import find, resolve_entities2

import qshot.loggers2 as loggers
log = loggers.getLogger('qshot.ttex.update_bid')
_sql_logger = loggers.getLogger('qshot.api.sql.model')
loggers.setLevel(loggers.NAG)

loggers.addSocketHandler()
HERE = os.path.dirname(__file__)
log.critical('CLEAR_LOG')
log.info('Running '+__file__)
log.info('Imported modules in {0:.2f}s'.format(time.time()-tm))

ASSETS = []

def _read_csv(csv_path, headers):
	"""Extract each row in the csv to a dict"""
	with open(csv_path, 'rt') as f:
		reader = csv.reader(f, dialect='Tripletex')
		raw_rows = [row for row in reader]
	rows = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]
	log.debug('Found %i rows in csv %s' % (len(rows), csv_path))
	return rows

def import_bid(projectname, csv_path=HERE+'\\bbb_1_first_bid.csv', filter_function=None):
	tm = time.time()
	import_rows, qs_tasks = _resolve_all(csv_path)
	_validate(import_rows, qs_tasks)

	for name in sorted(import_rows.keys()):
		row = import_rows[name]
		if filter_function and not filter_function(row):# and not any([name.startswith(x) for x in ASSETS]):
			continue
		qs_task = qs_tasks[name]
		for col in ['bid_days','worked']:# 'remaining']:
			if qs_task[col] != row[col]:
				log.debug('%s: %s = %s > %s' % (name, col, qs_task[col], row[col]))
				qs_task.setattr(col, row[col])

	log.info('Imported ({} tasks) in {:.2f}s from {}'
	         .format(len(qs_task._UPDATES), time.time()-tm, os.path.basename(csv_path)))
	qs_task.commit()

###############################################################################

def _resolve_all(csv_path):
	csvdata =  _read_csv(csv_path, ['code', 'bid_days', 'worked', 'remaining'])
	import_rows = {}
	for row in csvdata:
		code = row['code'].lower()
		import_rows[code] = {'code': code}
		for col in ('bid_days', 'worked', 'remaining'):
			import_rows[code][col] = float(row[col].replace(',','.')) if row[col] else None

	qs_tasks = find('Task', projectname='big_buck_bunny', link_type='Asset')
	qs_tasks.assets

	qs_tasks = dict(('%s_%s' % (x.asset.code, x.step.lower()), x) for x in qs_tasks)
	qs_orphans = [x for x in qs_tasks.keys() if x not in import_rows]
	return import_rows, qs_tasks

def _validate(import_rows, qs_tasks):
	qs_resolved, qs_missing, qs_duplicates = [], [], []
	for name in import_rows:
		if name not in qs_tasks:
			log.warn('Missing task: %s' % name)
			qs_missing.append(name)
		else:
			if name in qs_resolved:
				qs_duplicates.append(name)
				log.warn('Duplicate task: %s' % name)
			else:
				qs_resolved.append(name)

	if qs_duplicates:
		raise Exception('Duplicate tasks in Qshot')
	if qs_missing:
		raise Exception('Missing tasks in Qshot')

if __name__=='__main__':
	loggers.addStdoutHandler()
	loggers.setLevel(loggers.DEBUG)

	try:
		projectname = sys.argv[1]
		csv_path = sys.argv[2]
	except:
		raw_input('Error: Call script with [python.exe] [import_bid_csv.py] [projectname] [csv_path]')
		sys.exit(1)
	if not os.path.exists(csv_path):
		raw_input('cannot find file %s' % csv_path)

	import_bid(projectname, csv_path)
	raw_input('Done')