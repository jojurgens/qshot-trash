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

	if do_thumbnails:
		for project in projects:
			print '\n\nGENERATE THUMBNAILS AND FILMSTRIPS'
			import qshot.gui.thumbnail.filmstrip as filmstrip
			if found_versions:
				filmstrip.do_filmstrip_lalala(project, refresh=REFRESH_THUMBNAIL,
				                              versions=found_versions)

	# cleanup.shot_set_thumbnail(projects) dont remember how this works
	print 'FINISHED SCANNING FOR VERSIONS RENDERS IN %i SECONDS' % (time.time()-tm)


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
