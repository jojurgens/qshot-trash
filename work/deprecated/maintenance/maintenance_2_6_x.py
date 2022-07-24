from __future__ import print_function
from maintenance import *






def stupid_path_function(asset):
	"""
	This RIDICULOUS method existed on model.Asset. Removed it from there, and
	don't think it's used anywhere else. We'll keep it here for a while until
	we've figured out something better"""
	from qshot import Path
	class AssetPath(object):
		def __init__(self, asset):
			##if asset.project.code!='WHAT HACK IS THIS, MAN':
			if asset.path_root:
				self.root = Path(asset.path_root)
			else:
				if asset['type']:
					self.root = Path('%s/asset/%s/%s' \
				                     % (asset.project.path_root, asset['type'].lower(), asset['code']))
				else:
					self.root = ''
			if asset.path_ref:
				self.ref = Path(asset.path_ref)
			else:
				self.ref = Path(asset.code+'.mb')
			##else:
			##	if asset.path_root:
			##		self.root = Path(asset.path_root)
			##	if asset.path_root:
			##		self.ref = Path(asset.path_ref)

			if asset._path_meta:
				self._meta = eval(asset._path_meta)
			else:
				self._meta = {'root_exists': None,
			                  #'root_is_default': None,
			                  'ref_exists': None,
			                  #'ref_is_default': None
			                  }
			self.path_root_exists = self._meta.get('root_exists')
			self.path_ref_exists = self._meta.get('ref_exists')

			if self.root=='-1':
				self.root = None
			if self.ref=='-1':
				self.ref = None
	try:
		return AssetPath(asset)
	except:
		return ''


def check_assetpaths(projectname, asset_ids=None, commit=True, events=True):
	qshot.sql.events.NO_EVENTS2 = not events

	if asset_ids:
		assets = m.Asset.find(m.Asset.projectname==projectname,
		                      m.Asset.id.in_(asset_ids),
		                      order_by=[m.Asset.type, m.Asset.code])
	else:
		assets = m.Asset.find(m.Asset.projectname==projectname,
		                  order_by=[m.Asset.type, m.Asset.code])

	ass_by_code = dict((a.code, a) for a in assets)
	MISS = []
	PATHS = []
	#prinxt '\n'.join([a.path_root for a in assets if a.path_root])

	for ass in assets:
		isinstance(ass, m.Asset)
		if projectname=='knutsen' and ass.code.endswith('_props'):
			continue
		if 'EXTW' in ass.code:
			ass

		meta = ass.path_meta

		# get template path
		from qshot.projectpaths.resolve_path import expand_basepath
		default_root = expand_basepath(ass.project.path_root, ass.path_root)
		if not ass.path_root and default_root and default_root.exists():
			ass.path_root = default_root
			#prinxt 'DEFAULT ROOT', ass.path_root
			meta['root_exists'] = True
			path_root = default_root
		elif ass.path_root:
			ass.path_root = ass.path_root.replace('\\','/')
			path_root = expand_basepath(ass.project.path_root, ass.path_root)
			meta['root_exists'] = Path(path_root).exists()
		else:
			path_root = ''

		default_ref  = stupid_path_function(ass).ref
		if projectname in ('elias', 'olsenbanden_2017', 'kutoppen'):
			default_ref = 'rig/%s_rig.mb' % ass.code
			#if 'rig/' not in ass.path_ref:
			ass.path_ref = default_ref


		#if ass.path_root and ass.path_ref:
		#	ass.path_ref = ass.path_ref.replace('\\','/')
		#	ass.path_ref = ass.path_ref.replace(ass.path_root+'/', '')
		#	ass.path_ref = ass.path_ref.replace(ass.path_root, '')

		if not ass.path_ref and default_ref and Path(path_root, default_ref).exists():
			ass.path_ref = default_ref
			meta['ref_exists'] = True
		elif ass.path_ref:
			meta['ref_exists'] = Path(ass.path_root, ass.path_ref).exists()

		ass._path_meta = str(meta)
		print(ass, ass._path_meta)


##	for ass in assets:
##		isinstance(ass, m.Asset)
##		if ass.code.endswith('_props'):
##			daddy = ass.code.replace('_props', '')
##			daddy = ass_by_code[daddy]
##			daddy_root = daddy.ppaths().root
##
##			if daddy_root.exists():
##				meta['root_exists'] = True
##
##			ass._path_meta = str(meta)

##	for ass in assets:
##		if ass.path_meta['root_exists'] is False:
##			prinxt 'MISS ROOT', ass.code, ass.path_root
##		if ass.path_meta['ref_exists'] is False:
##			prinxt 'MISS REF ',ass.code, ass.path_ref
	if commit:
		ass.commit()
	qshot.sql.events.NO_EVENTS2 = False

if __name__=='__main__':
	check_assetpaths('elias')
	solan_puppet_count()
