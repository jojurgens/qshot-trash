
import csv
csv.register_dialect('google_pasted', delimiter='\t', quotechar='"')
csv.register_dialect('google_csv', delimiter=',', quotechar='"')

def unicode_csv_reader(utf8_data, dialect='google_csv', **kwargs):
	"""http://stackoverflow.com/questions/904041/reading-a-utf8-csv-file-with-python"""
	csv_reader = csv.reader(utf8_data, dialect=dialect, **kwargs)
	for row in csv_reader:
		yield [unicode(cell, 'utf-8') for cell in row]

##csv_path = 'da.csv'
##reader = unicode_csv_reader(open(csv_path))
##for field1, field2, field3 in reader:
##  print field1, field2, field3

import qshot
from qshot import Path



def read_csv(csv_path, first_row=1, mapping=None):
	reader = unicode_csv_reader(open(csv_path))

	rows = [x for x in reader]
	if first_row > 0:
		first_row -= 1
	headers = rows[first_row]
	data = [dict(zip(headers, row)) for row in rows[first_row+1:]]
	return data

def map_rows(entity_type, rows, mapping=None, datatypes=None):
	if not mapping:
		mapping = {'name':'code',
				   'Name':'code',
				   'Id': 'id',
				   'ID': 'id'}
	for row in rows:
		for k,v in row.items():
			if k in mapping:
				row[mapping[k]] = row.pop(k)
	return rows

##def map_datatypes(data, mapping):
##	for row in data:
##		for k, typ in mapping:
##			if typ=='int':
##				row[k] = int(row[k]) if row[k] else

def auto_map_types(data):
	digits = list('0123456789.')
	for row in data:
		for k,v in row.items():
			if all([x.isdigit() for x in v]):
				row[k] = int(v)
			elif all([x in digits for x in v]):
				row[k] = float(row[k])
	return data


def task_bid_days(link_type, data, csv_path=''):
	ids = [x['id'] for x in data]
	import qshot.sql.model as m
	import qshot.api as api
	#table = m.TABLES[link_type]
	entities = api.find(link_type, id=ids)
	entities.tasks
	entities = dict((x.id,x) for x in entities)


	#data = [dict(x.id,x) for x in entities)]

	updates = []
	#print_updates = {}
	updates_text = []
	for i, row in enumerate(data):
		entity = entities.get(row['id'])
		tasks_by_step = {}
		if entity:
			for t in entity.tasks:
				if t.step in tasks_by_step:
					raise Exception('More than one task with step %s on %s' % (t.step, entity))
				tasks_by_step[t.step] = t

		for step, t in tasks_by_step.items():
			if step in row:
				if t.bid_days != row[step]:
					print t, t.bid_days, '>', row[step]
					updates.append(['Task', t.id, 'bid_days', row[step]])

	if not updates:
		print 'No changes'
		return

	scriptfile = Path(__file__.replace('.pyc','.py'))
	activity = {
	    'projectname': entity.projectname,
	    'data': {'script': scriptfile.str,
	             'script_date': scriptfile.modified().datetime,
	             'qshot_version': qshot.__detailed_version__},
	    'project_id': entity.id,
	    'group': 'update_bid_days',
	    'name': 'Update asset bid days on Elias'
	}
	if csv_path:
		activity['data'].update({'csv_path': csv_path,
				                 'csv_date': Path(csv_path).modified().datetime})
	updates = sorted(updates, key=lambda x: x[1])
	api.db.batch_update2(updates, activity=activity)


if __name__=='__main__':
	csvdir = r'c:\qvisten_pipeline\qshot-dev\qshot\apps\csv_import'
	csvpath = csvdir+'\\elias_tasks_biddays.csv'
	data = read_csv(csvpath, 4)
	map_rows('Asset', data)
	auto_map_types(data)
	dodingding = task_bid_days('Asset', data, csvpath)