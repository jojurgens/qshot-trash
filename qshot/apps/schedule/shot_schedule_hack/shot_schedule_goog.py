#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot import Path
from qshot import odict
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

	#row = odict()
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
	if len(row['SEQNAME']) < 6 and '.' not in row['SEQNAME']:
		try:
			num = int(row['SEQNAME'][1:])
			print 'q%03d.0' % num, row['SEQNAME']
			row['SEQNAME'] = 'q%03d.0' % num
		except:
			pass




for row in lines:
	print '5003s-{SEQNAME}_layout\t{Layout budget in days}'.format(**row)
	print '5003s-{SEQNAME}_anim\t{Anim Budget}'.format(**row)
	print '5003s-{SEQNAME}_light\t{Lighting budget in Days}'.format(**row)
	print '5003s-{SEQNAME}_comp\t{Comp budget in Days}'.format(**row)

##	for k in headers:
##		if k=='Type':
##			if row['Code'].endswith('_props'):
##				row[k] = '%s SubAsset' % current_category
##			else:
##				row[k] = current_category
##
##		elif k=='Id':
##			ent = ASSETS.get(row['Code'], {})
##			row[k] = ent.get('id','')
##
##		else:
##			v = as_dict.get(k)
##			if v == '':
##				v = None
##			elif v and all([(x.isdigit() or x in ('.',',')) for x in v]):
##				v = float(v.replace(',','.'))
##			row[k] = v
##
##	if not any([row.get(k) for k in [u'Model*', u'Rig', u'Texture',
##                                 u'Shading', 'SetDress', 'Sim', u'Mattepaint']]):
##		#print 'SKIP', row['Code']
##		#row['Code'] = 'KUK '+row['Code']
##		continue
##	if 'ignore' in row['Code'].lower():
##		print 'ignore',row['Code']
##		continue
##
##	lines.append(row)
##
##if CALCULATE_SHAPES:
##	for row in lines:
##		if row['Model*'] and row['Type'].lower().startswith('char'):
##			#prinxt row
##			shapes = (row['Model*'] / 100) * 20
##			model = (row['Model*'] / 100) * 80
##			row.update({'Model*': model, 'shapes': shapes})
##		else:
##			row['shapes'] = None
##else:
##	for row in lines:
##		row['shapes'] = None
##
##headers.append('shapes')