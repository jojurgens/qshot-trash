# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
### ------------------------------------------------------------------------------
from qshot.sql.model import Project, Shot, Take
from qshot.config import FEATURE, COMMERCIAL
import qshot.sql.events
qshot.sql.events.NO_EVENTS = True
from qshot import Path


#shots      = Shot.find(Shot.projectname=='solan', joinedload=['versions'])
#takes_no_v = Take.find(Take.projectname=='solan', precommit=False)
takes      = Take.find(Take.projectname=='solan', joinedload=['versions'], precommit=False)
Shot
##takes_no_v
##takes = Take.find(Take.projectname=='solan', joinedload=['versions'])
for s in takes:
	versions = [v for v in s.versions if v._thumbnail]
	if versions:
		#print [t.code for t in animtakes]
		s._thumbnail = versions[0]._thumbnail
##
Take.commit()


##shots = Shot.find(Shot.projectname=='solan', joinedload=['versions'])
##for s in shots:
##	animtakes = [v for v in s.versions if 'anim' in v.code and v._thumbnail]
##	if animtakes:
##		#print [t.code for t in animtakes]
##		s._thumbnail = animtakes[0]._thumbnail
##	elif s.versions:
##		other_takes = [v for v in s.versions if v._thumbnail]
##		s._thumbnail = other_takes[0]._thumbnail
##
##Shot.commit()


##
####if __name__=='__main__':
####
####	TAKES = Take.find()#Take.code.like('q006.0_s002.0%'))
####
####	##for t in TAKES:
####	##	t.seqname = t.shotname.split('_')[0]
####
####	for t in TAKES:
####		pth = (r'N:\solan\solan_askim\grExports\vfx\solan\{seqname}'
####			   r'\shots\{shotname}\plate\{takename_short}\.thumbs'
####			   '\{takename}%i.jpg').format(seqname = t.shotname.split('_')[0],
####			                                shotname = t.shotname,
####			                                takename_short = t.code[14:],
####			                                takename = t.code)
####		if Path(pth % 128).exists():
####			t._thumbnail = str({
####				'thumbnail_path': pth,
####				'thumbnail_sizes': '64,128,240,320,512,720'})
####		else:
####			print 'MISSING', pth
####
####	Take.commit()
####
####	TAKES
##
##import qshot.programs.dragon.scan_scene as scan
##
##def _create_version(project, shot, TAKE, takedata,step,
##                   verbosity=3, start_time=0):
##	import qshot.entities.version.scan_folders4 as scan
##	args = dict(step = step,
##	            render_subdirs = takedata['takedir'],
##	            metadata       = None,
##	            cut_in         = None,
##	            cut_out        = None,
##	            minimum_length = 1,
##	            get_dates      = True,
##	            get_size       = True,
##	            prnt           = True)
##
##	# IMPORTANT: This gives us the *real* frames on disk, not the frames
##	# inside Dragon with virtual, held and hidden frames
##	#_log1(1, 'Look for versions in %s'%takedata['takedir'], verbosity, start_time)
##	versions_on_disk = scan.find_versions_on_disk(**args)
##	#_log1(1, 'Found version (%i files)' % len(file_versions[0].files), verbosity, start_time)
##	if not versions_on_disk:
##		return
##
##	# save versions on current shot
##	args = dict(projectdir = FEATURE+'solan',
##	            versions_on_disk = versions_on_disk,
##	            name    = TAKE.name+'_'+step+'_'+takedata['takedir'].name,
##	            code    = TAKE.code+'_'+step+'_'+takedata['takedir'].name,
##	            layer   = TAKE.layer,
##	            step    = step,
##	            project = project,
##	            shot    = shot,
##	            take    = TAKE,
##	            commit  = False,
##	            db_versions = TAKE.versions,)
##	#_log_dict(2, args, verbosity)
##
##	db_versions_new, db_versions_updated = scan.save_versions(**args)
##
##	db_versions = db_versions_new + db_versions_updated
##	if db_versions_new:
##		for v in db_versions_new:
##			v.add_to_session()
##
##	return db_versions
##
##
##def _create_thumbnail(project, TAKE, db_versions, refresh_thumbnail,
##                      start_time=0, verbosity=3):
##	_log1(1, 'Thumbnail start', verbosity, start_time)
##
##	#thumbnail = db_versions[0].thumbnail
##	# hacky: create thumbnails for each second shot
##
##	#log('%s - %s' % (TAKE.length_real, TAKE.length_real % 24))
##	"""Only create thumbnail on first frame shot, and NOT filmstrip
##	Dragon hangs while this is done, so better to let the animator decide
##	when to do it inside qShot."""
##	if not db_versions[0]._thumbnail or refresh_thumbnail:# or TAKE.length_real > 1:
##		tm = time.time()
##		log('Create thumbnail')
##		filmstrip.do_filmstrip_lalala(project,
##			                          print_= False,
##			                          refresh = True,
##			                          versions = db_versions)
##		log('Created thumbnails in %s seconds' % round(time.time()-tm, 3))
##
##	TAKE._thumbnail = db_versions[0]._thumbnail
##	log('commit TAKE: %s' % (TAKE))
##	TAKE.commit()
##	_log1(1, 'Thumbnail done', verbosity, start_time)
##
##if __name__=='__main__':
##	takes = Take.find(Take.projectname=='solan',
##	                  #Take.code.like('q001.0_s001.0_%'),
##	                  joinedload=['shots'])
##
##	for t in takes:
##		#t.code = t.code.replace('t00','t0')
##		t.name = t.code[14:]
##		shot     = t.shots[0]
##		shotname = shot.code
##		seqname  = shot.seqname
##		takename = t.code[14:]
##		takepath = 'N:/solan/footage/{seqname}/shots/{shotname}/plate/{takename}'.format(**locals())
##		for k1,k2 in [('anim_','animation_'),
##		              ('anim2_','animation2_'),
##		              ('clean','cleanplate'),
##		              ('fg_','fgplate_'),
##		              ('fg2_','fgplate2_'),
##		              ('bg_','bgplate_'),
##		              ('bg2_','bgplate2_')]:
##			takepath = takepath.replace(k1, k2)
##
##		if not Path(takepath).exists():
##			t.status = 'missing'
##			continue
##
##		for v in Path(takepath).dirs('v0*'):
##			step = ['cleanup', 'denoise'][v.name=='v001']
##			_create_version(t.project,
##				            shot,
##				            t,
##				            {'takedir': v},
##			                step)
##
##		import qshot.gui.thumbnail.filmstrip as filmstrip
##		#for v in t.versions:
##		arrsrsr = dict(projectname='solan', versions=t.versions)
##		#filmstrip.do_filmstrip_lalala(**arrsrsr)
####	import subprocess
####	command_args = dict(projectname='solan',
####                        refresh=False,
####                        versions=[v.id for v in t.versions],
####                        print_=True)
####	command = '%s "%s"' % (filmstrip.__file__, str(command_args))
####	#yield db_versions_new + db_versions_updated
####	process = subprocess.Popen(command, shell=True,
####                               stdin=subprocess.PIPE,
####                               stdout=subprocess.PIPE,
####                               stderr=subprocess.STDOUT,
####                               creationflags=0x08000000)
##	Take.commit()
##	takedata
