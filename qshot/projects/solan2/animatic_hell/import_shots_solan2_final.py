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

A3_SEQS  = Sequence.find(Sequence.projectname=='solan2_animatic35', joinedload=['shots'])

### fix s35 seq titles
##for seq in Sequence.find(Sequence.projectname=='solan2_animatic35'):
##	if '*' in seq.title:
##		seq.title = seq.title.replace('* ','')
##Sequence.commit()

#A3_SEQS = dict((q.code, q) for q in A3_SEQS)
A4_SEQS  = Sequence.find(Sequence.projectname=='solan2_animatic4')
A4_SHOTS = Shot.find(Shot.projectname=='solan2_animatic4', precommit=False)
A4_VERS  = Version.find(Version.projectname=='solan2_animatic4', precommit=False)


for e in A4_SEQS:
##	if e.code in A3_SEQS:
##		A3_SEQS[e.code].code = 'x'+e.code[1:]
##		print  e.code
##		for s in A3_SEQS[e.code].shots:
##			s.seqname = s.seqname.replace('q','x')
	e.project = PROJECT_s2
	if not e.old_name:
		e.old_name = e.code
		print 'SEQ', e.old_name
for e in A4_SHOTS:
	e.project = PROJECT_s2
	if not e.old_name:
		e.old_name = e.code
		print '    SHOT', e.code
for e in A4_VERS:
	e.project = PROJECT_s2

Shot.commit()

"""
OLD    NEW
q85    q65
q86    q66
q87    q67
q88    q68
q89    q69
q91    q71
q112   q88
q112.2 q89
"""



"""
OLD NAME   NEW NAME
q03        q03
q04        q04
q41        q35
q113       q91
q114       q92
q121       q99
"""