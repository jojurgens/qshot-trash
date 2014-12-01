import sys
import qshot.programs.dragon.scan_scene as scan
from qshot.sql.model import Take, or_

if __name__=='__main__':
	print '-'*100
	print 'SCRIPT',__file__
	print 'ARGS  ',' '.join(sys.argv[1:])
	print '-'*100
	what, projectname, takename = sys.argv[1:]

	if what == 'cleanup_shot':
		shotnames = takename.split(',')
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
			scan.scan_cleanupdir(take)

	else:
		take = Take.find_one(Take.projectname==projectname,
		                     Take.code==takename)
		if what=='cleanup':
			scan.scan_cleanupdir(take)
		if what=='denoise':
			scan.scan_denoisedir(take)