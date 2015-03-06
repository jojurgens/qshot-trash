import sys
import qshot.programs.dragon.scan_scene as scan
from qshot.sql.model import Take, or_

if __name__=='__main__':
	print '-'*100
	print 'SCRIPT',__file__
	print 'ARGS  ',' '.join(sys.argv[1:])
	print '-'*100
	what, projectname, takename = sys.argv[1:]

	if what in ('cleanup_shot', 'denoise_shot'):
		# cleanup_shot solan2 q002.0_s014.0
		shotnames = [x.strip() for x in takename.split(',')]
		takes = []
		if len(shotnames)==1:
			takes = Take.find(Take.projectname==projectname,
			                  Take.code.like(takename+'%'))
		else:
			ors = [Take.code.like(x+'%') for x in shotnames]
			takes = Take.find(Take.projectname==projectname, or_(*ors))
		for take in takes:
			if not take.status or take.status.lower() in ('omt','planned'):
				continue
			if what=='cleanup_shot':
				scan.scan_cleanupdir(take)
			else:
				scan.scan_denoisedir(take, refresh_thumbnail=False)


	else:
		take = Take.find_one(Take.projectname==projectname,
		                     Take.code==takename)
		if what=='cleanup':
			scan.scan_cleanupdir(take=False)
		if what=='denoise':
			scan.scan_denoisedir(take=False)
	what

##
##SHOTS = """q004.0_s0""".split('\n')
##from qshot.api.all import resolve
##shots = resolve('Shot', SHOTS, project='solan2')
##
##def set_tag(self, value):
##	if self.tagstr:
##		self.tagstr += '#'+value
##	else:
##		self.tagstr = value
##for s in shots:
##	set_tag(s, 'new_cleanup')
##
##s.commit()

