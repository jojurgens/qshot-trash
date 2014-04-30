#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot import Path, odict
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True
from qshot.sql.model import Shot, Asset, Project

#shots = Shot.find(Shot.projectname=='solan')
PROJECT = Project.find_one(Project.code=='solan')
##solanm = Project(code='solan1_animatic',name='Solan1 Animatic')
##solanm.add_to_session()
##solanm.commit()

##for x in sets:
##	intext, name = x.split('\t')
##	ass = Asset(code=name,
##	            project=PROJECT,
##	            technique = 'stop motion',
##	            description = intext,
##	            type = 'Set')
##	ass.add_to_session()
##	asses.append(ass)
##	#print ass
##Asset.commit()



text = Path(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\projects\solan\data\filmtracker_char2.csv").read()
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
		    'tag2': values[4],
		    'rig': values[5]
		})
tags = sorted(set([t for t in tags if t.split(':')[1]]))


shots = Shot.find(Shot.projectname=='solan')
#assets = Asset.find(Asset.projectname=='solan')
shots = dict((s.code, s) for s in shots)
#assets = dict((s.code, s) for s in assets)

skip =  ('','ordinary','ordinary head')
cock = 0
for row in data:
	if row['chars']:
		shot = shots.get(row['code'])
		text = []
		if shot:
			cock += 1
			for char in row['chars']:
				if char['rig']:
					shot.sm_rig = char['rig']
					#print 'RIG',char['rig']

				char['tag1'] = char['tag1'].lower()
				char['tag2'] = char['tag2'].lower()
				if char['tag1'] not in skip and char['tag2'] not in skip:
					entry = '{code} ({tag1}, {tag2})'.format(**char)
				elif char['tag1'] not in skip:
					entry = '{code} ({tag1})'.format(**char)
				elif char['tag2'] not in skip:
					entry = '{code} ({tag2})'.format(**char)
				else:
					continue
				text.append(entry)
			if text:
				print shot, '\n\t' + '\n\t'.join(sorted(text))
				shot.sm_puppet = '\n'.join(sorted(text))

			# RIG NOTES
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



# LINK SHOTS AND ASSETS
##for shot in data:
##	for char in shot['chars']:
##		if not char['rig']:
##			del(char['rig'])
##		if not char['tag1']:
##			del(char['tag1'])
##		if not char['tag2']:
##			del(char['tag2'])
##
##
##
##for d in data:
##	SHOT = shots.get(d['code'])
##	if not SHOT:
##		print 'SHOT MISSING', d['code']
##		continue
##	for char in d['chars']:
##		asset = assets[char['code']]
##		SHOT.assets.append(asset)
##	SHOT.data = str({'asset_switches': d['chars']})