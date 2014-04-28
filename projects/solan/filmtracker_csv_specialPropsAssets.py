#!/usr/bin/python
# -*- coding: utf-8-*-

from qshot import Path, odict
import qshot.sql.events
qshot.sql.events.NO_EVENTS = False
from qshot.sql.model import Shot, Asset, Project

#shots = Shot.find(Shot.projectname=='solan')
PROJECT = Project.find_one(Project.code=='solan')

##asses = []
##for code in [u'coffeemachine', u'laptop', u'newspaper', u'rocket_sledge',
##          u'snowmachine', u'snowmachineshape /w cover', u'test_sledge', u'tricycle']:
##	ass = Asset(code=code,
##	            project=PROJECT,
##	            technique = 'stop motion',
##	            type = 'Prop')
##	ass.add_to_session()
##	asses.append(ass)
##	#print ass
##Asset.commit()

text = Path(r"C:\Users\joju\SkyDrive\pipeline\qscripts\qscripts_jj2\qscripts\packages\qshot\qshot_2_1\qshot\projects\solan\data\filmtracker_special_props.csv").read()
lines = text.strip().split('\n')
data = []

shots = Shot.find(Shot.projectname=='solan')
assets = Asset.find(Asset.projectname=='solan')
shots = dict((s.code, s) for s in shots)
assets = dict((s.code, s) for s in assets)

for n, line in enumerate(lines):
	code,props = line.split('\t')
	if props:
		props = props.strip()
		SHOT = shots.get(code)
		ASSET = assets.get(props)

		if SHOT and ASSET:
			print SHOT, ASSET
			SHOT.assets.append(ASSET)

Shot.commit()