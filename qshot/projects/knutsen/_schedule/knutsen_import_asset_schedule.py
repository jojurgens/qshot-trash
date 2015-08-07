#!/usr/bin/python
# -*- coding: utf-8-*-
"""
Lista må starte med char
Verdien i kolonne 2 for hver header row må være ON/OFF


SELECT * FROM Task WHERE _metadata IS NOT NULL AND step!='design' ORDER BY CODE
SELECT * FROM Task WHERE _metadata IS  NULL AND step!='design' AND  projectname='knutsen'  ORDER BY CODE


"""
import time
import sys
import qshot
from qshot import Path
from qshot import odict
from qshot.loggers import register_logger
__debug = register_logger('qshot.sql.save').debug
__critical = register_logger('qshot.sql.save').critical
from qshot import LoggedInUser
LoggedInUser.set_user(qshot.__version__)
import qshot.api.task as api_task
#sys.path.append(r'C:\qvisten_pipeline\qshot-dev\external')


__debug('CLEAR_LOGVIEW!')

here = Path(__file__).parent
EXCEL_FILE = Path(r"D:\sync\Dropbox\nedbrekk\Prosjekter\_DRAMA\5003 K&L\NEDBREKK\5003_nedbrekk_v20_trainSplit.xlsx")
EXCEL_DATE = EXCEL_FILE.modified().str
CSV = Path(here, '5003_nedbrekk_v21_propsAndNature.csv')
CALCULATE_SHAPES = False
#f = open(Path(here, 'asset_19d.csv'))
##lines = f.readlines()
##f.close()

#from qshot.sql.model import Project, Task, Asset
#project = Project.find(Project.code=='knutsen')
#CACHE = False

def read_csv(projectcode='knutsen'):
	read = CSV.lines()
	__debug('read %s - %i lines' % (CSV, len(read)))

	#if not CACHE:
	from qshot.sql.model import Project, Task, Asset
	project = Project.find_one(Project.code==projectcode)
	ASSETS = Asset.find(Asset.project==project)
	ASSETS = [a.extract() for a in ASSETS]
	#cachefile.write(ASSETS, pickle=True)
	#else:
	#	ASSETS = cachefile.read(pickle=True)
	ASSETS = dict((a['code'], a) for a in ASSETS)

	headers = [x for x in read[0].split('\t') if x]
	#headers = headers[:15]
	for i, x in enumerate(headers):
		if x=='Set Dress':
			headers[i] = 'SetDress'
		if x=='Creature FX':
			headers[i] = 'Sim'
	headers.insert(1, 'Type')
	headers.insert(2, 'Id')
	lines = []

	reached_category_end = False
	categories = ['Char', 'Prop', 'Vehicle', 'Set']
	current_category = 'Char'

	for i, line in enumerate(read):
		if i == 0:
			continue
		words = line.split('\t')
		words = [x.strip() for x in words]
		if len(words)==1:
			continue

		if words[0].startswith('Total'):
			reached_category_end = True
			continue
		if not words[0]:
			previous_asset = read[i-1].split('\t')[0]
			if previous_asset.startswith('Total'):
				continue
			words[0] = previous_asset+'_props'
		if reached_category_end:
			if words[1] == 'ON/OFF':
				reached_category_end = False
				current_category = words[0]
			continue
		words.insert(1, -1) # type
		words.insert(2, -1) # id
		#words.insert(2, -1) # subtype

		row = odict()
		as_dict = dict(zip(headers, words))
		for k in headers:
			if k=='Type':
				if row['Code'].endswith('_props'):
					row[k] = '%s SubAsset' % current_category
				else:
					row[k] = current_category

			elif k=='Id':
				ent = ASSETS.get(row['Code'], {})
				row[k] = ent.get('id','')

			else:
				v = as_dict.get(k)
				if v == '':
					v = None
				elif v and all([(x.isdigit() or x in ('.',',')) for x in v]):
					v = float(v.replace(',','.'))
				row[k] = v

		if not any([row.get(k) for k in [u'Model*', u'Rig', u'Texture',
	                                 u'Shading', 'SetDress', 'Sim', u'Mattepaint']]):
			#print 'SKIP', row['Code']
			#row['Code'] = 'KUK '+row['Code']
			continue
		if 'ignore' in row['Code'].lower():
			print 'ignore',row['Code']
			continue

		lines.append(row)

	if CALCULATE_SHAPES:
		for row in lines:
			if row['Model*'] and row['Type'].lower().startswith('char'):
				#prinxt row
				shapes = (row['Model*'] / 100) * 20
				model = (row['Model*'] / 100) * 80
				row.update({'Model*': model, 'shapes': shapes})
			else:
				row['shapes'] = None
	else:
		for row in lines:
			row['shapes'] = None

	headers.append('shapes')
	return headers, lines

