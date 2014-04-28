import sys, time
import qshot.entities.version.scan_folders2 as scan
import qshot.cleanup as cleanup
DO_SCAN = 1
DO_THUMBNAILS = True
REFRESH_THUMBNAIL = True

def go_baby(projects, steps=None, shotnames=None, do_scan=DO_SCAN, do_thumbnails=DO_THUMBNAILS):
	tm = time.time()
	found_versions = []
	if do_scan:
		for project in projects:
			for step in steps:
				print '\n\n'
				print '-'*80
				if shotnames:
					print 'Search %s for %s versions in %s' % (project, step, ', '.join(shotnames))
				else:
					print 'Search %s for %s versions' % (project, step)

				found_versions.extend(
				    scan.main(project,  step,  shotnames=shotnames))

			cleanup.version_cleanup_master([project])
		cleanup.version_cleanup_seqid()

	if do_thumbnails:
		print 'GENERATE THUMBNAILS AND FILMSTRIPS'
		import qshot.gui.thumbnail.filmstrip as filmstrip
		#for project in projects:
		filmstrip.do_filmstrip_lalala(project, refresh=False, versions=found_versions)
	print 'FINISHED SCANNING FOR VERSIONS RENDERS IN %i SECONDS' % (time.time()-tm)

##if __name__=='__main__':
##	go_baby(['rulletrappen'], ['anim', 'light', 'render'])

if __name__=='__main__':
	# kongsberg light,comp q001.0_s001.0
	#prinxt "Please wait for this window to close, then right click the shot list and select Reload in qShot"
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
			projects, steps, shots = 'rulletrappen', 'render', 'q005.0_s001.0'# 'q003.0_s001.0'
	#prinxt projects, steps, shots

	projects = projects.split(',')
	steps = steps.split(',')
	if shots:
		shots = shots.split(',')

	go_baby(projects, steps, shots)
		#version_cleanup_master()

	tm = time.time()
	import qshot.sql.events
	qshot.sql.events.NO_EVENTS = True
	import qshot.sql.model as m
	from qshot.gui.thumbnail.thumbnail import SAVE_MOVIE
	SHOTS = m.Shot.find(m.Shot.projectname=='rulletrappen')
	for s in SHOTS:
		path = 'N:/rulletrappen/editorial/sequences/%s/shots/%s_anim.mov'\
		    % (s.seqname, s.code)
		print SAVE_MOVIE('Shot', s, path, commit=False, set_frame_length=False)
	m.Shot.commit()
	print 'Updated Quicktimes in', round(time.time()-tm, 3)

##	#versions_anim = scan.main('kongsberg',  'anim',  shotname='q001.0_s001.0')
##	versions_light = scan.main('kongsberg', 'light', shotnames='q001.0_s001.0')
##	versions_comp = main('kongsberg', 'comp', shotnames='q001.0_s001.0')
	print 'FINISHED DO_SCAN RENDERS IN %i SECONDS' % (time.time()-tm)