from __future__ import print_function, division, absolute_import 
import os, sys, imp
import csv
from qshot.qsix import unicode
from qshot.qsix import map2
csv.register_dialect('fiskestang', delimiter=',')


if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	del _here, _x, _imp

from qshot import api
from qshot.sql.model import Asset, Task

PROJECTNAME = 'fullgass'
CSV = r"C:\Users\jo\Downloads\Props - Eksport.csv"
def read_csv():

	with open(CSV, 'rt') as f:
		reader = csv.reader(f, dialect='fiskestang')
		raw_rows = [row for row in reader]
		headers = raw_rows[0]
		csv_dicts = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]
		for row in csv_dicts:
			if 'bid' in row:				
				bid = row['bid'].replace(',', '.')
				if bid:
					row['bid'] = float(bid)
				else:
					row['bid'] = 0
		return csv_dicts


def _get_missing_assets(rows):
	csv_assets = dict((x['code'], x) for x in rows)
	assets = api.find('Asset', projectname=PROJECTNAME)
	qs_assetnames = sorted([x.code for x in assets])
	qs_assetnames_lower = map2(unicode.lower, qs_assetnames)

	missing = []
	case_mismatch = []
	for code, data in csv_assets.items():
		if code.startswith('*'):
			continue
		if code not in qs_assetnames:
			if code.lower() in qs_assetnames_lower:
				case_mismatch.append(code)
			else:
				missing.append((code, data['type']))
	if missing:
		print('\n'.join(['{} ({})'.format(*miss) for miss in sorted(missing)]))
	return missing

def create_missing_assets(project, rows, missing=None):
	missing = missing or _get_missing_assets(rows)

	new_assets = []
	for code, asstype in missing:
		new_assets.append(
			api.create_asset(
				code, asstype, project=project,
				assert_unique=False, add_to_session=True, commit=False
			))
	if new_assets:
		new_assets[0].commit()
		print('Created assets:\n\t%s' % '\n\t'.join(map2(unicode, new_assets)))

def _get_missing_tasks(rows):
	tasks = api.find('Task', projectname=PROJECTNAME, link_type='Asset')
	assets = tasks.assets # type: ignore
	#qsassetnames = [x.code for x in assets]
	taskdict = {}
	for t in tasks:
		taskdict[(t.asset.code.lower().strip(), t.step.lower())] = t

	missing_tasks = []
	for row in rows:
		if row['code'].startswith('*'):
			continue
		key = (row['code'].lower().strip(), t.step.lower())
		if key not in taskdict:
			missing_tasks.append(row)
	return missing_tasks

def create_missing_tasks(project, rows, missing_tasks=None):
	assets = Asset.find(Asset.projectname==PROJECTNAME)
	assets = dict((ass.code.lower(), ass) for ass in assets)
	missing_tasks = missing_tasks or _get_missing_tasks(rows)

	if missing_tasks:
		new_tasks = []
		for taskdata in missing_tasks:
			asset = assets[taskdata['code'].lower()]
			new_tasks.append(
				api._create_task(
					asset, step=taskdata['step'],
					status='wtg', commit=False
				))
		Task.commit()
		print('Created tasks:\n\t%s' % '\n\t'.join(map2(unicode, new_tasks)))
		return missing_tasks

if __name__=='__main__':
	project = api.resolve('Project', PROJECTNAME)
	rows = read_csv()

	missing_assets = _get_missing_assets(rows)
	missing_tasks = _get_missing_tasks(rows)

	create_missing_assets(project, rows, missing_assets)
	create_missing_tasks(project, rows, missing_tasks)

	tasks = api.find('Task', [['asset_id', 'is_not', None],
							  ['projectname', 'is', PROJECTNAME]])
	tasks.assets

	rowdict = {}
	for row in rows:
		rowdict[(row['code'].lower().strip(),
				 row['step'].lower().strip())] = row

	not_in_rows = {}
	for t in tasks:
		key = (t.asset.code.lower().strip(), t.step.lower())
		if key in rowdict:
			bid = rowdict[key]['bid']
			t.setattr('bid_days', bid)
		else:
			not_in_rows[key] = t
	t.commit()