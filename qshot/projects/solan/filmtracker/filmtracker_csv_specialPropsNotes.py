#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot import Path, odict
text = Path(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\projects\solan\data\filmtracker_special_props.csv").read()
lines = text.strip().split('\n')
data = []


from qshot.sql.model import Shot, Asset
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True
import qshot.api.note as api_note
shots = Shot.find(Shot.projectname=='solan')
PROJECT = shots[0].project
shots = dict((s.code, s) for s in shots)
notes = []

PROPS = []
for n, line in enumerate(lines):
	code,props = line.split('\t')
	if props:
		props = props.strip()
		SHOT = shots.get(code)
		if SHOT:
			print SHOT, props
			PROPS.append(props)
			notes.append(
			    api_note.create(
				subject = 'Special Props',
				content = props,
				type = 'sticky',
				step = 'special_props',
				project=PROJECT,
				shots = [SHOT],
				commit = False
			))

Shot.commit()
#[u'coffeemachine', u'laptop', u'newspaper', u'rocket_sledge', u'snowmachine', u'snowmachineshape /w cover', u'test_sledge', u'tricycle']
