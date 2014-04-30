#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot import Path, odict
text = Path(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_2\qshot\projects\solan\data\filmtracker_char.csv").read()
lines = text.strip().split('\n')
data = []

# CHARS
CHARS = []
for n, line in enumerate(lines):
	values = line.split('\t')
	row = odict()
	splat = line.split(',')
	if splat[0]:
		row['code'] = '%s_%s' % (splat[0], splat[1])
		row['chars'] = [splat[2]]
		data.append(row)
	else:
		data[-1]['chars'].append(splat[2])
		CHARS.append(splat[2])
print sorted(set(CHARS))


from qshot.sql.model import Shot, Asset
shots = Shot.find(Shot.projectname=='solan')
shots = dict((s.code, s) for s in shots)
for d in data:
	SHOT = shots.get(d['code'])
	if not SHOT:
		continue
	print d, shots[d['code']]

	if SHOT.data:
		data = eval(SHOT.data)
	else:
		data = {}
	data['char'] = d['chars']
	SHOT.data = str(data)

SHOT

#assets = Shot.find(Shot.projectname=='solan')

##	for i, k in enumerate(headers):
##		try:
##			row[k] = values[i]
##		except:
##			#print n+1, k
##			continue
##	try:
##		if row['SeqNo_DisplayDark_c'].startswith('q') and row['ShotNo_DisplayDark_c'].startswith('s'):
##			#print n+1, row['SeqNo_DisplayDark_c'], row['ShotNo_DisplayDark_c']
##			row['CODE'] = '%s_%s' % (row['SeqNo_DisplayDark_c'], row['ShotNo_DisplayDark_c'])
##			data.append(row)
##			#print n+1, 'A', row['CODE'], row['Characters Shots::Character_Name']
##		else:
##			#print n+1, 'B', data[-1]['Description'], row['Characters Shots::Character_Name']
##			data[-1]['Characters Shots::Character_Name'] += '@'+row['Characters Shots::Character_Name']
##			n
##	except:
##		if 'Characters Shots::Character_Name' in row:
##			#print n+1, 'C', data[-1]['CODE'], row['Characters Shots::Character_Name']
##			#if 'Characters Shots::Character_Name' in row:
##			try:
##				data[-1]['Characters Shots::Character_Name'] += '@'+row['Characters Shots::Character_Name']
##			except:
##				pass
##			pass
##	if not data[-1].get('Characters Shots::Character_Name'):
##		data

#for d in sorted(data, key=lambda x: x['CODE']):
for d in data:
	d['CHARS'] = [c for c in d.get('Characters Shots::Character_Name','').split('@') if c]
	d['DESCRIPTION'] = d.get('Description','').replace('_',' ')
	try:
		print u'{CODE}  {DESCRIPTION:<40}{CHARS}'.format(**d)
	except:
		print d['CODE'], 'unicode'



data
