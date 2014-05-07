### ------------------------------------------------------------------------------
### set sys.path
##import os,sys,imp
##x = os.path.dirname(__file__)
##while os.path.basename(x) != 'qshot':
##	x = os.path.dirname(x)
##startup = imp.load_module('startup', *imp.find_module('startup', [x]))
##startup.startup()
##del(imp, startup)
##### ------------------------------------------------------------------------------
from qshot.sql.model import Project, Shot, Take
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True
from qshot import Path
##PROJECT = Project.find_one(Project.code=='solan')
##SHOTS   = Shot.query_include_retired().filter(Shot.project==PROJECT)
##SHOTS = dict((s.code,s) for s in SHOTS)
##TAKES = Take.find()
##import qshot.sql.events as ev
##ev.NO_EVENTS = True
##
##for t in TAKES:
##	shot = SHOTS.get(t.shotname)
##	if shot:
##		t.shots = [shot]
##TAKES
##{'filmstrip_sizes': '320',
##'thumbnail_sizes': '64,128,240,320,512,720',
## 'version_id': 19224L,
##'step': 'comp',
##'thumbnail_path': u'S:/pipeline/qshot_storage/thumbnails/Version/12004//q156.0_s002.5_thumbnail_%i.jpg',
## 'source_out': 1529L,
##'created_at': datetime.datetime(2014, 5, 6, 20, 43, 25, 173000),
##'filmstrip_path': u'S:/pipeline/qshot_storage/thumbnails/Version/12004//q156.0_s002.5_filmstrip_%i.jpg',
## 'source_in': 1501L,
##'thumbnail_sourceframe': 1515,
##'source':Path(u'N:/solan2_animatic3/footage/q156.0/shots/q156.0_s002.5/output_anim/v001/q156.0_s002.5_anim_v001.%05d.%s'),
## 'ext': u'jpg', 'filmstrip_gapsize': 2, 'filmstrip_frames': 15, 'shot_id':
## 19224L}

TAKES = Take.find()#Take.code.like('q006.0_s002.0%'))

##for t in TAKES:
##	t.seqname = t.shotname.split('_')[0]

for t in TAKES:
	pth = (r'N:\solan\solan_askim\grExports\vfx\solan\{seqname}'
	       r'\shots\{shotname}\plate\{takename_short}\.thumbs'
	       '\{takename}%i.jpg').format(seqname = t.shotname.split('_')[0],
	                                    shotname = t.shotname,
	                                    takename_short = t.code[14:],
	                                    takename = t.code)
	if Path(pth % 128).exists():
		t._thumbnail = str({
		    'thumbnail_path': pth,
		    'thumbnail_sizes': '64,128,240,320,512,720'})
	else:
		print 'MISSING', pth

Take.commit()

TAKES