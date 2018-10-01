__all__ = ['create_or_update', 'find_outdated_movies', 'scan_movies', 'set_movie_info']

import os,sys,time
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

import datetime as dt
NOW = dt.datetime.now()
import qshot
from qshot import Path
from qshot.sql.model import Shot, Movie, Sequence, Version, or_
from qshot.programs.dragon.paths import get_paths
import qshot.projectpaths.resolve_path2 as res

if qshot.debug.API_REORGANIZE:
	from .. import db
	from .. import _base
	from .. find import find, find_one
else:
	import db
	import _all as api
	from _all import find, find_one

def _set_values(record, data):
	changes = {}
	for column, value in data.items():
		old_value = getattr(record, column)
		#if old_value != value:
		if isinstance(value, dt.datetime) and isinstance(old_value, dt.datetime):
			if old_value.strftime('%Y-%m-%d %H.%M.%S') != value.strftime('%Y-%m-%d %H.%M.%S'):
				setattr(record, column, value)
				changes[column] = (old_value, value)
		elif old_value != value:
			setattr(record, column, value)
			changes[column] = (old_value, value)
	#print 'SET VALUES', changes != {}, data['file_exists']
	return changes != {}

def create_or_update(entity, step='', moviefile='', is_master=False, commit=True):
	if not moviefile:
		raise ValueError('not step or not moviefile')
	entity = api.resolve(entity['entity_type'], entity, precommit=qshot._NOCOMMIT)
	moviefile = Path(moviefile).fslash
	movie = None
	result = ''

	for mov in entity.movies:
		if mov.step==step and mov.path_base==moviefile:
			movie = mov
			break

	# Match by step and path to movies that have already been registered
	# on this shot. If we find a match, we'll just update file size and date;
	# otherwise, we create a new record
	updated = False
	if not movie:
		# Create movie entry if it doesn't exist. If it does, we'll only update
		# the date and size below
		movie = Movie(moviefile.stem,
		              step = step,
		              link_type = entity.entity_type,
		              path_base = moviefile,
		              project_id = entity.project_id,
		              projectname = entity.projectname)
		print 'CREATE MOVIE ENTRY', movie
		movie.add_to_session()
		movie.NEW = True
		updated = True

		# set entity name/id explicitely on movie; since entities may eventually be
		# api.Entity instances, not SqlAlchemy records
		if entity.entity_type=='Sequence':
			movie.sequence_id = entity.id
			movie.seqname = entity.code
		elif entity.entity_type=='Shot':
			movie.sequence_id = entity.sequence_id
			movie.seqname = entity.seqname
			movie.shot_id = entity.id
			movie.shotname = entity.code
	else:
		movie.NEW = False

	if moviefile.exists():
		updated = _set_values(movie, {'file_date': moviefile.modified().datetime,
		                              'size_bytes': moviefile.size_bytes(),
		                              'file_exists': True})
	elif movie.file_exists is not False:
		movie.file_exists = False

	if updated:
		# Copy thumbnail from matching version
		_set_thumbnail(entity, step, movie)
		print '   Updated or created database record for %s' % moviefile.stem

	if commit:
		movie.commit()
	return movie, updated

def _set_thumbnail(entity, step, movie):
	##if entity.projectname in ('solan2','hakkebakke'):
	##	# Comp movie may actually represent the denoise or cleanup, so use
	##	# thumbnail from whichever Version is available -
	## ************************** JESUS CHRIST THIS IS SLOW!
	##	if step=='comp':
	##		step_versions = [v for v in entity.versions
	##		                 if v.step in ('denoise','cleanup','comp') and v.master]
	##		if step_versions:
	##			step_versions = sorted(step_versions, key=lambda v: v.newest)
	##			movie._thumbnail = step_versions[-1]._thumbnail
	##	elif step in ('shoot', 'animatic'):
	##		step_versions = [v for v in entity.versions if v.step == step and v.master]
	##		if step_versions:
	##			movie._thumbnail = step_versions[-1]._thumbnail
	if 1:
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
		#MOVIES.append(create_if(s, 'animatic', animatic_path))
		print 'Solan %i of %i' % (i+1, len(shots))
		if animatic_path.exists():
			MOVIES.append(create2_if(s, 'animatic', animatic_path, commit=False))
		if comp_path.exists():
			MOVIES.append(create2_if(s, 'comp', comp_path, commit=False))
		if s.code in shoot_movs:
			for mov in shoot_movs[s.code]:
				MOVIES.append(create2_if(s, 'shoot', mov, commit=False))
		if i % 100 == 0:
			Shot.commit()
	Shot.commit()
	return MOVIES


