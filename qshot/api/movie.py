# ------------------------------------------------------------------------------
# set sys.path
import os, sys, imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)

# ------------------------------------------------------------------------------
import datetime as dt
NOW = dt.datetime.now()
import qshot
from qshot import Path
from qshot.sql.model import Shot, Movie, Sequence, Version, or_
from qshot.api._base import resolve
from qshot.programs.dragon.paths import get_paths


def create_or_update(entity, step='', moviefile='', commit=True):
	if not moviefile:
		raise ValueError('not step or not moviefile')

	entity = resolve(entity['entity_type'], entity, precommit=False) # SLOW SLOW SLOW
	moviefile = Path(moviefile).fslash
	movie = None
	result = ''

	# Match by step and path to movies that have already been registered
	# on this shot. If we find a match, we'll just update file size and date;
	# otherwise, we create a new record
	for mov in entity.movies:
		if mov.step==step and mov.path_base == moviefile:
			movie = mov
			break

	if not movie:
		# Create movie entry if it doesn't exist. If it does, we'll only update
		# the date and size below
		movie = Movie(moviefile.stem,
		              step = step,
		              link_type = entity.entity_type,
		              path_base = moviefile,
		              project = entity.project)
		print 'CREATE MOVIE ENTRY', movie
		movie.add_to_session()
		movie.NEW = True

		if entity.entity_type=='Sequence':
			movie.sequence = entity
		elif entity.entity_type=='Shot':
			movie.sequence = entity.sequence
			movie.shot = entity
	else:
		movie.NEW = False

	if moviefile.exists():
		movie.file_date = moviefile.modified().datetime
		movie.size_bytes = moviefile.size_bytes()
		movie.exists = True
	else:
		movie.exists = False

##	# you stupid twat. probably remove this - unless it's used somewhere?
##	if movie.file_date:
##		movie.age = (NOW - movie.file_date).days

	# copy thumbnail from matching version
	_set_thumbnail(entity, step, movie)

	if commit:
		movie.commit()
	return movie

def _set_thumbnail(entity, step, movie):
	if entity.projectname in ('solan2','solan3','hakkebakke'):
		# Comp movie may actually represent the denoise or cleanup, so use
		# thumbnail from whichever Version is available - ************************** JESUS CHRIST THIS IS SLOW!
		if step=='comp':
			step_versions = [v for v in entity.versions
			                 if v.step in ('denoise','cleanup','comp') and v.master]
			if step_versions:
				step_versions = sorted(step_versions, key=lambda v: v.newest)
				movie._thumbnail = step_versions[-1]._thumbnail
		elif step in ('shoot', 'animatic'):
			step_versions = [v for v in entity.versions if v.step == step and v.master]
			if step_versions:
				movie._thumbnail = step_versions[-1]._thumbnail
	else:
		if step=='render':
			step_versions = [v for v in entity.versions if v.code == movie.code]
			if not step_versions:
				step_versions = [v for v in entity.versions if v.step == 'render' and v.master]
				if not step_versions:
					step_versions = [v for v in entity.versions if v.step == 'render']
			step_version = sorted(step_versions, key=lambda v: v.newest)

		else:
			step_versions = [v for v in entity.versions if v.step == step and v.master]
			if not step_versions:
				step_versions = [v for v in entity.versions if v.step == step]
				if not step_versions and step=='block':
					step_versions = [v for v in entity.versions if v.step == 'anim']
		if step_versions:
			movie._thumbnail = step_versions[-1]._thumbnail


def _batch_update_solan():
	shoot_movs_files = Path(r'C:\QVISTEN\solan2\editorial\bins\shoot').files('*mp4')
	shoot_movs = {}
	for mov in shoot_movs_files:
		shotname = mov.name[:13].replace('-','.')# @SHOTNAME_FAIL
		shoot_movs.setdefault(shotname, [])
		shoot_movs[shotname].append(mov)

	shots = Shot.find(Shot.projectname=='solan2',
	                  joinedload=['sequence','versions'])

	MOVIES = []
	for i, s in enumerate(shots):
		takepaths = get_paths(s)
		animatic_path = Path(('C:/qvisten/solan2/editorial/sequences/%s/shots/'
		                      'animatic/%s_animatic_v001.mov') % (s.seqname, s.code))
		comp_path = Path('C:/qvisten/solan2/editorial/sequences/%s/shots/comp/%s_comp.mov'\
		                 % (s.seqname, s.code))
		#MOVIES.append(create_or_update(s, 'animatic', animatic_path))
		print 'Solan %i of %i' % (i+1, len(shots))
		if animatic_path.exists():
			MOVIES.append(create_or_update(s, 'animatic', animatic_path, commit=False))
		if comp_path.exists():
			MOVIES.append(create_or_update(s, 'comp', comp_path, commit=False))
		if s.code in shoot_movs:
			for mov in shoot_movs[s.code]:
				MOVIES.append(create_or_update(s, 'shoot', mov, commit=False))
		if i % 100 == 0:
			Shot.commit()
	Shot.commit()
	return MOVIES


