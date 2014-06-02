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

if __name__=='__main__':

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