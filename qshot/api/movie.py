import os,sys,time
# ------------------------------------------------------------------------------
if __name__=='__main__':
	import imp; x = os.path.dirname(__file__)
	while os.path.basename(x) != 'qshot': x = os.path.dirname(x)
	imp.load_module('startup', *imp.find_module('startup', [x])).startup()
	del(x,imp)
# ------------------------------------------------------------------------------

__all__ = ['create_or_update','set_movie_info','find_outdated_movies']

import datetime as dt
NOW = dt.datetime.now()
import qshot
import db
from qshot import Path
from qshot.sql.model import Shot, Movie, Sequence, Version, or_
import _all as api
from qshot.programs.dragon.paths import get_paths



def create_or_update(entity, step='', moviefile='', is_master=False, commit=True):
	if not moviefile:
		raise ValueError('not step or not moviefile')
	import qshot.api as api # avoid circular
	entity = api.resolve(entity['entity_type'], entity, precommit=False) # SLOW SLOW SLOW
	moviefile = Path(moviefile).fslash
	movie = None
	result = ''

	# Match by step and path to movies that have already been registered
	# on this shot. If we find a match, we'll just update file size and date;
	# otherwise, we create a new record
	for mov in entity.movies:
		if mov.step==step and mov.path_base==moviefile:
			movie = mov
			break

	if not movie:
		# Create movie entry if it doesn't exist. If it does, we'll only update
		# the date and size below
		movie = Movie(moviefile.stem,
		              step = step,
		              link_type = entity.entity_type,
		              path_base = moviefile,
		              project_id = entity.project_id)
		print 'CREATE MOVIE ENTRY', movie
		movie.add_to_session()
		movie.NEW = True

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
	if entity.projectname in ('solan2','hakkebakke'):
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
		shotname = mov.name[:13].replace('-','.')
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


def scan_movies(projectname, master_only=None):
	import time
	tm = TM = time.time()
	master_only = master_only or projectname != 'knutsen'
	# todo: join along path; shot.movies
	print 'Fetching %s shots from database' % projectname
	seqs = api.find('Sequence', project=projectname)#, code='q001.0')

	# hack until we have join along path
	project = api.find_one('Project', code=projectname)
	steps = project.get_steps('Shot', True)
	shots = seqs.fetch_shots()
	versions = shots.fetch_versions()
	movies = shots.fetch_movies()

	MOVIES = []
	NOT_MASTER = []
	RECORDS_new = []
	RECORDS_update = []
	RECORDS_same = []
	ORPHANS = []
	y = 1
	for seq in seqs:
		_scan_moviedir(seq, steps, master_only, NOT_MASTER, MOVIES, ORPHANS) # separate _scan_moviedir merge down to 2.6
	print 'Found %i movies in %s sec' % (len(MOVIES), round(time.time()-tm, 3))

	# --------------------------------------------------------------------------
	# got all new movies, now update or create database records

	# resolve shots *should do all of this with api; not sqlalchemy
	shot_ids = [x[0].id for x in MOVIES]

	# FUCK ME ON RESOLVE - does query for every goddamn id in list
	#db_shots = api.resolve('Shot', shot_ids, joinedload=['versions'])
	db_shots = Shot.find(Shot.id.in_(shot_ids), joinedload=['versions','movies'])
	db_shots = dict((s.id, s) for s in db_shots)
	tm = time.time()
	previous_commit = 0
	for i, (shot, step, mov, is_master) in enumerate(MOVIES):
		shot = db_shots[shot.id] # todo: Avoid having to fetch ALL shot records etc -
		movie = create_or_update(shot, step, mov, is_master, commit=False)
		if movie.NEW:
			RECORDS_new.append(movie)
		else:
			RECORDS_update.append(movie)
		if i % 100 == 0:
			Shot.commit()
			previous_commit = len(RECORDS_new)

	print 'Updated shit in %s sec' % round(time.time()-tm, 3)
	tm = time.time()
	Shot.commit()
	print 'Comitted shit in %s sec' % round(time.time()-tm, 3)
	print 'Finished whole thing in %s sec' % round(time.time()-TM, 3)
	print

	return {'new': RECORDS_new,
	        'updated': RECORDS_update,
	        'unchanged': None,
	        'orphans': ORPHANS}


