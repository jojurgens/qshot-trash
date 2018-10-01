
import csv
csv.register_dialect('google', delimiter='\t', quotechar='"')

from qshot import api, Path, sdict

def unicode_csv_reader(utf8_rowdata, dialect='google', **kwargs):
	"""http://stackoverflow.com/questions/904041/reading-a-utf8-csv-file-with-python"""
	csv_reader = csv.reader(utf8_rowdata, dialect=dialect, **kwargs)
	for row in csv_reader:
		yield [unicode(cell, 'utf-8') for cell in row]

def _read_csv(csvfile):
	with open(csvfile) as f:
		raw_rows = [x for x in unicode_csv_reader(f)]

	headers = raw_rows[0]
	rowdata = [dict(zip(headers, x)) for x in raw_rows[1:]]

	# x['Name'] is supposed to be the task name, but user may use it for entity name
	assetnames = [x['Name'] for x in rowdata]
	assets = api.find('Asset', projectname='sabeltann', code=assetnames)
	assets = dict((x.code, x) for x in assets)

	missing_assets = [x for x in rowdata if x['Name'] not in assets]
	existing_assets  = [x for x in rowdata if x['Name']     in assets]
	return rowdata, missing_assets, existing_assets

if __name__=='__main__':
	rowdata, missing_assets, existing_assets = _read_csv(r"C:\qvisten_pipeline\qshot-dev\qshot\projects\sabeltann\assfx.csv")
	project = api.resolve('Project', 'sabeltann', precommit=False)

	if missing_assets:
		created = []
		for miss in missing_assets:
			created.append(api.create_asset(code = miss['Name'],
				                            type = 'Vfx',
				                            project = project,
				                            assert_unique = False,
				                            commit=False))
		created[0].commit()


	assets = api.find('Asset', projectname='sabeltann',
	                  code=[x['Name'] for x in rowdata])
	assets.tasks

	rowdatadict = dict((x['Name'], x) for x in rowdata)
	new_tasks = []
	for ass in assets:
		row = rowdatadict[ass.code]
		STEP = 'assfx'
		bid_days = (0 if row['Bid Days']==''
		            else int(row['Bid Days']))
		tasks = [t for t in ass.tasks if t.step==STEP]
		if tasks:
			if len(tasks) > 1:
				raise Exception('MultiTask')
			elif tasks:
				#tasks[0].setattr('bid_days', bid_days)
				print 'Update %s/%s\n\t%s > %s' % (ass, tasks[0], tasks[0].bid_days, bid_days)
		else:
			new_tasks.append(
		        api.create_task(ass, step=STEP,
			                    bid_days=bid_days,
			                    commit=False))