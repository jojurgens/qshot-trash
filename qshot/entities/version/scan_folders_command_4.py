import sys, time
# ------------------------------------------------------------------------------
# set sys.path
import os, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------
from qshot.api._base import resolve
import qshot.sql.model as m
import qshot.entities.version.scan_folders4 as scan
import qshot.cleanup as cleanup
TM = time.time()
DO_SCAN = True
DO_THUMBNAILS = True
REFRESH_THUMBNAIL = True

def go_baby(projects, steps=None, shotnames=None, do_scan=DO_SCAN, do_thumbnails=DO_THUMBNAILS):
	tm = time.time()
	found_versions = []
	if do_scan:
		for projectname in projects:
			#project = resolve('Project', projectname)
			for step in steps:
				print '\n\n'
				print '-'*80
				if shotnames:
					# dont use resolve; it fires separate queries for each entry
					##shots = resolve('Shot', shotnames, project=project,
					##                joinedload=['versions'])
					shots = m.Shot.find(m.Shot.projectname==projectname,
					                    m.Shot.code.in_(shotnames),
					                    joinedload=['versions','sequence'])
					print 'Search %s for %s versions in %s' % (projectname, step, ', '.join(shotnames))
					for shot in shots:
						found_versions.extend(
							scan.scan_shot(None, shot, step))

				else:
					raw_input('Sequence not implemented')
					return

			#cleanup.version_cleanup_master([project])
		#cleanup.version_cleanup_seqid()

	if do_thumbnails:
		for project in projects:
			print 'GENERATE THUMBNAILS AND FILMSTRIPS'
			import qshot.gui.thumbnail.filmstrip as filmstrip
		#for project in projects:
			filmstrip.do_filmstrip_lalala(project, refresh=REFRESH_THUMBNAIL,
				                          versions=found_versions)

	# cleanup.shot_set_thumbnail(projects) dont remember how this works
	print 'FINISHED SCANNING FOR VERSIONS RENDERS IN %i SECONDS' % (time.time()-tm)

##if __name__=='__main__':
##	go_baby(['rulletrappen'], ['anim', 'light', 'render'])

if __name__=='__main__':
	# kongsberg light,comp q001.0_s001.0
	# knutsen layout q086.0_s001.0
	# self._icons[step]
	tm = time.time()

	args = sys.argv
	if len(args)==4:
		projects, steps, shots = sys.argv[1:]
	elif len(args)==3:
		projects, steps = sys.argv[1:]
		shots = ''
	else:
		raw_input('No project specified')
		sys.exit(0)

	projects = projects.split(',')
	steps = steps and steps.split(',')
	shots = shots.split(',')

	go_baby(projects, steps, shots)
		#version_cleanup_master()

##	if 'rulletrappen' in projects:
##		tm = time.time()
##		#import qshot.sql.events
##		#qshot.sql.events.NO_EVENTS = True
##		import qshot.sql.model as m
##		from qshot.gui.thumbnail.thumbnail import SAVE_MOVIE
##		SHOTS = m.Shot.find(m.Shot.projectname=='rulletrappen')
##		for s in SHOTS:
##			path = 'N :/rulletrappen/editorial/sequences/%s/shots/%s_anim.mov'\
##				% (s.seqname, s.code)
##			SAVE_MOVIE('Shot', s, path, commit=False, set_frame_length=False)
##		m.Shot.commit()
##		print 'Updated Quicktimes in', round(time.time()-tm, 3)

##	#versions_anim = scan.main('kongsberg',  'anim',  shotname='q001.0_s001.0')
##	versions_light = scan.main('kongsberg', 'light', shotnames='q001.0_s001.0')
##	versions_comp = main('kongsberg', 'comp', shotnames='q001.0_s001.0')
	print('Did whole thing in %i seconds' % (time.time()-TM))
	print __file__
	raw_input('Done')
