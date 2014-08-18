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

from qshot import Path
import datetime as dt
from random import randint
from qshot.lib.edl.EDL import EditList
from qshot.sql.helpers import execute

from qshot.sql.model import Project, Sequence, Shot, Version


PROJECT_s2 = Project.find_one(Project.code=='solan2')

##S2_SEQS = Sequence.find(Shot.projectname=='solan2')
##S2_SHOTS = Shot.find(Shot.projectname=='solan2')

A4_SEQS  = Sequence.find(Sequence.projectname=='solan2_animatic4')
A4_SHOTS = Shot.find(Shot.projectname=='solan2_animatic4', precommit=False)
#A4_VERS  = Version.find(Version.projectname=='solan2_animatic4', precommit=False)


for e in A4_SEQS:
	e.project = PROJECT_s2
	if not e.old_name:
		e.old_name = e.code
for e in A4_SHOTS:
	e.project = PROJECT_s2
	if not e.old_name:
		e.old_name = e.code
##for e in A4_VERS:
##	e.project = PROJECT_s2

Shot.commit()