def _scan_moviedir(seq, steps, master_only, NOT_MASTER, MOVIES, ORPHANS):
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
			shotname = mov.stem[:13]
			shot = seqshots.get(shotname)
			if shot:
				is_master = mov.stem == '%s_%s' % (shotname, step) # master does not have version number in name - eg s001_comp.mov; not s001_comp_v001.mov
				if master_only and not is_master:
					NOT_MASTER.append([shot, step, mov, True])
				else:
					MOVIES.append([shot, step, mov, is_master])
			else:
				ORPHANS.append((seq.code, mov))


def set_movie_info(movies, commit=100):
	if not movies:
		return
	if not isinstance(movies, (list,set,tuple)):
		movies = [movies]
	import qshot.lib.video as video
	for i, movie in enumerate(movies):
		#try:
		info = video.MediaInfo(movie['path_base'])
		print 'MediaInfo %i of %i: %s' % (i+1, len(movies), movie.path_base)
		#except:
		#	continue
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
def _sync_movies_versions(projectname, step=qshot.NO_VALUE):
	"""Hack to set version on movie and movie_path on version"""
	movie_step = step
##	SOLAN_HACK = step in ('denoise','cleanup')
##	if SOLAN_HACK: # special solan2 hackety
##		movie_step = 'comp'

	# This doesn't really make sense on Hakkebakke, because reasons:
	"""
	_DECLARATIVE = True
	def sync_movies_versions(projectname, step=qshot.NO_VALUE):
	    tm = time.time()
	    versions = api.find('Version', shotname='q001.0_s001.0',
	                        projectname=projectname, step='comp').execute2()
	    print 'Found %i versions in %i sec' % (len(versions), round(time.time()-tm, 3))
	    tm = time.time()
	    movies   = api.find('Movie', shotname='q001.0_s001.0',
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
	versions = api.find('Version', projectname=projectname, step=step).execute2()
	print 'Found %i versions in %i sec' % (len(versions), round(time.time()-tm, 3))
	tm = time.time()
	movies   = api.find('Movie',   projectname=projectname, step=movie_step)
	print 'Found %i movies in %i sec' % (len(versions), round(time.time()-tm, 3))

	moviedict = dict((x['code'], x) for x in movies)
	versiondict = dict((x['code'], x) for x in versions)
	versions_matched = {}
	versions_orphans = {}
	movie_matched = {}
	movie_orphans = {}


# special solan2 hackety
##	if SOLAN_HACK:
##		for v in versions:
##			if v.code.startswith('q2') or v.code.startswith('q6'):
##				continue
##			code = v['code'][:13] + '_comp'
##			if code in moviedict:
##				movie_matched[code] = moviedict[code], v
##			else:
##				movie_orphans[code] = v
##	else:
	if 1:
		for mov in movies:
			code = mov['code']
			if projectname=='solan2':
				if step == 'animatic':
					continue
				elif step == 'shoot':
					# silly dragon take names discrepancy
					code = code[:13].replace('-','.') + code[13:].replace('-','_')+'_shoot'
				elif step == 'denoise':
					code = mov['shotname'] + '_comp_v001'
				elif step == 'comp':
					if mov['shotname'] in [u'q009.0_s013.5', u'q020.0_s002.0',
					                       u'q043.0_s002.0','q003.0_s001.0']:
						# v002 v003 shots
						continue
					else:
						code += '_v001'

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
			#if mov['version_id']:
			#if ver['step']=='comp' and step in ('denoise','cleanup'):
##			if step in ('denoise','cleanup'):
##				# On Solan, while no comp exists, we just use the denoise or cleanup
##				# version as source for the comp movie. So do not set the version on
##				# movies to either denoise or cleanup, since we dont know if it's based
##				# on the denoise, cleanup or comp version
##				pass
##			else:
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
	import _all as api

	updates = []
	movies = api.find('Movie')#, seqname='q002.0', projectname='solan2')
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


	api.db.batch_update('Movie', updates,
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
		if 'solan' in projectname or 'solan' in projectname:
			_batch_update_solan()
			movs = Movie.find(Movie._info==None,
			                  or_(Movie.info_date==None,
			                      Movie.info_date < Movie.file_date),
			                  Movie.projectname=='solan2')
		else:
			scan_movies(projectname)
			movs = Movie.query().filter(or_(Movie._info==None,
			                                Movie.info_date==None,
			                                Movie.info_date < Movie.file_date),
			                            Movie.projectname==projectname).all()
##			movs2 = api.find('Movie', [['info', 'is', None],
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
