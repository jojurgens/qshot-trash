from qshot import Path
from qshot.sql.model import Asset, Project
pp = Project.find_one(Project.code=='knutsen')
assets = pp.assets

for ass in assets:
	##	if ass.path_root:
	##		pass #prinxt Path(ass.path_root).exists(), ass.path_root
	##	else:
	##		#
	path = Path('N:/knutsen/asset/%s/%s/' % (ass.type, ass.code))
	if not path.exists() and ass.status != 'hld'\
	   and ass.code!='hvaltivoli_int':
		print ass.type, ass.code, ass.status
		print path
		print
		Path(path, 'assetDev').mkdir()
		ass.path_root = path
Asset.commit()
Asset