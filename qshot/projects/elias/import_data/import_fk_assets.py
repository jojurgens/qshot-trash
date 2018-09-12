# ------------------------------------------------------------------------------
# set sys.path
import os,sys,imp
x = os.path.dirname(__file__)
while os.path.basename(x) != 'qshot':
	x = os.path.dirname(x)
imp.load_module('startup', *imp.find_module('startup', [x])).startup()
# ------------------------------------------------------------------------------

from qshot import Path
#import qshot.api.asset as api_asset

def get_files(path, tag):
	filelist = Path(Path(__file__).parent, 'assets-%s.pcl' % tag)
	try:
		FILES = filelist.read(pickle=True)
	except:
		FILES = []
		for f in Path(path).walk():
			if f.ext in ('.ma','.mb')\
			   and len(f.splitall())==11\
			   and r'01_season01\model\props\ROC' not in f:
				FILES.append(f)
		filelist.write(FILES, pickle=True)
	return FILES


def extract_name_type(f):
	stem = f.split('\\model\\')[1]
	type = stem.split('\\')[0]
	type = {'characters': 'char', 'characters_incidental': 'char_extra',
	        'props': 'prop', 'sets': 'set', 'set': 'set','locations':'set'}[type]
	f.split('\\')[:9]

	return type, stem.split('\\')[1]

def do_dang_dang(FILES, tag, existing_assets, ignore=None):
	ASSETS = {'char':{}, 'char_extra':{}, 'prop':{}, 'set':{}}
	for f in FILES:
		if '\\old\\' in f:
			continue
		type, name = extract_name_type(f)
		if ignore and name in ignore:
			print 'SKIP DUPLICATE',f
		elif name.lower() in existing_assets:
			print 'exists',type,name
		else:
			ASSETS[type].setdefault(name, [])
			ASSETS[type][name].append(f)

	save_assets = []
	for typ, asset_filelist in ASSETS.items():
		for code, files in asset_filelist.items():
			save_assets.append({
				'code': code,
				'type': typ,
				'shortname': code.lower(),
				'tagstr': tag,
				'path_root': '/'.join(files[0].split('\\')[:10]),
				'description': '\n'.join([f.bslash for f in files])})

	import qshot.api.asset as api_asset
	db_assets = api_asset.batch_create_assets('elias', save_assets, commit=True)
	return db_assets

if __name__=='__main__':
	files = get_files(r'N:\elias\preproduction\Elias Assets\Assets Norway Filmkameratene'
			          r'\assets\04_movie02\model', '04_movie02')
	assets = do_dang_dang(files, '04_movie02', [])
	assetnames = [x.code.lower() for x in assets]

	files = get_files(r'N:\elias\preproduction\Elias Assets\Assets Norway Filmkameratene'
			          r'\assets\03_season02\model', '03_season02')
	assets.extend(do_dang_dang(files, '03_season02', assetnames))#, [u'BEL1', u'ISO1']))
	assetnames = [x.code.lower() for x in assets]

	files = get_files(r'N:\elias\preproduction\Elias Assets\Assets Norway Filmkameratene'
			          r'\assets\02_movie01\model', '02_movie01')
	assets.extend(do_dang_dang(files, '02_movie01', assetnames))
	assetnames = [x.code.lower() for x in assets]

	files = get_files(r'N:\elias\preproduction\Elias Assets\Assets Norway Filmkameratene'
			          r'\assets\01_season01\model', '01_season01')
	assets.extend(do_dang_dang(files, '01_season01', assetnames))
	assetnames = [x.code for x in assets]
	assetnames
##previews = Path(r'N:\elias\preproduction\Elias Assets\previews\screengrabs_03_season02').files('*png')
##for f in previews:
##	ff = Path(f.name.replace(';','/'))
##	dest = (r'N:\elias\preproduction\Elias Assets\Assets Norway Filmkameratene'+\
##	          r'\assets\03_season02\model'+\
##	          '\\'+ff.parent+'\\'+'preview\\'+ff.name)
##	f.copy(dest)
