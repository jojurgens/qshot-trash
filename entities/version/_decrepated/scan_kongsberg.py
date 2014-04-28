import sys, time
import qshot.entities.version.scan_folders2 as scan
import qshot.cleanup as cleanup

if __name__=='__main__':
	# kongsberg light,comp q001.0_s001.0
	#prinxt "Please wait for this window to close, then right cliock the shot list and select Reload in qShot"
	time.sleep(1)
	tm = time.time()

	args = sys.argv
	if len(args)==4:
		projects, steps, shots = sys.argv[1:]
	else:
		projects, steps = sys.argv[1:]
		shots = None
	#prinxt projects, steps, shots

	projects = projects.split(',')
	steps = steps.split(',')
	if shots:
		shots = shots.split(',')

##	for project in projects:
##		for step in steps:
##			prinxt '\n\n'
##			prinxt '-'*80
##			if shots:
##				prinxt 'Search %s for %s versions in %s' % (project, step, ', '.join(shots))
##			else:
##				prinxt 'Search %s for %s versions' % (project, step)
##
##			scan.main(project,  step,  shotnames=shots)
##
##		cleanup.version_cleanup_master([project])
##	cleanup.version_cleanup_seqid()

	# oh dear, doesnt even have __main__
	print 'GENERATE THUMBNAILS AND FILMSTRIPS'
	import qshot.gui.thumbnail.filmstrip as filmstrip
	for project in projects:
		filmstrip.do_filmstrip_lalala(project)
	#version_cleanup_master()

##	#versions_anim = scan.main('kongsberg',  'anim',  shotname='q001.0_s001.0')
##	versions_light = scan.main('kongsberg', 'light', shotnames='q001.0_s001.0')
##	versions_comp = main('kongsberg', 'comp', shotnames='q001.0_s001.0')
	print 'FINISHED SCAN RENDERS IN %i SECONDS' % (time.time()-tm)


##if __name__ == '__main__':
##    passedArgs = sys.argv
##    if not (passedArgs[1] == None or passedArgs[2] == None):