def print_pretty_table(headers, rows):
	import copy
	rows2 = copy.deepcopy(rows)
	import qshot.lib.prettytable
	table = qshot.lib.prettytable.PrettyTable(headers)
	for k, v in rows[0].items():
		if isinstance(v, float):
			table.align[k] = "r"
		else:
			table.align[k] = "l"
		table.align['Char'] = "r"

	for row in rows:
		for k, v in row.items():
			if v is None:
				row[k] = ''
	for i, row in enumerate(rows):
		table.add_row(row.values())
	print table
	#for k, v in (rows[0].items()):
	#	if isinstance(v, (int,float,long)):
	#for k in headers:


def create_assets(rows):
	__debug('')
	from qshot.sql.model import Project, Asset
	project = Project.find_one(Project.code=='knutsen')
	new_entities = []
	for entity in rows:
		if not entity['Id']:
			entity = Asset(
			    code = entity['Code'],
			    project = project,
			    type = entity['Type'])
			Asset.session.add(entity)
			new_entities.append(entity)
			print 'CREATE', entity
	if new_entities:
		1#Asset.commit()
	#prinxt '\n'.join(map(str, new_entities))
	__debug('Created %i new assets' % len(new_entities))
	return new_entities

def sync_tasks(rows):
	tm = time.time()
	__debug('Sync tasks on %i assets' % len(rows))
	from qshot.sql.model import Project, Asset, User
	#from qshot.sql.save import create_tasks, update_tasks
	import qshot.api.task as api_task

	project = Project.find_one(Project.code=='knutsen')

	assets = Asset.find(Asset.project==project, joinedload=['tasks'])
	assets = dict((a.code, a) for a in assets)

	users = User.find()

	new_tasks = []
	updated_tasks = []
	changed = []

	for row in rows:
		if row['Code']=='set_dress':
			continue
		db_asset = assets[row['Code']]
		db_tasks = dict((t.step, t) for t in db_asset.tasks)
		csv_tasks = {}
		for k1, step in [('Model*','model'), ('shapes', 'shapes'),
		               ('Rig','rig'), ('Texture','texture'), ('Shading','shading'),
		               ('SetDress','setdress'), ('Sim','sim')]:
			db_task = db_tasks.get(step)

			args = {'user_records': users,
			        'asset_records': assets}
##			metadata = str({'excel_sync': EXCEL_DATE,
##			                'excel_file': EXCEL_FILE.name})

			if not db_task:
				# CREATE TASKS
				if row[k1]:
					__debug('Create %s task on %s' % (step, db_asset))
					args.update({'linked_entities': [db_asset],
					             'status': 'wtg'})
					task = api_task.create(db_asset,
					                       step,
					                       bid_days = row[k1],
					                       commit = False)
					new_tasks.append(task)
					#prinxt tasks[0].code, tasks[0].step, tasks[0].asset, tasks[0].duration
				else: # skip
					__debug('Skip %s task on %s' % (step, db_asset))
			else:
				# UPDATE TASKS
				__debug('Update %s task on %s' % (step, db_asset))
##				status = [-1,'wtg'][db_task.status in (None,'')]
##				if db_task.status in (None,''):
##					db_task
##				if row[k1] != db_task.duration\
##				   or status != status:
##					changed.append(db_task)
				#metadata = {'duration_old': db_task.duration,
				#            'duration_new': row[k1]}

				updates = api_task.update([db_task], bid_days = row[k1], commit=False)
##				for t in tasks:
##					t._metadata = str(metadata)
##					#prinxt t, t._metadata
				if updates:
					updated_tasks.append(updates[0])

	print 'Created %i tasks/Updated %i tasks in %i seconds' % (len(new_tasks), len(updated_tasks), time.time()-tm)
	#for t in new_tasks:
	#	print t.code, t.bid_days
	tasks

	1#Project.commit()





if __name__=='__main__':
	CACHE = False
	cachefile = Path(__file__).parent / 'schedule.pcw'
	if not CACHE:
		headers, rows = read_csv()
		print_pretty_table(headers, rows)
		cachefile.write(rows, pickle=True)
		#create_assets(rows)
	else:
		rows = cachefile.read(pickle=True)
	sync_tasks(rows)

