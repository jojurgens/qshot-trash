from qshot import sdict, Path
from qshot.sql.model import Asset

assets = Asset.find(Asset.projectname=='knutsen', joinedload='project')
assets = dict((a.code, a) for a in assets)
for ass in assets.values():
	if 'subasset' in ass.type.lower():
		meta = {
		    'root_exists': Path(ass.path_root).exists(),
		    'ref_exists': -1}
	else:
		meta = {
		    'root_exists': Path(ass.path_root).exists(),
		    'ref_exists':  Path(ass.path_root, ass.path_ref).exists()}
	ass._path_meta = str(meta)
	#if meta['root_exists'] is not True and meta['ref_exists'] is False:
	#prinxt meta['root_exists'], meta['ref_exists'], ass.code, meta

##for ass in assets.values():
##	if 'subasset' in ass.type.lower():
##		daddyname = ass.code.replace('_props','')
##		daddy = assets[daddyname]
##		ppaths = daddy.ppaths()
##		daddy_root = daddy.ppaths().root
##		ass.path_root = daddy_root
##		ass.path_ref = None
####		ass.type = ass.type.split(' ')[0]
####		ass.parents = str(daddy)
####		daddy.sub_assets = str(ass)
####
##		prinxt Path(daddy_root).exists(), ass.code, daddy_root

Asset.commit()