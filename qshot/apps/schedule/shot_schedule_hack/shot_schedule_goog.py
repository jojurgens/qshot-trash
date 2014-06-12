#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot import Path

def goog():
	here = Path(__file__).parent
	CSV = Path(here, 'shot_shedule_google.csv')

	read = CSV.lines()

	headers = [x for x in read[0].split('\t') if x]
	lines = []

	for i, line in enumerate(read):
		if i == 0:
			continue
		words = line.split('\t')
		words = [x.strip() for x in words]
		if len(words)==1:
			continue

		row = dict(zip(headers, words))
		for k in ['Anim Budget', 'Comp budget in Days', 'Light Days spent', 'Layout budget in days',
			      'Lighting budget in Days', 'anim days spent']:
			if row[k]:
				try:
					row[k] = float(row[k].replace(',','.').replace('?',''))
				except:
					#print 'error', row['SEQNAME'], k, row[k]
					row[k] = 0
			else:
				row[k] = 0
		lines.append(row)


	# how fucking hard can it be
	for row in lines:
		row['SEQNAME'] = row['SEQNAME'].split(' ')[0]
		if len(row['SEQNAME']) < 6 and '.' not in row['SEQNAME']:
			try:
				num = int(row['SEQNAME'][1:])
				#print 'q%03d.0' % num, row['SEQNAME']
				row['SEQNAME'] = 'q%03d.0' % num
			except:
				pass
	return lines




for row in sorted(lines, key=lambda x: x['SEQNAME']):
	print '5003s-{SEQNAME}_layout\t{Layout budget in days}'.format(**row)
	print '5003s-{SEQNAME}_anim\t{Anim Budget}'.format(**row)
	print '5003s-{SEQNAME}_light\t{Lighting budget in Days}'.format(**row)
	print '5003s-{SEQNAME}_comp\t{Comp budget in Days}'.format(**row)