def scan_movies(projectname):
	import time
	tm = TM = time.time()
	# todo: join along path; shot.movies
	print 'Fetching %s shots from database' % projectname
	seqs = Sequence.find(Sequence.projectname==projectname,
	                     Sequence.status != 'omt',
	                     joinedload=['shots'])

	shots = Shot.find(Shot.projectname==projectname,
	                  Shot.status != 'omt',
	                  joinedload=['movies','versions'])
	path_template = shots[0].project.path_root + r"/editorial/sequences/%s/shots"#\{shotname}_{step}_v%03d.mov"
	MOVIES = []
	RECORDS_new = []
	RECORDS_update = []
	RECORDS_same = []
	ORPHANS = []
	y = 1
	for seq in seqs:
		# _scan_moviedir(seq, steps, master_only, NOT_MASTER, MOVIES, ORPHANS) # separate _scan_moviedir merge down to 2.6
		_scan_moviedir(seq, projectname, path_template, MOVIES, ORPHANS)
	print 'Found %i movies in %s sec' % (len(MOVIES), round(time.time()-tm, 3))
	tm = time.time()

	previous_commit = 0
	for i, (shot, step, mov) in enumerate(MOVIES):
		if '_v00' in mov:
			continue
		movie = create_or_update(shot, step, mov, False)
		if movie.NEW:
			RECORDS_new.append(movie)
		else:
			RECORDS_update.append(movie)
		if i % 100 == 0 and len(RECORDS_new) > previous_commit:
			Shot.commit()
			previous_commit = len(RECORDS_new)
	Shot.commit()

	print 'Updated shit in %s sec' % round(time.time()-tm, 3)
	tm = time.time()
	Sequence.commit()
	print 'Comitted shit in %s sec' % round(time.time()-tm, 3)
	print 'Finished whole thing in %s sec' % round(time.time()-TM, 3)
	print

	return {'new':       RECORDS_new,
	        'updated':   RECORDS_update,
	        'unchanged': None,
	        'orphans':   ORPHANS}

def _scan_moviedir(seq, projectname, path_template, MOVIES, ORPHANS):
	#print projectname, seq.code
	seqshots = dict((s.code, s) for s in seq.shots)
	seqmov_dir = Path(path_template % seq.code)
	if not seqmov_dir.exists():
		return

##	movies = [m for m in seqmov_dir.walk('*.mov')]
	for mov in seqmov_dir.walk('*.mov'):
		# cheap hack - we expect mov name to end with step
		step = mov.parent.stem
		if step not in ('animatic', 'shoot', 'layout', 'block',
		                'anim', 'sim','comp','render'): # TODO: project get steps/dbconfig
			ORPHANS.append((seq.code, mov)); continue
			#step = None
			return
		shotname = mov.stem[:13]# @SHOTNAME_FAIL
		shot = seqshots.get(shotname)
		if shot:
##			seqshots[shotname]['step_movs'].setdefault(step, [])
##			seqshots[shotname]['step_movs'][step].append(mov)
			if not step or not mov:
##				step
				continue
			MOVIES.append([shot, step, mov])
		else:
			ORPHANS.append((seq.code, mov))


def set_movie_info(movies, commit=100):
	if not movies:
		return
	if not isinstance(movies, (list,set,tuple)):
		movies = [movies]
	import qshot.lib.video as video
	for i, movie in enumerate(movies):
		try:
			info = video.MediaInfo(movie.path_base)
			print 'MediaInfo %i of %i: %s' % (i+1, len(movies), movie.path_base)
		except:
			continue
		movie._info = unicode(info._info)
		movie.info_date = NOW
		if isinstance(commit, int):
			if i>0 and i % commit == 0:
				Movie.commit()
		elif commit is True:
			Movie.commit()
	Movie.commit()


def _sqa_label_columns(columns, separator='__'):
	labeled = []
	for col in columns:
		name = str(col)
		if separator!='.':
			name = name.replace('.', separator)
		labeled.append(col.label(name))
	return labeled

def find_outdated_movies(projectname, step):
	#.join(Shot, Version)\
	columns = (Movie.id,
	           Movie.code, Version.code,
	           Movie.step, Version.step,
	           Movie.file_date, Version.newest)
	columns = _sqa_label_columns(columns)

	shots = Movie.query(*columns)\
	    .filter(Movie.file_date < Version.newest)\
	    .filter(Movie.shot_id==Shot.id)\
	    .filter(Movie.step==Version.step)\
	    .filter(Shot.id==Version.shot_id)\
	    .group_by(Movie.id)\
	    .order_by(Movie.code)
	shots =  shots.filter(Movie.projectname=='solan2',
	                      Movie.step=='shoot')
	import qshot.sql.helpers as sqh
	sqh.print_query(shots)
	shits = shots.all()


if __name__=='__main__':
	#if 'qshot-dev' in __file__:
	#	find_outdated_movies('solan2', 'comp')
	#if 'qshot-dev' not in __file__:

	# huh, movie.py broke on Carl's machine if Rollbar enabled
	## qshot.attach_rollbar()

	if len(sys.argv)>1:
		projectname = sys.argv[1]
		if 'solan' in projectname:
			_batch_update_solan()
			movs = Movie.find(Movie._info==None,
					          or_(Movie.info_date==None,
					              Movie.info_date < Movie.file_date),
			                  Movie.projectname=='solan2')
		else:
			scan_movies(projectname)
			movs = Movie.query().filter(or_(Movie.info_date==None,
			                                Movie.info_date < Movie.file_date),
			                            Movie.projectname==projectname)
			movs = movs.all()
	else:
		_batch_update_solan()
		scan_movies()
		#print 'Set info on %i movies' % len(movs)
		movs = Movie.find(Movie.projectname==projectname,
		                  or_(Movie.info_date==None,
			                  Movie.info_date < Movie.file_date))

	set_movie_info(movs)
	print 'Done'

	import time
	time.sleep(1)