def scan_movies(projectname, steps, master_only=None, print_=None):
	"""
	Check all movies in editorial folder on given project and with given steps,
	then update database info on modified movies, and add new ones.
	"""
	print locals()
	print_ = True if print_ is None else print_
	import time
	tm = TM = time.time()
	master_only = master_only or projectname != 'knutsen'
	# todo: join along path; shot.movies
	if print_:
		print 'Fetching %s shots from database' % projectname
	seqs = find('Sequence', [['status','is_not','omt'],
	                         ['projectname','is',projectname]])
	if not seqs:
		return
	# hack until we have join along path
	project = find_one('Project', code=projectname)
	shots = seqs.fetch_shots()
	versions = shots.fetch_versions()
	movies = shots.fetch_movies()

	MOVIES = []
	NOT_MASTER = []
	result = {'new':       [],
	          'updated':   [],
	          'unchanged': [],
	          'orphans':   []}
	y = 1
	for seq in seqs:
		_scan_moviedir(seq, steps, master_only, NOT_MASTER, MOVIES, result['orphans']) # separate _scan_moviedir merge down to 2.6
	if print_:
		print 'Found %i movies in %s sec' % (len(MOVIES), round(time.time()-tm, 3))

	# --------------------------------------------------------------------------
	# got all new movies, now update or create database records

	# resolve shots *should do all of this with api; not sqlalchemy
	shot_ids = [x[0].id for x in MOVIES]

	db_shots = Shot.find(Shot.id.in_(shot_ids), joinedload=['movies']) # 'versions',

##	# Avoid thousands of database queries
##	movies = {}
##	for s in db_shots:
##		movies[s.id] = s.movies

	db_shots = dict((s.id, s) for s in db_shots)
	tm = time.time()
	previous_commit = 0
	for i, (shot, step, mov, is_master) in enumerate(MOVIES):
		shot = db_shots[shot.id] # todo: Avoid having to fetch ALL shot records etc -
		print 'Check %i of %i movies: %s' % (i+1, len(MOVIES), mov)
		movie, updated = create_or_update(shot, step, mov, is_master, commit=False)
		if movie.NEW:
			result['new'].append(movie)
		elif updated:
			result['updated'].append(movie)
		else:
			result['unchanged'].append(movie)

		if i % 100 == 0:
			Shot.commit()
			previous_commit = len(result['new'])

	if print_:
		print 'Updated movies in %s sec' % round(time.time()-tm, 3)
		tm = time.time()
	Shot.commit()
	if print_:
		print 'Comitted movies in %s sec' % round(time.time()-tm, 3)
		print 'Finished whole thing in %s sec' % round(time.time()-TM, 3)
		print

	return result


