from __future__ import print_function
import qshot
from qshot import Path, api
import qshot.projectpaths.assetpath_old as assetpath_old
import qshot.projectpaths.assetpath2 as asp
import qshot.apps.qload.paths as qlpaths
import qshot.sql.events
import qshot.sql.model as m
from qshot.qsix import basestring

def __cleanup_assetpaths(projectname, assetnames=None, overwrite=True, commit=True, events=False):
	qshot.sql.events.NO_EVENTS2 = not events

	query = (m.Asset.query().filter(m.Asset.projectname==projectname)
		                     .order_by(m.Asset.type, m.Asset.code))
	if isinstance(assetnames, basestring):
		query = query.filter(m.Asset.code==assetnames)
	elif isinstance(assetnames, (list, tuple)):
		query = query.filter(m.Asset.in_(assetnames))
	assets = query.all()

	for ass in assets:
		assname = ass.code
		if assname.endswith('_props') or ass.type=='2d_anim':
			continue

		# get template path
		assetdir = assetpath_old.assetdir(projectname, ass)

		#dr = assetdir('sabeltann', 'langemann', 'rig', db=False)
		default_root = assetdir
		default_ref  = assetdir.rig.published#.replace(default_root+'/', '')
		meta = ass.path_meta or {'ref_exists': None, 'root_exists': None}

		if not ass.path_root:
			ass.path_root = default_root
		meta['root_exists'] = Path(ass.path_root).exists()

		if ass.path_ref and not overwrite:
			ass.path_ref = ass.path_ref.replace('\\','/')
			if ass.path_ref.startswith('/'):
				ass.path_ref = ass.path_root[1:]
		else:
			ass.path_ref = 'rig/' + default_ref.name #split('/rig/')[1]replace(default_root+'/', '')
		meta['ref_exists'] = Path(ass.path_root, ass.path_ref).exists()
		if not meta['ref_exists'] and ass.type.lower()=='vfx':
			ass.path_ref = ''

		# fix slashes
		ass.path_root = ass.path_root.replace('\\','/')
		if ass.path_root.endswith('/'):
			ass.path_root = ass.path_root[:-1]

		#ass.path_ref = ass.path_ref.replace('\\','/')
		#if ass.path_ref.startswith('/'):
		#	ass.path_ref = ass.path_root[1:]

		ass._path_meta = str(meta)
		print(('\n{asset[code]}\n'
		       '{meta[root_exists]}: {asset[path_root]}\n'
		       '{meta[ref_exists]}: {asset[path_ref]}\n').format(asset=ass.__dict__, meta=meta))

	ass_by_code = dict((a.code, a) for a in assets)
	for ass in assets:
		isinstance(ass, m.Asset)
		if ass.code.endswith('_props'):
			# Not sure which movie this is a fix for
			daddy = ass.code.replace('_props', '')
			daddy = ass_by_code[daddy]
			daddy_root = daddy.ppaths().root

			if daddy_root.exists():
				meta['root_exists'] = True

			ass._path_meta = str(meta)

	if commit:
		_commit()
	qshot.sql.events.NO_EVENTS2 = False


def __cleanup_assetpaths2(projectname, assets=None, commit=True, events=True):
	reltv = asp.relative_path

	QGRID_ENTITY_CURRENTVALUE = qshot._QGRID_ENTITY
	qshot._QGRID_ENTITY = True # fuckhack, so this works in gui
	qshot.sql.events.NO_EVENTS2 = not events
	##if assets:
	##	assets = api.resolve_entities2(assets)
	##else:
	assets = api._fnd('Asset', projectname=projectname)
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
		default_root = qlpaths.path_from_entity(ass)
		default_root_relative = reltv(projectdir, default_root)
		default_files = default_assetfiles2(ass, 'rig')

		meta = ass.path_meta

		# fuck this - just reset everything
		if ass.path_root in ('', None, default_root, default_root_relative):
			ass.setattr('path_root', '')
			meta.update({'root_exists': default_root.exists(),
				         'root_default': True})
		else:
			print('root not default', ass, ass.path_root, default_root)
			meta.update({'root_exists': Path(ass.path_root).exists(),
				         'root_default': False})

		default_rigfile = default_files['publish'][0]
		default_rigfile_relative = reltv(projectdir, default_files['publish'][0])

		if ass.path_ref in ('', None, default_rigfile, default_rigfile_relative, default_rigfile.name):
			ass.setattr('path_ref', '')
			meta.update({'ref_exists': default_rigfile.exists(),
				         'ref_default': True})
		else:
			print('ref not default', ass, ass.path_ref, default_rigfile)
			meta.update({'ref_exists': Path(ass.path_root).exists(),
				         'ref_default': False})
		ass.setattr('_path_meta', str(meta))
	updates = ass._UPDATES.copy()
	ass.commit()
	return updates


def default_assetfiles2(asset, steps):
	import qshot.projectpaths.assetpath2 as assetpath
	if PRINT:
		print('pp: default_assetfiles2')
	paths = assetpath.ap2_default_files2(asset, steps).upper()
	if UPPERCASE:
		paths = [p.upper() for p in paths]
	return paths # type: dict


def cleanup_assetpaths__overwrite(projectname, assets=None, assetnames=None, commit=True, events=True):
	import qshot.projectpaths.assetpath2 as asp
	reltv = asp.relative_path

	QGRID_ENTITY_CURRENTVALUE = qshot._QGRID_ENTITY
	qshot._QGRID_ENTITY = True # fuckhack, so this works in gui
	qshot.sql.events.NO_EVENTS2 = not events
	filters = {'projectname': projectname}
	if assetnames:
		filters['code'] = assetnames

	assets = api._fnd('Asset', **filters)
	ass_by_code = assets.to_dict2()
	MISS = []
	PATHS = []

	for ass in assets:
		isinstance(ass, api.AssetEntity)
		projectdir = ass.project.path_root.replace('\\', '/')
		assname = ass.code
		if assname.endswith('_props'):
			continue
		default_root          = qlpaths.path_from_entity(ass)
		default_root_relative = reltv(projectdir, default_root)
		default_files         = default_assetfiles2(ass, 'rig')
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


def deprecate_path_meta():
	querystr = ("SELECT id, projectname, code, _path_meta, root_exists, root_default, rig_exists, rig_default FROM asset"
	            " WHE RE _path_meta IS NOT NULL AND _path_meta NOT IN ('{}', '')"
	            " AND projectname NOT IN ('knerten5','knutsen2', 'sabeltann', 'reven', 'kutoppen2', 'kutoppen')"
	            " ORDER BY projectname, code")
	assets = api.execute(querystr)
	for ass in assets:
		path_meta = eval(ass['_path_meta'])
		root_exists, rig_exists = -1, -1
		if path_meta.get('root_exists') is False:
			root_exists = 0
		elif path_meta.get('root_exists') is True:
			root_exists = 1
		if root_exists != ass['root_exists'] or rig_exists != ass['rig_exists']:
			id, projectname, code = ass['id'], ass['projectname'], ass['code']
			update = ((u"UPDATE Asset SET root_exists={root_exists},"
			           u" rig_exists={rig_exists} WHERE id={id}; /* {projectname} - {code} */")
			          .format(**locals()))
			print(update)


if __name__=='__main__':
	#deprecate_path_meta()
	for prj in ('knutsen2', 'sabeltann', 'reven', 'kutoppen2'):
		print(prj)
		cleanup_assetpaths__overwrite(prj)
