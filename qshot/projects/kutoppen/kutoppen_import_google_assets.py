import csv
csv.register_dialect('piss', delimiter=',', quotechar='"')
csvpath = r'C:\qvisten_pipeline\qshot-dev\qshot\projects\kutoppen\Kutoppen - Biddays 020517 - Sets4Jo.csv'

with open(csvpath, 'rt') as f:
	reader = csv.reader(f, dialect='piss')
	raw_rows = [row for row in reader]

headers = raw_rows[0]
rows = [dict(zip(headers, [x for x in row]))
        for row in raw_rows[1:] if row]

entity_rows = {}
for row in rows:
	if row.get('qsid'):
		for col in ['qsid', 'fur', 'look', 'shapes', 'proxy', 'rig fix', 'rig', 'setdress', 'model']:
			if row.get(col):
				if '.' in row[col]:
					row[col] = float(row[col])
				else:
					row[col] = int(row[col])
			else:
				row[col] = None
		entity_rows[row['qsid']] = row
		for k in ('anim/rigtest','','Description','idx','Importance','Character',
		          'Lines','Totals','proxy','rig fix','cloth?','Notes','Brukes av','Importance',
		          'Notes','Prop'):
			row.pop(k, None)

from qshot.sql.model import Asset
assets = Asset.find(Asset.projectname=='kutoppen',
                    Asset.type=='set',
                    joinedload=['tasks'])
for ass in assets:
	entry = entity_rows.get(ass.id)
	if entry:
		if ass.code not in ('teacup_w_saucer',):
			assert (ass.code,ass.id) == (entry['Asset Name'],entry['qsid'])
		print '\n',(ass.code,ass.id)
		tasks = dict((t.step, t) for t in ass.tasks)
		for step in ['fur', 'look', 'shapes', 'rig', 'model', 'setdress']:
			if entry[step]:
				task = tasks.get(step)
				if task:
					if task.bid_days != entry[step]:
						print '   ',task, entry[step], entry
						task.bid_days = entry[step]
	else:
		print 'MISSING csv entry for %s' % ass

Asset.commit()