def _scan_moviedir(seq, steps, master_only, NOT_MASTER, MOVIES, ORPHANS):
	# FIXME: In 2.x, we walk seqmov_dir and resolve the steps, here we check each step folder
	if not seq.shots:
		return
	path_template = seq.shots[0].project.path_root + r"/editorial/sequences/%s/shots"#\{shotname}_{step}_v%03d.mov"
	path_template
	seqshots = dict((s.code, s) for s in seq.shots)
	seqmov_dir = Path(path_template % seq.code)
	if not seqmov_dir.exists():
		return

	for step in steps: # step = 'anim'
		stepdir = seqmov_dir / step
		if not stepdir.exists():
			continue
		movs = stepdir.movies()

		for mov in movs: # match movie to shot by partsing the filename
			try:
				shotname = res.shotname(mov)
			except:
				print 'ERROR resolving shotname', mov
				continue
			shot = seqshots.get(shotname)
			if shot:
				is_master = mov.stem == '%s_%s' % (shotname, step) # master does not have version number in name - eg s001_comp.mov; not s001_comp_v001.mov
				if master_only and not is_master:
					NOT_MASTER.append([shot, step, mov, True])
				else:
					MOVIES.append([shot, step, mov, is_master])
			else:
				ORPHANS.append((seq.code, mov))


def set_movie_info(movies, clear=False, commit=100):
	errors = []
	if not movies:
		return
	if not isinstance(movies, (list,set,tuple)):
		movies = [movies]
	import qshot.lib.video as video
	for i, movie in enumerate(movies):
##		if i<646:
##			continue
		if clear:
			movie.status = ''
			movie._info = ''
			movie.info_date = None
		#try:
		info = video.MediaInfo(movie['path_base'])
		print 'MediaInfo %i of %i: %s' % (i+1, len(movies), movie.path_base)
		#except:
		#	continue
		if (info['duration'],info['width']) == ('?','?'):
			errors.append(movie)
			movie.status = 'rej'
			print 'CORRUPT MOVIE: %s (%i)' % (movie.code, movie.id)
			continue

		movie._info = unicode(info._info)
		movie.info_date = NOW
		if isinstance(commit, int):
			if i>0 and i % commit == 0:
				Movie.commit()
		elif commit is True:
			Movie.commit()

	Movie.commit()


def _label_columns(columns, separator='__'):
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
	columns = _label_columns(columns)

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



_DECLARATIVE = True
def _sync_movies_versions(projectname, step=qshot._NO_VALUE):
	"""Hack to set version on movie and movie_path on version"""
	movie_step = step
	# This doesn't really make sense on Hakkebakke, because reasons:

	# On Hakkebakke, while no comp exists, we just use the denoise or cleanup
	# version as source for the comp movie. So do not set the version on
	# movies to either denoise or cleanup, since we dont know if it's based
	# on the denoise, cleanup or comp version
	"""
	_DECLARATIVE = True
	def sync_movies_versions(projectname, step=qshot._NO_VALUE):
	    tm = time.time()
	    versions = find('Version', shotname='q001.0_s001.0',
	                        projectname=projectname, step='comp').execute()
	    print 'Found %i versions in %i sec' % (len(versions), round(time.time()-tm, 3))
	    tm = time.time()
	    movies   = find('Movie', shotname='q001.0_s001.0',
	                        projectname=projectname, step='comp')
	    print 'Found %i movies in %i sec' % (len(versions), round(time.time()-tm, 3))

	    #movies_by_code = dict((x['code'], x) for x in movies)
	    versions_by_shot = dict((v['shotname'], []) for v in versions)
	    for v in versions:
	        if v.step in ('cleanup','denoise','comp'):
	            versions_by_shot[v.shotname].append(v)

	    for mov in movies:
	        mov.shotname, versions_by_shot[mov.shotname]
	"""
	tm = time.time()
	versions = find('Version', projectname=projectname, step=step).execute()
	print 'Found %i versions in %i sec' % (len(versions), round(time.time()-tm, 3))
	tm = time.time()
	movies   = find('Movie',   projectname=projectname, step=movie_step)
	print 'Found %i movies in %i sec' % (len(versions), round(time.time()-tm, 3))

	moviedict = dict((x['code'], x) for x in movies)
	versiondict = dict((x['code'], x) for x in versions)
	versions_matched = {}
	versions_orphans = {}
	movie_matched = {}
	movie_orphans = {}

	if 1:
		for mov in movies:
			code = mov['code']
			if code in versiondict:
				movie_matched[code] = mov, versiondict[code]
			else:
				movie_orphans[code] = mov

	# match versions to movies; in order to set movie_path on version
	for ver in versions:
		code = ver['code']
		if versions[0]['projectname']=='solan2':
			code = code[:13] + '_comp'
		if code in moviedict:
			versions_matched[code] = ver, moviedict[code]
		else:
			versions_orphans[code] = ver

	updates_movie = []
	updates_version = []
	for code, (mov, ver) in movie_matched.items():
		if mov['version_id'] != ver['id']:
			updates_movie.append({'id': mov['id'],
			                      'version_id': ver['id']})
		if ver['movie_path'] != mov['path_base']:
			print ver, mov
			updates_version.append({'id': ver['id'],
			                        'movie_path': mov['path_base']})

	def activity(changes=None, result=None, **kwargs):
		changes

	updates_movie_result   = db.batch_update('Movie', updates_movie,
	                                             declarative=_DECLARATIVE,
	                                             callback=activity, events=False)
	updates_version_result = db.batch_update('Version', updates_version,
	                                             declarative=_DECLARATIVE,
	                                             callback=activity, events=False)

	result= {'Version': {'updates': updates_version, 'result': updates_version_result},
	         'Movie':   {'updates': updates_movie, 'result': updates_movie_result}}
	return result



