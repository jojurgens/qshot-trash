import sys, time
import qshot.entities.version.scan_folders2 as scan
import qshot.cleanup as cleanup
SCAN = 0
DO_THUMBNAILS = True
REFRESH_THUMBNAIL = True
if __name__=='__main__':
	# kongsberg light,comp q001.0_s001.0
	#print "Please wait for this window to close, then right cliock the shot list and select Reload in qShot"
	time.sleep(1)
	tm = time.time()

	args = sys.argv
	if len(args)==4:
		projects, steps, shots = sys.argv[1:]
	else:
		try:
			projects, steps = sys.argv[1:]
			shots = None
		except:
			projects, steps, shots = 'rulletrappen', 'anim', None
	#print projects, steps, shots

	projects = projects.split(',')
	steps = steps.split(',')
	if shots:
		shots = shots.split(',')

	if SCAN:
		for project in projects:
			for step in steps:
				print '\n\n'
				print '-'*80
				if shots:
					print 'Search %s for %s versions in %s' % (project, step, ', '.join(shots))
				else:
					print 'Search %s for %s versions' % (project, step)

				scan.main(project,  step,  shotnames=shots)

			cleanup.version_cleanup_master([project])
		cleanup.version_cleanup_seqid()

	# oh dear, doesnt even have __main__
	if DO_THUMBNAILS:
		print 'GENERATE THUMBNAILS AND FILMSTRIPS'
		import qshot.gui.thumbnail.filmstrip as filmstrip
		for project in projects:
			filmstrip.do_filmstrip_lalala(project, refresh=REFRESH_THUMBNAIL)
		#version_cleanup_master()

##	#versions_anim = scan.main('kongsberg',  'anim',  shotname='q001.0_s001.0')
##	versions_light = scan.main('kongsberg', 'light', shotnames='q001.0_s001.0')
##	versions_comp = main('kongsberg', 'comp', shotnames='q001.0_s001.0')
	print 'FINISHED SCAN RENDERS IN %i SECONDS' % (time.time()-tm)


##if __name__ == '__main__':
##    passedArgs = sys.argv
##    if not (passedArgs[1] == None or passedArgs[2] == None):