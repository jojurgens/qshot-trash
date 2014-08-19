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

A3_SHOTS = Shot.find(Shot.projectname=='solan2_animatic35', precommit=False)
A3_SHOTS = dict((s.code, s) for s in A3_SHOTS)
A4_SHOTS = Shot.find(Shot.projectname=='solan2_animatic4', precommit=False)

MISMATCH = {}
for s4 in A4_SHOTS:
	s3 = A3_SHOTS.get(s4.code)
##	if not s3:
##		s3 = A35_SHOTS.get(s4.code.replace('q','x'))
	if not s3:
		continue
	for k in s4.columns():
		if k not in [
		    'aspect_ratio',
		    'description',
		    'fps',
		    'has_dialogue',
		    'int_ext',
		    'location',
		    'shotgroup_id',
		    'sm_anim',
		    'sm_camera',
		    'sm_cheese',
		    'sm_match',
		    'sm_mattepaint',
		    'sm_moco',
		    'sm_notes',
		    'sm_passes',
		    'sm_prop_anim',
		    'sm_prop_special',
		    'sm_puppet',
		    'sm_rig',
		    'sm_schedule',
		    'sm_set',
		    'sm_vfx',
		    'status',
		    'tags',
		    'tagstr',
		    'time_of_day',
		    'vfx_cg',
		    'vfx_chromakey',
		    'vfx_comp',
		    'vfx_mattepainting',
		    'vfx_prep',
		    'vfx_rigremoval',
		    'vfx_roto',
		    'vfx_setextension',
		    'vfx_tracking']:
			continue
		value3 = getattr(s3, k)
		value4 = getattr(s4, k)

		if value3 != value4:
			print '-'*80
			try:
				print s4.code, k.ljust(23), '\n"%s"\n"%s"' % (value3.replace('\n','***'), value4.replace('\n','***'))
			except:
				print s4.code, k.ljust(23), value3, value4
			MISMATCH