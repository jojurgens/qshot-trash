import os
import time
import csv
csv.register_dialect('Tripletex', delimiter=';', quotechar='"')

tm = time.time()
from qshot.api import find, resolve_entities2
import qshot.loggers2 as loggers
log = loggers.getLogger('qshot.ttex.update_bid')
loggers.setLevel(1)

loggers.addSocketHandler()
HERE = os.path.dirname(__file__)
log.critical('CLEAR_LOG')
log.info('Running '+__file__)
log.info('Imported modules in {0:.2f}s'.format(time.time()-tm))

def _read_csv(csv_path, headers):
	"""Extract each row in the csv to a dict"""
	with open(csv_path, 'rt') as f:
		reader = csv.reader(f, dialect='Tripletex')
		raw_rows = [row for row in reader]
	rows = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]
	log.debug('Found %i rows in csv %s' % (len(rows), csv_path))
	return rows

def import_bid(projectname, csv_path=HERE+'\\bbb_1_first_bid.csv'):
	import_rows, qs_tasks = _resolve_all(csv_path)
	_validate(import_rows, qs_tasks)

	for name in sorted(import_rows.keys()):
		row = import_rows[name]
		if name.startswith('acorn'):
			qs_task = qs_tasks[name]
			for col in ['bid_days',]:# 'remaining']:
				if qs_task[col] != row[col]:
					log.notice('%s: %s = %s > %s' % (name, col, qs_task[col], row[col]))
					qs_task.setattr(col, row[col])
	qs_task.commit()

##def add_baseline(projectname, csv_path=HERE+'\\bbb_2_add_baseline.csv'):
##	import_rows, qs_tasks = _resolve_all(csv_path)
##	_validate(import_rows, qs_tasks)
##
##	for name, row in sorted(import_rows.keys()):
##		row = import_rows[name]
##		change = []
##		if name.startswith('acorn'):
##			qs_task = qs_tasks[name]
##			for col in ['bid_days',]:# 'remaining']:
##				if qs_task[col] != row[col]:
##					log.notice('%s: %s = %s > %s' % (name, col, qs_task[col], row[col]))
##					qs_task.setattr(col, qs_task[col])
##	qs_task.commit()
##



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

def _reset_db():
	from qshot.sql.model import Asset
	import qshot.sql.events as ev
	#ev.NO_EVENTS2 = True
	tasks = []
	for ass in Asset.find(Asset.projectname=='big_buck_bunny',
	                    joinedload=['tasks'], precommit=False):
		for t in ass.tasks:
			t.bid_days=None
			t.remaining=None
			tasks.append(t)
	Asset.commit()
	log.debug('Reset %i tasks' % len(tasks))


if __name__=='__main__':
	tm = time.time()
	find('Project', code='big_buck_bunny')
	log.info('Connected in {0:.2f}s'.format(time.time()-tm))

	tm = time.time()
	find('Project', code='big_buck_bunny')
	log.info('Connected in {0:.2f}s'.format(time.time()-tm))

	#import qshot.sql.helpers as sqh
	tm = time.time()
	_reset_db()
	log.info('Reset db in {0:.2f}s'.format(time.time()-tm))

	tm = time.time()
	import_bid('big_buck_bunny', HERE+'\\bbb_1_first_bid.csv')
	log.info('Fuck 1 in {0:.2f}s'.format(time.time()-tm))

	tm = time.time()
	import_bid('big_buck_bunny', HERE+'\\bbb_2_add_baseline.csv')
	log.info('Fuck 2 in {0:.2f}s'.format(time.time()-tm))