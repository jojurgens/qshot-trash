from __future__ import print_function
import time
from qshot import Path
import qshot.sql.helpers as sqh
import qshot.sql.model as m
import qshot.sql.events
import qshot.api as api

##SKIP_PROJECTS = SELECT COUNT(projectname), projectname FROM task GROUP BY projectname
SKIP_PROJECTS = ()
##('pelle2 solan knerten_02 knerten_03 big_buck_bunny dmt assetlib_demo '
##                 'hakkebakke_pilot '
##                 'pelle2_animatic1 stratos_madcon fjordland_alver coop_bygg_truck '
##                 'coop_bygg_container kongsberg hunderfossen_felleskjopet hydro_seeds '
##                 'jotun matrevolusjon elkjop_2010_jul pombar_2010_watermonster').split(' ')

TIMING = {}

def timing(func):
	def wrapper(*args, **kwargs):
		name = str(func).split(' ')[1]
		tm = time.time()
		result = func(*args, **kwargs)
		TIMING[(name, args)] = round(time.time()-tm, 3)
		print('%s: %s seconds' % (name, round(time.time()-tm, 3)))
		return result
	return wrapper


@timing
def cleanup_project_paths():
	def _print(what, key, project, path):
		try:
			print(' '.join([what, key, project.code, path]))
		except:
			print(' '.join([what, key, str(project.id)]))

	projects = m.Project.find()
	for pr in projects:
##		if pr.path_online:
##			pr.path_offline = pr.path_online
##			pr.path_online = None
##		pr.path_offline_exists = pr.path_online_exists
##		pr.path_online_exists = None
##		continue

		for key in ('root',):#'movie', 'online', 'offline', 'root'):
			path = pr['path_'+key]
			if path and path.startswith('//'):
				pr['path_'+key] = path.replace('/','\\')
			path = Path(path)

			if path in (None, '', '.'):
				#_print('nada',key,pr, path)
				if pr['path_'+key+'_exists'] is not None:
					_print('nada',key,pr, path)
					pr['path_'+key+'_exists'] = None

			elif path.exists():
				if not pr['path_'+key+'_exists']:
					_print('exists',key,pr, path)
					pr['path_'+key+'_exists'] = True
			else:
				if pr['path_'+key+'_exists'] is not False:
					_print('missing',key,pr, path)
					pr['path_'+key+'_exists'] = False
	m.Project.commit()

# This was commented out in Qshot 3
def set_shot_thumbnail(projectname, **kwargs):
	def equals(a,b):
		if a in (None,'',{}) and b in (None,'',{}):
			return True
		return a == b
	shots = api._fnd('Shot', projectname=projectname)
	if not len(shots):
		return
	shots.fetch_master_versions()
	for s in shots:
		if not s.version_latest:
			#print 'no version:', s
			continue
		s_thumb = s.thumbnail
		v_thumb = s.version_latest.get('thumbnail', {})
		same = equals(s_thumb.get('thumbnail_path'),
		              v_thumb.get('thumbnail_path'))
		if not same:
			print('\ns:', s.code, s_thumb.get('thumbnail_path'),\
						'\nv:', s.version_latest.code, v_thumb.get('thumbnail_path'))
			s.setattr('_thumbnail', str(v_thumb))
	s.commit(events=False)

def set_movie_outdated(versions=None, check_exists=True):
	import qshot.projectpaths.version_path as vpath
	#versions = api.execute_query("SELECT id, code, newest, movie_date, movie_outdated, path_movie"
	#							 " FROM Version WHERE path_movie !='' and path_movie IS NOT NULL")
	#for ver in versions:
	#	if not ver['movie_date']:
	#		mov_path = vpath.extract_path(ver, movie=True)
	from qshot.sql.model import Version

	if not versions:
		versions = api.find('Version', [['path_movie', 'is_not', '']])
	for ver in versions:
		mov_path = vpath.extract_path(ver, movie=True)
		if not mov_path.exists():
			print('Missing %s - %s' % (ver.code, mov_path))
			continue
		if not ver['movie_date']:
			ver.setattr('movie_date', mov_path.modified().datetime)
			#print('Set date on %s movie - %s' % (ver.code, ver.movie_date))
		if not ver.newest:
			print('No version newest', ver)
		else:
			ver.movie_outdated = ver.movie_date < ver.newest
			if ver.movie_outdated:
				print('Outdated movie: %s<%s - %s>' % (ver.movie_date, ver.newest, mov_path))
	versions[0].commit()



if __name__=='__main__':
	set_movie_outdated()