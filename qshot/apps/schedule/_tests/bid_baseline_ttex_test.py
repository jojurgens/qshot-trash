import os
import csv
csv.register_dialect('Tripletex', delimiter=';', quotechar='"')

import qshot.loggers2 as loggers
log = loggers.getLogger('qshot.ttex.update_bid')
loggers.setLevel(1)

loggers.addSocketHandler()
HERE = os.path.dirname(__file__)
log.info('Running '+__file__)
log.info('Running '+__file__)

def _read_csv(csv_path, headers):
	"""Extract each row in the csv to a dict"""
	with open(csv_path, 'rt') as f:
		reader = csv.reader(f, dialect='Tripletex')
		raw_rows = [row for row in reader]
	rows = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]
	log.debug('Found %i rows in csv %s' % (len(rows), csv_path))
	return rows


def import_bid(projectname, csv_path=HERE+'\\bbb_1_first_bid.csv'):
	def read_booger():
		csvdata =  _read_csv(csv_path, ['code', 'bid_days', 'worked', 'remaining'])
		import_rows = {}
		for row in csvdata:
			code = row['code'].lower()
			import_rows[code] = {'code': code}
			for col in ('bid_days', 'worked', 'remaining'):
				import_rows[code][col] = float(row[col].replace(',','.')) if row[col] else None

		from qshot.api import find, resolve_entities2
		qs_tasks = find('Task', projectname='big_buck_bunny', link_type='Asset')
		qs_tasks.assets

		qs_tasks = dict(('%s_%s' % (x.asset.code, x.step.lower()), x) for x in qs_tasks)
		qs_orphans = [x for x in qs_tasks.keys() if x not in import_rows]
		return import_rows, qs_tasks

	# -------------------------------------------------------------
	# Check for mismatches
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
	# -------------------------------------------------------------
	import_rows, qs_tasks = read_booger()
	_validate(import_rows, qs_tasks)

	for name, row in import_rows.items():
		change = []
		if name.startswith('acorn'):
			qs_task = qs_tasks[name]
			for col in ['bid_days', 'remaining']:
				if qs_task[col] != row[col]:
					log.nag('%s: %s = %s > %s' % (name, col, qs_task[col], row[col]))
					qs_task.setattr(col, qs_task[col])
	qs_task.commit()

def _reset_db():
	from qshot.sql.model import Asset
	import qshot.sql.events as ev
	ev.NO_EVENTS2 = True
	tasks = []
	for t in Asset.find(Asset.projectname=='big_buck_bunny', joinedload=['tasks']):
		t.bid_days=None
		t.remaining=None
		tasks.append(t)
	Asset.commit()
	log.debug('Reset %i tasks' % len(tasks))


if __name__=='__main__':
	_reset_db()
	import_bid('big_buck_bunny')