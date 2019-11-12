import time
# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
startup = imp.load_module('startup', *imp.find_module('startup', [x]))
startup.startup()
del(imp, startup)
# ------------------------------------------------------------------------------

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
		print '%s: %s seconds' % (name, round(time.time()-tm, 3))
		return result
	return wrapper


@timing
def cleanup_project_paths():
	def _print(what, key, project, path):
		try:
			print ' '.join([what, key, project.code, path])
		except:
			print ' '.join([what, key, str(project.id)])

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


def cleanup_assetpaths(projectname, assets=None, commit=True, events=True):
	import qshot.projectpaths.assetpath as asspath1
	import qshot.projectpaths.assetpath2 as asp
	reltv = asp.relative_path

	QGRID_ENTITY_CURRENTVALUE = qshot._QGRID_ENTITY
	qshot._QGRID_ENTITY = True # fuckhack, so this works in gui
	qshot.sql.events.NO_EVENTS2 = not events
	##if assets:
	##	assets = api.resolve_entities2(assets)
	##else:
	assets = api.find('Asset', projectname=projectname)
	ass_by_code = assets.to_dict2()
	MISS = []
	PATHS = []
	#prinxt '\n'.join([a.path_root for a in assets if a.path_root])

	for ass in assets:
		isinstance(ass, api.AssetEntity)
		projectdir = ass.project.path_root
		assname = ass.code
		if assname.endswith('_props'):
			continue # knutsen hack, maybe used on some other movies as well
##
		default_root = asp.ap2_assetdir_from_entity(ass)
		default_root_relative = reltv(projectdir, default_root)
		default_files = asp.ap2_default_files2(ass, 'rig')

		meta = ass.path_meta

		# fuck this - just reset everything
		if ass.path_root in ('', None, default_root, default_root_relative):
			ass.setattr('path_root', '')
			meta.update({'root_exists': default_root.exists(),
				         'root_default': True})
		else:
			print 'root not default', ass, ass.path_root, default_root
			meta.update({'root_exists': Path(ass.path_root).exists(),
				         'root_default': False})

		default_rigfile = default_files['publish'][0]
		default_rigfile_relative = reltv(projectdir, default_files['publish'][0])

		if ass.path_ref in ('', None, default_rigfile, default_rigfile_relative, default_rigfile.name):
			ass.setattr('path_ref', '')
			meta.update({'ref_exists': default_rigfile.exists(),
				         'ref_default': True})
		else:
			print 'ref not default', ass, ass.path_ref, default_rigfile
			meta.update({'ref_exists': Path(ass.path_root).exists(),
				         'ref_default': False})
		ass.setattr('_path_meta', str(meta))
	updates = ass._UPDATES.copy()
	ass.commit()
	return updates

def cleanup_assetpaths__overwrite(projectname, assets=None, assetnames=None, commit=True, events=True):
	import qshot.projectpaths.assetpath as asspath1
	import qshot.projectpaths.assetpath2 as asp
	reltv = asp.relative_path

	QGRID_ENTITY_CURRENTVALUE = qshot._QGRID_ENTITY
	qshot._QGRID_ENTITY = True # fuckhack, so this works in gui
	qshot.sql.events.NO_EVENTS2 = not events
	filters = {'projectname': projectname}
	if assetnames:
		filters['code'] = assetnames

	assets = api.find('Asset', **filters)
	ass_by_code = assets.to_dict2()
	MISS = []
	PATHS = []

	for ass in assets:
		isinstance(ass, api.AssetEntity)
		projectdir = ass.project.path_root.replace('\\', '/')
		assname = ass.code
		if assname.endswith('_props'):
			continue
		default_root = asp.ap2_assetdir_from_entity(ass)
		default_root_relative = reltv(projectdir, default_root)
		default_files = asp.ap2_default_files2(ass, 'rig')
		if ass.path_root and ass.path_root != default_root:
			if ass.path_root and ass.path_root != default_root.replace(projectdir+'/', ''):
				print('%s: got %s, want %s' % (ass.code, ass.path_root, default_root))
		#continue
		ass.setattr('path_root', default_root_relative)
		if default_root.exists():
			ass.setattr('root_exists', 1)
			ass.setattr('root_default', 1)
		else:
			ass.setattr('root_exists', 0)
			ass.setattr('root_default', 1)

		default_rigfile = default_files['publish'][0]
		default_rigfile_relative = reltv(projectdir, default_files['publish'][0])
		default_rigfile_rigdir = Path(default_rigfile.replace(default_root+'/', ''))

		ass.setattr('path_ref', default_rigfile_rigdir)
		if default_rigfile.exists():
			ass.setattr('rig_exists', 1)
			ass.setattr('rig_default', 1)
		else:
			if ass.type.lower() in ('vfx', '2d_anim', 'mattepaint'):
				ass.setattr('path_ref', '')
				ass.setattr('rig_exists', 0)
				ass.setattr('rig_default', 1)
			else:
				ass.setattr('rig_exists', 0)
				ass.setattr('rig_default', 1)

		meta = {'root_exists': ass.root_exists==1, 'ref_exists': ass.rig_exists==1, 'v': 2}
		ass.setattr('_path_meta', str(meta))

	updates = ass._UPDATES.copy()
	ass.commit()
	return updates

# This was commented out in Qshot 3
def set_shot_thumbnail(projectname, **kwargs):
	def equals(a,b):
		if a in (None,'',{}) and b in (None,'',{}):
			return True
		return a == b
	shots = api.find('Shot', projectname=projectname)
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
			print '\ns:', s.code, s_thumb.get('thumbnail_path'),\
						'\nv:', s.version_latest.code, v_thumb.get('thumbnail_path')
			s.setattr('_thumbnail', str(v_thumb))
	s.commit(events=False)



if __name__=='__main__':
	for prj in ('knerten5','knutsen2', 'sabeltann', 'reven', 'kutoppen2'):
		print(prj)
		cleanup_assetpaths__overwrite(prj)
		#
