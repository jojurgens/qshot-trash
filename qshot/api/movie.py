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
import datetime as dt
NOW = dt.datetime.now()

from qshot import Path
from qshot.sql.model import Shot, Movie, Sequence, Version, or_
from qshot.api._base import resolve
from qshot.programs.dragon.paths import get_paths


def create_if(entity, step='', moviefile='', commit=True):
	if not moviefile:
		raise ValueError('not step or not moviefile')

	entity = resolve(entity['entity_type'], entity)
	moviefile = Path(moviefile).fslash
	movie = None
	result = ''

	for m in entity.movies:
		if m.step==step and m.path_base==moviefile:
			movie = m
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
		movie.date = moviefile.modified().datetime
		movie.size_bytes = moviefile.size_bytes()
		movie.exists = True
	else:
		movie.exists = False

	if movie.date:
		movie.age = (NOW - movie.date).days

	# copy thumbnail from matching version
	if entity.projectname=='solan2':
		if step=='comp':
			step_versions = [v for v in entity.versions if v.step in ('denoise','cleanup','comp') and v.master]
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

	if commit:
		movie.commit()
	return movie

def batch_update_solan():
	shoot_movs_files = Path(r'C:\QVISTEN\solan2\editorial\bins\shoot').files('*mp4')
	shoot_movs = {}
	for mov in shoot_movs_files:
		shotname = mov.name[:13].replace('-','.')
		shoot_movs.setdefault(shotname, [])
		shoot_movs[shotname].append(mov)

	shots = Shot.find(Shot.projectname=='solan2',
	                  joinedload=['sequence','versions'])
	#versions = Version.find(Version.projectname=='solan2',
	#                        joinedload=['shot'])

	MOVIES = []
	for s in shots:
		takepaths = get_paths(s)
		animatic_path = Path(('C:/qvisten/solan2/editorial/sequences/%s/shots/'
		                      'animatic/%s_animatic_v001.mov') % (s.seqname, s.code))
		comp_path = Path('C:/qvisten/solan2/editorial/sequences/%s/shots/comp/%s_comp.mov'\
		                 % (s.seqname, s.code))
		#MOVIES.append(create_if(s, 'animatic', animatic_path))
		if animatic_path.exists():
			MOVIES.append(create_if(s, 'animatic', animatic_path))
		if comp_path.exists():
			MOVIES.append(create_if(s, 'comp', comp_path))
		if s.code in shoot_movs:
			for mov in shoot_movs[s.code]:
				MOVIES.append(create_if(s, 'shoot', mov))



def batch_update_knutsen():
	import time
	tm = TM = time.time()
	# todo: join along path; shot.movies
	seqs = Sequence.find(Sequence.projectname=='knutsen',
	                     #Sequence.code=='q002.5',
	                     joinedload=['shots'])
	# hack until we have join along path
	shots = Shot.find(Shot.projectname=='knutsen',
	                  #Shot.seqname=='q002.5',
	                  joinedload=['movies','versions'])
	path_template = r"N:\knutsen\editorial\sequences\%s\shots"#\{shotname}_{step}_v%03d.mov"
	MOVIES = []
	RECORDS_new = []
	RECORDS_update = []
	RECORDS_same = []
	ORPHANS = []
	for seq in seqs:
		seqshots = dict((s.code, s) for s in seq.shots)
		seqmov_dir = Path(path_template % seq.code)
		if not seqmov_dir.exists():
			continue
		for mov in seqmov_dir.walk('*.mov'):
			step = mov.parent.stem
			if step not in ('layout','block','anim','sim','comp','render'):
				#ORPHANS.append((seq.code, mov))
				#continue
				step = None
			shotname = mov.stem[:13]
			shot = seqshots.get(shotname)
			if shot:
				#seqshots[shotname]['step_movs'].setdefault(step, [])
				#seqshots[shotname]['step_movs'][step].append(mov)
				if not step or not mov:
					step
					continue
				MOVIES.append([shot, step, mov])
			else:
				ORPHANS.append((seq.code, mov))
	print 'Found %i movies in %s sec' % (len(MOVIES), round(time.time()-tm, 3))
	tm = time.time()

	for i, (shot, step, mov) in enumerate(MOVIES):
		movie = create_if(shot, step, mov, False)
		if movie.NEW:
			RECORDS_new.append(movie)
		else:
			RECORDS_update.append(movie)
		if i % 100 == 0:
			Shot.commit()
	Shot.commit()

	print 'Updated shit in %s sec' % round(time.time()-tm, 3)
	tm = time.time()
	Sequence.commit()
	print 'Comitted shit in %s sec' % round(time.time()-tm, 3)
	print 'Finished whole thing in %s sec' % round(time.time()-TM, 3)
	print

	return {'new': RECORDS_new,
	        'updated': RECORDS_update,
	        'unchanged': None,
	        'orphans': ORPHANS}

def set_movie_info(movies, commit=100):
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

if __name__=='__main__':
	batch_update_solan()
	batch_update_knutsen()
	movs = Movie.find(Movie._info==None,
	                  or_(Movie.info_date==None,
	                      Movie.info_date < Movie.date))
	print 'Set info on %i movies' % len(movs)
	set_movie_info(movs)