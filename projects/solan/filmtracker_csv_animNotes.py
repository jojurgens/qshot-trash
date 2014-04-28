###!/usr/bin/python
### -*- coding: utf-8-*-
##
##from qshot import Path, odict
##text = Path(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\projects\solan\data\filmtracker_animNotes.csv").read()
##lines = text.strip().split('\n')
##data = []
##
##
##from qshot.sql.model import Shot, Asset
##import qshot.sql.events
##qshot.sql.events.NO_EVENTS = True
##import qshot.api.note as api_note
##shots = Shot.find(Shot.projectname=='solan', joinedload=['tasks'])
##PROJECT = shots[0].project
##shots = dict((s.code, s) for s in shots)
##
##
##for n, line in enumerate(lines):
##	if '|' not in line:
##		continue
##	code,note = line.split('|')
##	SHOT = shots.get(code)
##	if note and SHOT:
##		tasks = [t for t in SHOT.tasks if t.step=='anim']
##		print SHOT#, '\n'.join(note.split('@'))
##		db_note = api_note.create(
##		                 subject = 'Anim Sticky',
##		                 content = '\n'.join(note.split('@')),
##		                 type = 'sticky',
##		                 step = 'anim',
##		                 project=PROJECT,
##		                 shots = [SHOT],
##		                 tasks = tasks,
##		                 commit = False
##		             )
##
##SHOT.commit()
##
###assets = Shot.find(Shot.projectname=='solan')
##
####	for i, k in enumerate(headers):
####		try:
####			row[k] = values[i]
####		except:
####			#print n+1, k
####			continue
####	try:
####		if row['SeqNo_DisplayDark_c'].startswith('q') and row['ShotNo_DisplayDark_c'].startswith('s'):
####			#print n+1, row['SeqNo_DisplayDark_c'], row['ShotNo_DisplayDark_c']
####			row['CODE'] = '%s_%s' % (row['SeqNo_DisplayDark_c'], row['ShotNo_DisplayDark_c'])
####			data.append(row)
####			#print n+1, 'A', row['CODE'], row['Characters Shots::Character_Name']
####		else:
####			#print n+1, 'B', data[-1]['Description'], row['Characters Shots::Character_Name']
####			data[-1]['Characters Shots::Character_Name'] += '@'+row['Characters Shots::Character_Name']
####			n
####	except:
####		if 'Characters Shots::Character_Name' in row:
####			#print n+1, 'C', data[-1]['CODE'], row['Characters Shots::Character_Name']
####			#if 'Characters Shots::Character_Name' in row:
####			try:
####				data[-1]['Characters Shots::Character_Name'] += '@'+row['Characters Shots::Character_Name']
####			except:
####				pass
####			pass
####	if not data[-1].get('Characters Shots::Character_Name'):
####		data
##
###for d in sorted(data, key=lambda x: x['CODE']):
##for d in data:
##	d['CHARS'] = [c for c in d.get('Characters Shots::Character_Name','').split('@') if c]
##	d['DESCRIPTION'] = d.get('Description','').replace('_',' ')
##	try:
##		print u'{CODE}  {DESCRIPTION:<40}{CHARS}'.format(**d)
##	except:
##		print d['CODE'], 'unicode'
##
##
##
##data
