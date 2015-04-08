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
#import qshot.cleanup as cleanup
TM = time.time()
DO_SCAN = True
DO_THUMBNAILS = True
REFRESH_THUMBNAIL = False
"""
C:/python26/python.exe "C:/qvisten_pipeline/qshot-dev/qshot/entities/version/scan_folders_command_4.py"
solan2 comp ALL


C:/qvisten_pipeline/qshot-dev/qshot/programs/dragon/scan_scene_command.py denoise_shot solan2 q002.0_s003.0,q004.0_s052.0,q006.0_s011.0,q006.0_s012.0,q006.0_s028.0,q009.0_s002.0,q009.0_s019.0,q009.0_s023.0,q009.0_s024.0,q009.0_s025.0,q009.0_s027.0,q009.0_s029.0,q012.0_s005.0,q012.0_s007.0,q016.0_s004.0,q016.0_s006.0,q016.0_s007.0,q018.0_s002.0,q018.0_s003.0,q018.0_s005.0,q019.0_s005.0,q019.0_s006.0,q020.0_s001.0,q020.0_s003.0,q020.0_s006.0,q020.0_s007.0,q022.0_s007.0,q026.0_s015.0,q026.0_s022.0,q027.0_s002.0,q027.0_s003.0,q027.0_s004.0,q027.0_s005.0,q027.0_s006.0,q027.0_s007.0,q027.0_s015.0,q027.0_s017.0,q027.0_s023.0,q027.0_s027.0,q032.0_s003.0,q036.0_s029.0,q039.0_s001.1,q039.0_s003.0,q040.0_s005.0,q045.0_s008.0,q046.0_s001.0,q046.0_s004.0,q046.0_s006.0,q046.0_s007.0,q051.0_s004.0,q056.0_s003.0,q058.0_s001.0,q060.0_s001.0,q063.0_s003.1,q065.0_s003.0,q065.0_s006.0,q065.0_s010.0,q065.0_s011.0,q067.0_s002.0,q067.0_s003.0,q067.0_s005.0,q067.0_s011.0,q067.0_s013.0,q071.0_s004.0,q071.0_s008.0,q071.0_s010.0,q071.0_s012.0,q071.0_s015.0,q072.0_s001.0,q073.0_s002.0,q079.0_s002.0,q079.0_s003.0,q079.5_s003.0,q082.0_s004.0,q084.0_s005.0,q088.0_s006.0,q088.0_s008.0,q090.0_s002.0,q095.0_s002.0,q100.0_s004.0,q100.0_s010.0,q100.0_s011.0,q100.0_s012.0,q101.0_s001.0,q103.0_s003.0,q104.0_s002.0,q104.0_s005.0,q109.0_s006.0,q109.0_s008.0,q109.0_s013.0,q113.0_s010.0,q119.0_s005.0,q120.0_s006.0,q120.0_s008.0,q125.0_s019.0,q126.0_s017.0,q126.0_s027.0,q126.0_s043.0,q126.0_s057.0,q127.0_s002.0,q127.0_s004.0,q127.0_s007.0,q127.0_s010.0,q127.0_s012.0,q127.0_s015.0,q127.0_s016.0,q127.0_s018.0,q127.0_s021.0,q127.0_s022.0,q127.0_s030.0,q127.0_s032.0,q127.0_s034.0,q127.0_s036.0
C:/qvisten_pipeline/qshot-dev/qshot/programs/dragon/scan_scene_command.py cleanup_shot solan2 q002.0_s003.0,q004.0_s052.0,q006.0_s011.0,q006.0_s012.0,q006.0_s028.0,q009.0_s002.0,q009.0_s019.0,q009.0_s023.0,q009.0_s024.0,q009.0_s025.0,q009.0_s027.0,q009.0_s029.0,q012.0_s005.0,q012.0_s007.0,q016.0_s004.0,q016.0_s006.0,q016.0_s007.0,q018.0_s002.0,q018.0_s003.0,q018.0_s005.0,q019.0_s005.0,q019.0_s006.0,q020.0_s001.0,q020.0_s003.0,q020.0_s006.0,q020.0_s007.0,q022.0_s007.0,q026.0_s015.0,q026.0_s022.0,q027.0_s002.0,q027.0_s003.0,q027.0_s004.0,q027.0_s005.0,q027.0_s006.0,q027.0_s007.0,q027.0_s015.0,q027.0_s017.0,q027.0_s023.0,q027.0_s027.0,q032.0_s003.0,q036.0_s029.0,q039.0_s001.1,q039.0_s003.0,q040.0_s005.0,q045.0_s008.0,q046.0_s001.0,q046.0_s004.0,q046.0_s006.0,q046.0_s007.0,q051.0_s004.0,q056.0_s003.0,q058.0_s001.0,q060.0_s001.0,q063.0_s003.1,q065.0_s003.0,q065.0_s006.0,q065.0_s010.0,q065.0_s011.0,q067.0_s002.0,q067.0_s003.0,q067.0_s005.0,q067.0_s011.0,q067.0_s013.0,q071.0_s004.0,q071.0_s008.0,q071.0_s010.0,q071.0_s012.0,q071.0_s015.0,q072.0_s001.0,q073.0_s002.0,q079.0_s002.0,q079.0_s003.0,q079.5_s003.0,q082.0_s004.0,q084.0_s005.0,q088.0_s006.0,q088.0_s008.0,q090.0_s002.0,q095.0_s002.0,q100.0_s004.0,q100.0_s010.0,q100.0_s011.0,q100.0_s012.0,q101.0_s001.0,q103.0_s003.0,q104.0_s002.0,q104.0_s005.0,q109.0_s006.0,q109.0_s008.0,q109.0_s013.0,q113.0_s010.0,q119.0_s005.0,q120.0_s006.0,q120.0_s008.0,q125.0_s019.0,q126.0_s017.0,q126.0_s027.0,q126.0_s043.0,q126.0_s057.0,q127.0_s002.0,q127.0_s004.0,q127.0_s007.0,q127.0_s010.0,q127.0_s012.0,q127.0_s015.0,q127.0_s016.0,q127.0_s018.0,q127.0_s021.0,q127.0_s022.0,q127.0_s030.0,q127.0_s032.0,q127.0_s034.0,q127.0_s036.0
"""
def go_baby(projects, steps=None, shotnames=None,
            do_scan=DO_SCAN, do_thumbnails=DO_THUMBNAILS,
            metadata = None):
	tm = time.time()
	found_versions = []
	if do_scan:
		for projectname in projects:
			#project = resolve('Project', projectname)
			for step in steps:
				print '\n\n'
				print '-'*80
				#if shotnames:
				# dont use resolve; it fires separate queries for each entry
				##shots = resolve('Shot', shotnames, project=project,
				##                joinedload=['versions'])
				shotquery = m.Shot.query(joinedload=['versions','sequence'])\
			        .filter(m.Shot.projectname==projectname)
				if shotnames:
					shotquery = shotquery.filter(m.Shot.code.in_(shotnames))
				shots = shotquery.all()

				print 'Search %s for %s versions in %s' % (projectname, step, ', '.join(shotnames))
				for shot in shots:
					found_versions.extend(
				        scan.scan_shot(None, shot, step, metadata=metadata))

	for v in scan.NEW_FUCKSHITTERS:
		print v.id, v.code, str(v.newest)

	if do_thumbnails:
		for project in projects:
			print '\n\nGENERATE THUMBNAILS AND FILMSTRIPS'
			import qshot.gui.thumbnail.filmstrip as filmstrip
			if found_versions:
				filmstrip.do_filmstrip_lalala(project, refresh=REFRESH_THUMBNAIL,
				                              versions=found_versions)

	# cleanup.shot_set_thumbnail(projects) dont remember how this works
	print 'FINISHED SCANNING FOR VERSIONS RENDERS IN %i SECONDS' % (time.time()-tm)

