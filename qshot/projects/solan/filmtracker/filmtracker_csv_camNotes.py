#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot import Path, odict
text = Path(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\projects\solan\data\filmtracker_camNotes.csv").read()
lines = text.strip().split('\n')
data = []


from qshot.sql.model import Shot, Asset
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True
import qshot.api.note as api_note
shots = Shot.find(Shot.projectname=='solan', joinedload=['tasks'])
PROJECT = shots[0].project
shots = dict((s.code, s) for s in shots)

notes  = []
for n, line in enumerate(lines):
	if '|' not in line:
		continue
	code,note = line.split('|')
	SHOT = shots.get(code)
	if SHOT:
		print SHOT.sm_camera
		SHOT.sm_camera = note
		try:
			print SHOT.sm_camera
		except:
			pass

SHOT.commit()