from qshot import Path
from qshot.sql.model import Asset, Assetfile
import qshot.sql.helpers as sqh


##

def cleanup_files(projectname):
	assets = Asset.find(Asset.projectname==projectname,
	                    #Asset.path_root.like('%World Rigs%'),
	                    order_by=[Asset.type, Asset.code])
	ass_by_code = dict((a.code, a) for a in assets)
	MISS = []
	PATHS = []
	print '\n'.join([a.path_root for a in assets if a.path_root])
##	for ass in assets:
##		ass.path_root = None
##		ass.path_ref = None

	for ass in assets:
		assname = ass.code
		if assname.endswith('_props'):
			continue
		if 'EXTW' in assname:
			ass
		# get template path
		default_root = ass.ppaths().root
		default_ref  = ass.ppaths().ref

		meta = ass.path_meta

		if not ass.path_root and default_root and default_root.exists():
			ass.path_root = default_root
			#prinxt 'DEFAULT ROOT', ass.path_root
			meta['root_exists'] = True
		elif ass.path_root:
			ass.path_root = ass.path_root.replace('\\','/')
			meta['root_exists'] = Path(ass.path_root).exists()

		if ass.path_root and ass.path_ref:
			ass.path_ref = ass.path_ref.replace('\\','/')
			ass.path_ref = ass.path_ref.replace(ass.path_root+'/', '')
			ass.path_ref = ass.path_ref.replace(ass.path_root, '')

		if not ass.path_ref and default_ref and Path(ass.path_root, default_ref).exists():
			ass.path_ref = default_ref
			meta['ref_exists'] = True
		elif ass.path_ref:
			meta['ref_exists'] = Path(ass.path_root, ass.path_ref).exists()

		ass._path_meta = str(meta)


	for ass in assets:
		isinstance(ass, Asset)
		if ass.code.endswith('_props'):
			daddy = ass.code.replace('_props', '')
			daddy = ass_by_code[daddy]
			daddy_root = daddy.ppaths().root

			if daddy_root.exists():
				meta['root_exists'] = True

			ass._path_meta = str(meta)

	for ass in assets:
		if ass.path_meta['root_exists'] is False:
			print 'MISS ROOT', ass.code, ass.path_root
		if ass.path_meta['ref_exists'] is False:
			print 'MISS REF ',ass.code, ass.path_ref
	Asset.commit()

if __name__=='__main__':
	PROJECTS = sqh.execute(('SELECT projectname FROM Asset '
	    'WHERE path_root IS NOT NULL and projectname != "assetlib" GROUP BY projectname ORDER BY projectname'))
	for prj in PROJECTS:
		cleanup_files(prj['projectname'])



# P:\fjordland\fjordland_alver\asset\prop\sled'sled.mb