##if __name__=='__main__':
##	go_baby(['rulletrappen'], ['anim', 'light', 'render'])

"""

knutsen render q002.0_s003.0 {'single_frame': '', 'ass_id': 23033, 'projectname': 'knutsen', 'render_id': 23033, 'version': 'TEST_JO_DELETE', 'shotname': u'q002.0_s003.0', 'gallery': False}
"""

if __name__=='__main__':
	# kongsberg light,comp q001.0_s001.0
	# knutsen render q059.0_s001.0
	# solan2 comp q009.0_s013.5
	# qube
	#knutsen render q049.0_s005.0 "{'single_frame': '', 'ass_id': 96175, 'projectname': 'knutsen', 'single_frame_layer': False, 'render_id': 96175, 'version': 'v003', 'shotname': u'q049.0_s005.0', 'gallery': False}"

	tm = time.time()
	metadata = None
	args = sys.argv
	if len(args)==3:
		projects, steps = args[1:3]
		shots = ''
	if len(args)>5:
		projects, steps, shots = args[1:4]
##		fuck = ''
##		for x in args[4:]:
##			if x==',':
##				fuck += "'',"
##			elif x.endswith(','):
##				fuck += "'%s'," % x[:-1]
##			elif x.endswith(':'):
##				fuck += "'%s': " % x[:-1]
##			else:
##				fuck += x
##		print fuck
##		print eval(fuck)
##		metadata = ' '.join(sys.argv[4:])

	elif len(args)==5:
		projects, steps, shots, metadata = sys.argv[1:]
		try:
			metadata = eval(metadata)
		except:
			pass
	elif len(args)==4:
		projects, steps, shots = sys.argv[1:]
	elif len(args)==3:
		projects, steps = sys.argv[1:]
		shots = ''
	else:
		raise ValueError('No project specified')

	projects = projects.split(',')
	steps = steps and steps.split(',')
	shotnames = shots.replace(' ','').split(',')
	if shotnames == ['']:
		shotnames = []

	if metadata and len(shotnames)>1:
		print 'WARNING: Metadata shouldnt be passsed with multiple shots'

	go_baby(projects, steps, shotnames, metadata=metadata)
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

##	#versions_anim = scan.main('knutsen',  'anim',  shotname='q001.0_s001.0')
##	versions_light = scan.main('kongsberg', 'light', shotnames='q001.0_s001.0')
##	versions_comp = main('kongsberg', 'comp', shotnames='q001.0_s001.0')

	print('Did whole thing in %i seconds' % (time.time()-TM))
	print __file__