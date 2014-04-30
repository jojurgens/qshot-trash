#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot import Path, odict
import qshot.sql.events
qshot.sql.events.NO_EVENTS = False
from qshot.sql.model import Shot, Asset, Project

#shots = Shot.find(Shot.projectname=='solan')
PROJECT = Project.find_one(Project.code=='solan')



text = Path(r"c:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_2\qshot\projects\solan\data\filmtracker_vfx.csv").read()
lines = text.strip().split('\n')
data = []

shots = Shot.find(Shot.projectname=='solan')
#assets = Asset.find(Asset.projectname=='solan')
shots = dict((s.code, s) for s in shots)
#assets = dict((s.code, s) for s in assets)

notes  = []
THINGS = []
for n, line in enumerate(lines):
	if '\t' not in line:
		continue
	code,note = line.split('\t')
	SHOT = shots.get(code)
	if not SHOT:
		continue

	text = []
	for entry in note.split('|'):
		if entry == 'Chroma Key' :
			SHOT.vfx_chromakey = True
		elif entry == 'Matte Painting' :
			SHOT.vfx_mattepainting = True
		elif entry.lower() == '3D Tracking' :
			SHOT.vfx_tracking = True
		elif entry.lower() == 'Tracking' :
			SHOT.vfx_tracking = True
		elif entry == 'CG' :
			SHOT.vfx_cg = True
		elif entry == 'Rig Removal' :
			SHOT.vfx_rigremoval = True
		elif entry == 'Set Extension' :
			SHOT.vfx_setextension = True
		elif entry.startswith('CG'):
			SHOT.vfx_cg = True
			text.append(entry)
		else:
			text.append(entry)
		SHOT.sm_vfx = '\n'.join(text)

		print SHOT, SHOT.sm_vfx

#print '\n'.join(sorted(set(THINGS)))

Shot.commit()