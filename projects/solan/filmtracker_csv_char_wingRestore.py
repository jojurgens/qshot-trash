#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot import Path, odict
import qshot.sql.events
#qshot.sql.events.NO_EVENTS = True
from qshot.sql.model import Shot, Asset


text = Path(r"D:\Google Drive\filmtracker_char2.csv").read()
lines = text.strip().split('\n')
data = []

# CHARS
# SeqNo_DisplayDark_c	ShotNo_DisplayDark_c	Join Shot Char::Note	Characters Shots::Character_Name	Puppets Shot Display::Description	Rigging
CHARS = []
tags = []
for n, line in enumerate(lines):
	values = line.split('\t')

	if values[0]:
		row = {'chars':[]}
		row['code'] = '%s_%s' % (values[0], values[1])
		if values[3]:
			row['chars'].append({
				'code': values[3],
				'tag1': values[2],
				'tag2': values[4],
				'rig': values[5]
			})
		c = values[3] + ':'
		tags.extend([c+values[2],c+values[4]])
		data.append(row)
	elif values[3]:
		data[-1]['chars'].append({
		    'code': values[3],
		    'tag1': values[2],
		    'tag2': values[4],
		    'rig': values[5]
		})
tags = sorted(set([t for t in tags if t.split(':')[1]]))

for shot in data:
	for char in shot['chars']:
		if not char['rig']:
			del(char['rig'])
		if not char['tag1']:
			del(char['tag1'])
		if not char['tag2']:
			del(char['tag2'])

shots = Shot.find(Shot.projectname=='solan')
assets = Asset.find(Asset.projectname=='solan')

shots = dict((s.code, s) for s in shots)
assets = dict((s.code, s) for s in assets)

for d in data:
	SHOT = shots.get(d['code'])
	for char in d['chars']:

	if not SHOT:
		continue
	print d, shots[d['code']]

	#if SHOT.data:
	#	data = eval(SHOT.data)
	#else:
	entry = {'char': d['chars']}
	SHOT.data = str(entry)

SHOT


shots = Shot.find(Shot.projectname=='solan', joinedload=['tasks'])
PROJECT = shots[0].project
shots = dict((s.code, s) for s in shots)


import qshot.api.note as api_note

for shot in data:
	rig = []
	SHOT = shots.get(shot['code'])
	for char in shot['chars']:
		if char['rig']:
			rig.append(char['rig'])
	if len(rig)>1:
		rig
	if rig and SHOT:
		print shot['code'], rig
		api_note.create(
		    subject = 'Rig Sticky',
		    content = rig[0],
		    type = 'sticky',
		    step = 'rig',
		    project=PROJECT,
		    shots = [SHOT],
		    tasks = None,
		    commit = False
		)
Shot.commit()