def _copy_info_lalala():
	updates = []
	movies = find('Movie')#, seqname='q002.0', projectname='solan2')
	for mm in movies:
		info = mm.info
		if info:
			updates.append({'id': mm.id,
			                'width':  info.get('Width','').replace(' ','').replace('pixels',''),
			                'height': info.get('Height','').replace(' ','').replace('pixels',''),
			                'ratio':  info.get('Display aspect ratio',None),
			                'khz':    info.get('Sampling rate','').split(' ')[0]})

	def activity(changes=None, result=None, **kwargs):
		return
##		for res in result['changed'].values():
##			print res['record']
##			for c in res['changes']:
##				try:
##					if isinstance(c['old_value'], basestring):
##						c['old_value'] = u"'%s'" % c['old_value']
##					if isinstance(c['new_value'], basestring):
##						c['new_value'] = u"'%s'" % c['new_value']
##					print "    {column}: {old_value} > {new_value}".format(**c)
##				except:
##					print 'PRINT ERROR'


	db.batch_update('Movie', updates,
	                    declarative=False,
	                    callback=activity,
	                    events=False)


##if __name__=='__main__':
##	_copy_info_lalala()


if __name__=='__main__':
	#if 'qshot-dev' in __file__:
	#	find_outdated_movies('solan2', 'comp')
	#if 'qshot-dev' not in __file__:

	# huh, movie.py broke on Carl's machine if Rollbar enabled
	## qshot.attach_rollbar()

	if len(sys.argv)>1:
		projectname = sys.argv[1]
##		if 'solan' in projectname or 'solan' in projectname:
##			_batch_update_solan()
##			movs = Movie.find(Movie._info==None,
##			                  or_(Movie.info_date==None,
##			                      Movie.info_date < Movie.file_date),
##			                  Movie.projectname=='solan2')
##		else:
		scan_movies(projectname)
		movs = Movie.query().filter(or_(Movie._info==None,
	                                    Movie.info_date==None,
	                                    Movie.info_date < Movie.file_date),
	                                Movie.projectname==projectname).all()
##			movs2 = find('Movie', [['info', 'is', None],
##			                           ['info_date', 'smaller', Movie.file_date],
##			                           )
##	else:
##		#_batch_update_solan()
##		scan_movies()
##		#print 'Set info on %i movies' % len(movs)
##		movs = Movie.find(Movie.projectname==projectname,
##		                  or_(Movie.info_date==None,
##			                  Movie.info_date < Movie.file_date))

	set_movie_info(movs)
	print 'Done'

	import time
	time.sleep(1)
