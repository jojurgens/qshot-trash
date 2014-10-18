# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

import qshot.sql.events
qshot.sql.events.NO_EVENTS2 = True
from qshot.sql.model import Project, Sequence, Shot, Version

A3_SHOTS = Shot.find(Shot.projectname=='solan2_animatic35')
A3_SHOTS = dict((s.code, s) for s in A3_SHOTS)

s2_shot_records = Shot.find(Shot.projectname=='solan2')
##for s in s2_shot_records:
##	s.shortname = None
##	s._color = None
##s2_orphans = []
##S2_SHOTS = {}
##for s in in s2
S2_SHOTS = dict((s.old_name, s) for s in s2_shot_records)

done = []
match = []
new = []
missing = []
for oldname, shot in S2_SHOTS.items():
	if shot.shortname:
		done.append((oldname, shot.code, shot.shortname))
	elif oldname in A3_SHOTS:
		#if shot.shortname:
		#	done.append((oldname, shot.code, shot.shortname))
		if shot.shortname != A3_SHOTS[oldname].shortname and A3_SHOTS[oldname].shortname:
			shot.shortname = A3_SHOTS[oldname].shortname
			shot._color = A3_SHOTS[oldname]._color
			new.append((shot.sm_breakdown_status, oldname, shot.code, A3_SHOTS[oldname].shortname))
		else:
			match.append((shot.sm_breakdown_status, oldname, shot.code, A3_SHOTS[oldname].shortname))
	else:
		missing.append((shot.sm_breakdown_status,oldname,'new:'+shot.code))
match.sort()
missing.sort()
new.sort()
Shot.commit()

for m in missing:
	print m