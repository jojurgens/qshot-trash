import sys, time
# ------------------------------------------------------------------------------
# set sys.path
import os, imp, time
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
				seqs = m.Sequence.find(m.Sequence.projectname=='solan2')
				DID_SEQ = []
				for seq in seqs:
					shotquery = m.Shot.query(joinedload=['versions','sequence'])\
					    .filter(m.Shot.sequence==seq)
					#if shotnames:
					#	shotquery = shotquery.filter(m.Shot.code.in_(shotnames))
					shots = shotquery.all()

					print 'Search %s for %s versions on %i shots' % \
						  (projectname, step, len(shots))
					for shot in shots:
						#try:
						found_versions.extend(
					        scan.scan_shot(None, shot, step, metadata=metadata))
						#except Exception as err:
						#	print '****************************FUCKFAIL 1', shot, repr(err)
					DID_SEQ.append(seq.code)
	for v in scan.NEW_FUCKSHITTERS:
		print v.id, v.code, str(v.newest)

	print 'FINISHED SCANNING FOR VERSIONS RENDERS IN %i SECONDS' % (time.time()-tm)
	tm = time.time()
	if do_thumbnails:
		for project in projects:
			print '\n\nGENERATE THUMBNAILS AND FILMSTRIPS'
			import qshot.gui.thumbnail.filmstrip as filmstrip
			if found_versions:
				filmstrip.do_filmstrip_lalala(project, refresh=REFRESH_THUMBNAIL,
				                              versions=found_versions)

		# cleanup.shot_set_thumbnail(projects) dont remember how this works
		print 'DID THUMBNAILS IN %i SECONDS' % (time.time()-tm)


##import subprocess
##def scan_movies(self, *x):
##	from qshot import Path
##	cmd = 'C:/Python26/python.exe ' + qshot.rootdir + '/api/movie.py ' + self.config_page['projectname']
##	process = subprocess.Popen(cmd)
##	process.communicate()
##
##def convert_quicktimes(self, *x):
##	from qshot import Path
##	cmd = (r'C:\Python26\python.exe '
##           r'c:\qvisten_pipeline\qshot_beta\qshot\apps\export_shots_to_mov\export_shots_to_mov_command.py %s')\
##        % self.config_page['projectname']
##	bat = Path().tempfile(suffix='.bat').write(cmd)
##	print cmd
##	print bat
##	bat.startfile()


if __name__=='__main__':
	from qshot.sql.helpers import execute
	#shotnames = execute('SELECT code from Shot WHERE projectname="solan2" and retired=0')
	go_baby(['solan2'], ['comp'], None)
##	while 1:
##		try:
##			tm = time.time()
##			go_baby(['solan2'], ['comp'], SHOTNAMES)
##
##			import qshot
##			import subprocess
##			from qshot import Path
##
##			cmd = 'C:/Python26/python.exe ' + qshot.rootdir + '/api/movie.py solan2'
##			process = subprocess.Popen(cmd)
##			process.communicate()
##			print 'UPDATED MOVIES'
##
##			cmd = (r'C:\Python26\python.exe '
##				   r'c:\qvisten_pipeline\qshot_beta_schmeta\qshot\apps\export_shots_to_mov\export_shots_to_mov_command.py knutsen')
##			process = subprocess.Popen(cmd)
##			process.communicate()
##			print 'DONE - %i sec' % (time.time()-tm)
##			time.sleep(600)
##		except Exception as err:
##			print '****************************FUCKFAIL 666', repr(err)
##			time.sleep(60)

##	print 'UPDATE MOVIES DONE'
##	process = subprocess.Popen(cmd, shell=True,
##	                           stdout=subprocess.PIPE,
##	                           stderr=subprocess.STDOUT)
##	i = 0
##	while i < 1000000:
##		i += 1
##		stdout = process.stdout.readline().strip()
##		stderr = process.stderr.readline().strip()
##		if stdout:
##			print stdout
##		else:
##			stdout
##		if stderr:
##			print ' FAILWHALE!', stderr
##	#process.communicate()

##	cmd = (r'C:\Python26\python.exe '
##		   r'c:\qvisten_pipeline\qshot_beta_schmeta\qshot\apps\export_shots_to_mov\export_shots_to_mov_command.py knutsen')
##	#process = subprocess.Popen(cmd)
##	#process.communicate()
##	os.system(cmd)
##	print 'DONE'




