# FIXME: Csv headers
#        Optionally upate bid
from __future__ import print_function, division, absolute_import
import os, sys, imp
import csv
from qshot.qsix import unicode
from qshot.qsix import map2
csv.register_dialect('fiskestang', delimiter='\t')


if __name__ == '__main__':
	_here = os.path.dirname(__file__)
	if _here == '': _here = os.getcwd()
	import imp as _imp; _x = os.path.dirname(_here)
	while os.path.basename(_x) != 'qshot': _x = os.path.dirname(_x)
	_imp.load_module('startup', *_imp.find_module('startup', [_x])).startup()
	del _x, _imp

from qshot import api
from qshot.sql.model import Asset, Task

PROJECTNAME = 'kutoppen3'

def read_csv(csvpath):

	with open(csvpath, 'rt') as f:
		reader = csv.reader(f, dialect='fiskestang')
		raw_rows = [row for row in reader]
		headers = raw_rows[0]
		csv_dicts = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]
		for row in csv_dicts:
			bid = row.get('bid', '0').replace(',', '.')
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
		if code not in qs_assetnames:
			if code in qs_assetnames_lower:
				case_mismatch.append(code)
			else:
				missing.append((code, data['type']))
	if missing:
		print('\n'.join(['{} ({})'.format(*miss) for miss in sorted(missing)]))
	return missing

def create_missing_assets(project, rows):
	missing = _get_missing_assets(rows)

	new_assets = []
	for code, asstype in missing:
		new_assets.append(
			api.create_asset(code, asstype, project=project,
							 assert_unique=False, add_to_session=False, commit=False))
	if new_assets:
		new_assets[0].commit()
		print('Created assets:\n\t%s' % '\n\t'.join(map2(unicode, new_assets)))

def _get_missing_tasks(rows):
	tasks = api.find('Task', projectname=PROJECTNAME, link_type='Asset')
	assets = tasks.assets
	#qsassetnames = [x.code for x in assets]
	taskdict = {}
	for t in tasks:
		taskdict[(t.asset.code.lower().strip(), t.step.lower())] = t

	missing_tasks = []
	for row in rows:
		key = (row['code'].lower().strip(), row['step'].lower())
		if key not in taskdict:
			missing_tasks.append(row)
	return missing_tasks

def create_missing_tasks(project, rows):
	assets = Asset.find(Asset.projectname==PROJECTNAME)
	assets = dict((ass.code, ass) for ass in assets)

	missing_tasks = _get_missing_tasks(rows)
	if missing_tasks:
		new_tasks = []
		for taskdata in missing_tasks:
			asset = assets[taskdata['code']]
			new_tasks.append(
				api._create_task(asset, step=taskdata['step'],
								 status='wtg', bid_days=taskdata['bid'],
								 commit=False))
		Task.commit()
		print('Created tasks:\n\t%s' % '\n\t'.join(map2(unicode, new_tasks)))
		return missing_tasks

if __name__=='__main__':
	#for csvpath in (_here+'/CHAR.csv', _here+'/SET.csv',
	#				_here+'/VEHICLE.csv', _here+'/PROP.csv'):
	if 1:
		csvpath = _here+'/SET.csv'
		rows = read_csv(csvpath)
		project = api.resolve('Project', PROJECTNAME)

		create_missing_assets(project, rows)
		create_missing_tasks(project, rows)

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





##	lines = TEXT.strip().split('\n')
##	entries = {}
##	for line in lines:
##		#entry = dict(zip(('asset','step','bid'), line.split('\t')))
##		tokens = line.split('\t')
##		if len(tokens)==4:
##			asset, asstype, step, bid = line.split('\t')
##			if bid=='':
##				bid = 0
##				#continue
##			#bid = float(bid.replace(',','.'))
##			#step = step.lower().split('_')[-1]
##			#step = step.replace('lookdev','look')
##			#step = step.replace('fx','assfx')
##			entries[(asset.strip(), step)] = bid
##
##	match, qshot_only, excel_only, missing_assets = {}, {}, {}, []
##
##	for key, task in taskdict.items():
##		if key in entries:
##			match[key] = (entries.pop(key), task)
##		else:
##			qshot_only[key] = task
##
##	for key, bid in entries.items():
##		if key[0] not in assetnames:
##			missing_assets.append(key[0])
##		elif key not in taskdict:
##			excel_only[key] = bid
##
##
##	CHANGES = []
##
##	for key, (bid, task) in match.items():
##		if bid != task.bid_days:
##			CHANGES.append([(task.code, int(task.id)), task.bid_days, bid])
##			#if bid != 0 and task.bid_days is not None:
##			print('task: {0[0]:<30} old: {1}, new:{2}'.format(*CHANGES[-1]))
##			task.setattr('bid_days', bid)
##	task.commit()