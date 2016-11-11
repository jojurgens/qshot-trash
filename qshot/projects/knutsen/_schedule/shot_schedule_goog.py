#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot import Path

def goog():
	here = Path(__file__).parent
	CSV = Path(here, 'shot_shedule_google.csv')

	read = CSV.lines()

	headers = [x for x in read[2].split('\t') if x]
	lines = []

	for i, line in enumerate(read):
		if i < 4:
			continue
		words = line.split('\t')
		words = [x.strip() for x in words]
		if len(words)==1:
			continue

		row = dict(zip(headers, words))
		assert len(row)==len(headers)

		if row['code'] == 'ignore':
			continue
		if not row['code'] and not row['name']:
			continue

		row['line'] = i

		if row['code']:
			row['task_name'] = row['code']
		else:
			row['task_name'] = row['name']

		for k,v in row.items():
			if v == 'TBA':
				row[k] = ''
		for name, fullname in [('Dani','Dani Sappa'),    ('Olve','Olve Askim'),
		               ('David', 'David Rodriguez'),     ('Marius', 'Marius Vibe'),
		               ('Vibeke', 'Vibeke Cleaverley'),  ('Morten', u'Morten Øverlie'),
		               ('Yaprak', 'Yaprak Morali'),      (u'Øyvind', u'Øyvind Tangseth'),
		               (u'Raymond', 'Raymond Kreppene'), ('Borja', 'Borja Veganzones')]:
			for k,v in row.items():
				if v == name:
					row[k] = fullname

		for k in ['cut_order', 'anim_bid_days', 'anim_days_remain',
		          'anim_days_spent', 'comp_bid_days', 'layout_bid_days',
		          'light_bid_days', 'light_days_spent']:
			if row[k]:
				try:
					row[k] = float(row[k].replace(',','.').replace('?',''))
				except:
					#print 'error', row['SEQNAME'], k, row[k]
					row[k] = 0
			else:
				row[k] = 0.0
		lines.append(row)


	return lines


def print_table(rows, print_=True):
	#','.join([h for h in headers if not h.startswith('x')])
	import qshot.lib.prettytable
	#sequence_status,
	headers = ('line,cut_order,name,code,task_name,priority,'
	           'audio_status,layout_bid_days,anim_artist,anim_bid_days,'
	           'anim_days_spent,anim_days_remain,light_artist,light_bid_days,'
	           'light_days_spent,comp_artist,comp_bid_days').split(',')

	table = qshot.lib.prettytable.PrettyTable(headers)
	for h in headers:
		table.align[h] = 'r'

	for cut in rows:
		row = [cut[k] for k in headers]
		table.add_row(row)

	if not print_:
		return table
	print table


rows = goog()
#print_table(rows)

print 'line\tcut_order\tanm_name\tqsh_name\tName\tstep\tbid_days\tspent_days\tResource_Names'
for row in rows:
	print u'{line}\t{cut_order}\t{name}\t{code}\t5003-{task_name}_layout\tlayout\t{layout_bid_days}d\t0d\tMarius Vibe'.format(**row)
	print u'{line}\t{cut_order}\t{name}\t{code}\t5003-{task_name}_anim\tanim\t{anim_bid_days}d\t{anim_days_spent}d\t{anim_artist}'.format(**row)
	print u'{line}\t{cut_order}\t{name}\t{code}\t5003-{task_name}_light\tlight\t{light_bid_days}d\t{light_days_spent}d\t{light_artist}'.format(**row)
	print u'{line}\t{cut_order}\t{name}\t{code}\t5003-{task_name}_comp\tcomp\t{comp_bid_days}d\t0d\t'.format(**row)
