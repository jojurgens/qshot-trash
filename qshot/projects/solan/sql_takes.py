# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
### ------------------------------------------------------------------------------
from qshot.sql.model import Project, Shot, Take
PROJECT = Project.find_one(Project.code=='solan')
SHOTS   = Shot.query_include_retired().filter(Shot.project==PROJECT)
SHOTS = dict((s.code,s) for s in SHOTS)
TAKES = Take.find()
import qshot.sql.events as ev
ev.NO_EVENTS = True

for t in TAKES:
	shot = SHOTS.get(t.shotname)
	if shot:
		t.shots = [shot]
TAKES