#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot import Path, odict
text = Path(r"C:\qvisten_pipeline\qshot-dev\qshot\projects\solan\filmtracker\data\filmtracker_animatable_props.csv").read()
lines = text.strip().split('\n')
data = []


from qshot.sql.model import Shot, Asset
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True
import qshot.api.note as api_note
shots = Shot.find(Shot.projectname=='solan')
PROJECT = shots[0].project
shots = dict((s.code, s) for s in shots)


for n, line in enumerate(lines):
	code,props = line.split('\t')
	if props:
		props = ', '.join(props.split('@'))
		SHOT = shots.get(code)
		if SHOT:
			if SHOT.sm_prop_anim != props:
				SHOT.sm_prop_anim = props
				print SHOT, props

##			print SHOT, props
##			api_note.create(
##				subject = 'Animatable Props',
##				content = props,
##				type = 'sticky',
##				step = 'animatable_props',
##				project=PROJECT,
##				shots = [SHOT],
##				commit = False
##			)

SHOT.commit()