"""

MORE THAN ONE

 (Shot(code='q004.0_s034.0', id=22539),
 (Shot(code='q004.0_s039.0', id=22544),
 (Shot(code='q006.0_s008.2', id=24399),
 (Shot(code='q007.0_s001.0', id=22632),
 (Shot(code='q009.0_s003.0', id=22041),
 (Shot(code='q009.0_s012.0', id=22050),
 (Shot(code='q009.0_s013.0', id=23974),
 (Shot(code='q009.0_s016.0', id=22054),
 (Shot(code='q009.0_s022.0', id=22060),
 (Shot(code='q010.0_s001.5', id=23401),
 (Shot(code='q011.0_s012.0', id=21830),
 (Shot(code='q013.0_s006.1', id=23909),
 (Shot(code='q016.0_s004.0', id=21708),
 (Shot(code='q017.0_s003.0', id=22074),
 (Shot(code='q019.0_s003.0', id=22084),
 (Shot(code='q020.0_s002.0', id=22236),
 (Shot(code='q020.0_s008.0', id=22242),
 (Shot(code='q022.0_s004.0', id=21723),
 (Shot(code='q025.0_s001.0', id=21730),
 (Shot(code='q027.0_s014.0', id=23522),
 (Shot(code='q027.0_s019.0', id=23527),
 (Shot(code='q027.0_s022.0', id=23530),
 (Shot(code='q027.0_s025.0', id=23533),
 (Shot(code='q036.0_s013.0', id=21761),
 (Shot(code='q036.0_s035.0', id=21783),
 (Shot(code='q039.0_s003.0', id=21735),
 (Shot(code='q040.0_s005.0', id=21741),
 (Shot(code='q040.0_s006.0', id=21742),
 (Shot(code='q041.0_s003.0', id=21748),
 (Shot(code='q042.0_s016.0', id=22959),
 (Shot(code='q043.0_s002.0', id=22015),
 (Shot(code='q046.0_s001.0', id=23333),
 (Shot(code='q046.0_s004.0', id=23336),
 (Shot(code='q046.0_s006.0', id=23338),
 (Shot(code='q046.0_s007.0', id=23339),
 (Shot(code='q051.0_s002.2', id=24388),
 (Shot(code='q051.0_s004.0', id=22109),
 (Shot(code='q053.0_s001.0', id=22723),
 (Shot(code='q053.0_s004.0', id=22726),
 (Shot(code='q054.0_s002.0', id=23102),
 (Shot(code='q054.5_s001.0', id=22974),
 (Shot(code='q055.0_s009.0', id=22984),
 (Shot(code='q057.0_s002.0', id=22995),
 (Shot(code='q058.0_s001.0', id=21195),
 (Shot(code='q059.0_s004.0', id=23003),
 (Shot(code='q059.0_s009.0', id=23008),
 (Shot(code='q065.0_s006.0', id=22436),
 (Shot(code='q065.0_s010.0', id=22440),
 (Shot(code='q065.0_s011.0', id=22441),
 (Shot(code='q071.0_s004.0', id=22445),
 (Shot(code='q071.0_s008.0', id=22449),
 (Shot(code='q071.0_s010.0', id=22451),
 (Shot(code='q071.0_s012.0', id=22453),
 (Shot(code='q071.0_s025.0', id=22466),
 (Shot(code='q071.0_s026.0', id=22467),
 (Shot(code='q072.0_s001.0', id=22194),
 (Shot(code='q072.0_s001.1', id=23922),
 (Shot(code='q073.0_s002.0', id=22196),
 (Shot(code='q074.0_s001.0', id=22198),
 (Shot(code='q076.0_s001.0', id=22201),
 (Shot(code='q076.5_s001.0', id=23014),
 (Shot(code='q076.5_s002.0', id=23015),
 (Shot(code='q078.0_s004.0', id=23023),
 (Shot(code='q078.0_s005.0', id=23024),
 (Shot(code='q078.5_s000.7', id=24203),
 (Shot(code='q079.0_s002.0', id=23029),
 (Shot(code='q079.0_s003.0', id=23030),
 (Shot(code='q080.0_s006.0', id=23111),
 (Shot(code='q080.0_s007.0', id=23112),
 (Shot(code='q082.0_s002.0', id=23166),
 (Shot(code='q082.0_s002.2', id=24457),
 (Shot(code='q082.0_s004.0', id=23168),
 (Shot(code='q082.0_s009.0', id=23173),
 (Shot(code='q084.0_s005.0', id=23048),
 (Shot(code='q089.0_s002.0', id=22423),
 (Shot(code='q089.0_s004.0', id=22425),
 (Shot(code='q089.0_s006.0', id=22427),
 (Shot(code='q090.0_s002.0', id=22729),
 (Shot(code='q091.0_s010.0', id=22573),
 (Shot(code='q092.0_s014.0', id=23452),
 (Shot(code='q092.0_s028.0', id=24243),
 (Shot(code='q092.0_s029.0', id=24244),
 (Shot(code='q095.0_s002.0', id=23056),
 (Shot(code='q098.0_s001.5', id=24248),
 (Shot(code='q098.0_s004.0', id=22739),
 (Shot(code='q098.0_s006.0', id=22741),
 (Shot(code='q098.0_s018.0', id=22753),
 (Shot(code='q098.0_s019.0', id=22754),
 (Shot(code='q100.0_s001.0', id=23067),
 (Shot(code='q100.0_s004.0', id=23070),
 (Shot(code='q100.0_s007.0', id=23073),
 (Shot(code='q100.0_s010.0', id=23076),
 (Shot(code='q100.0_s011.0', id=23077),
 (Shot(code='q100.0_s012.0', id=23078),
 (Shot(code='q101.0_s001.0', id=23079),
 (Shot(code='q103.0_s001.0', id=23117),
 (Shot(code='q104.0_s005.0', id=23125),
 (Shot(code='q106.0_s012.0', id=23142),
 (Shot(code='q109.0_s002.0', id=23148),
 (Shot(code='q109.0_s006.0', id=23152),
 (Shot(code='q109.0_s007.0', id=23153),
 (Shot(code='q109.0_s008.0', id=23154),
 (Shot(code='q109.0_s013.0', id=23159),
 (Shot(code='q110.0_s001.1', id=23930),
 (Shot(code='q113.0_s010.0', id=21456),
 (Shot(code='q119.0_s005.0', id=23089),
 (Shot(code='q120.0_s002.0', id=23093),
 (Shot(code='q120.0_s006.0', id=23097),
 (Shot(code='q120.0_s008.0', id=23099),
 (Shot(code='q122.0_s005.0', id=23190),
 (Shot(code='q125.0_s019.0', id=23554),
 (Shot(code='q126.0_s001.0', id=23256),
 (Shot(code='q126.0_s003.0', id=23258),
 (Shot(code='q126.0_s009.0', id=23264),
 (Shot(code='q126.0_s017.0', id=23272),
 (Shot(code='q126.0_s023.0', id=23278),
 (Shot(code='q126.0_s025.0', id=23280),
 (Shot(code='q126.0_s027.0', id=23282),
 (Shot(code='q126.0_s030.0', id=23285),
 (Shot(code='q126.0_s043.0', id=23298),
 (Shot(code='q126.0_s044.0', id=23299),
 (Shot(code='q126.0_s051.0', id=23306),
 (Shot(code='q126.0_s057.0', id=23312),
 (Shot(code='q126.0_s059.0', id=23314),
 (Shot(code='q126.0_s067.0', id=23322),
 (Shot(code='q127.0_s002.0', id=23204),
 (Shot(code='q127.0_s004.0', id=23206),
 (Shot(code='q127.0_s007.0', id=23209),
 (Shot(code='q127.0_s010.0', id=23212),
 (Shot(code='q127.0_s011.0', id=23213),
 (Shot(code='q127.0_s012.0', id=23214),
 (Shot(code='q127.0_s013.0', id=23215),
 (Shot(code='q127.0_s016.0', id=23218),
 (Shot(code='q127.0_s018.0', id=23220),
 (Shot(code='q127.0_s019.0', id=23221),
 (Shot(code='q127.0_s022.0', id=23224),
 (Shot(code='q127.0_s030.0', id=23232),
 (Shot(code='q127.0_s032.0', id=23234),
 (Shot(code='q127.0_s034.0', id=23236),
 (Shot(code='q127.0_s036.0', id=23238),
 (Shot(code='q127.0_s037.0', id=24363),
 (Shot(code='q127.0_s038.0', id=24364),
 (Shot(code='q200.0_s001.0', id=23835),
[(Shot(code='q004.0_s050.0', id=22555),

"""