from qshot import Path
import qshot.sql.model as m

OLD_DIR = 'S:/pipeline/qshot_storage'
NEW_THUMBNAILS = 'S:/pipeline/qshot_storage2/thumbnails/%s/%s'
NEW_THUMBNAIL_SOURCE = 'S:/pipeline/qshot_storage2/thumbnail_source/%s/%s'
MOVE = False
ERRORS = []

def kongsberg_security_thumbnail_hack_banana():
	##assets = Asset.find(Asset.projectname=='kongsberg_uae',
	##                    joinedload=['files'])
	THUMBS = []
	ASSFILES = []
	for ass in assets:
		move_thumbnail(ass)
	Asset.commit()

	assfiles = Assetfile.find(Assetfile.projectname=='kongsberg_uae')

	for ass in assfiles:
		if OLD_DIR not in ass.path:
			continue
		source = Path(ass.path)
		dest = source.replace(OLD_DIR,
		                      NEW_DIR)
		return _do_move(dest, source)
		ass.path = dest.str
		move_thumbnail(ass)
		Assetfile.commit()


def move_thumbnail(entity, commit=False):
	if not entity._thumbnail:
		return
	if entity._thumbnail == '{}':
		entity._thumbnail = None
		return
	target_dir_thumbnails = NEW_THUMBNAILS % (entity.projectname, entity.entity_type) # eg 'S:/pipeline/qshot_storage2/thumbnails/solan2/Version'
	target_dir_sourcefiles = NEW_THUMBNAIL_SOURCE % (entity.projectname, entity.entity_type)

	thumb = entity.thumbnail
	del(thumb['thumbnail'], thumb['filmstrip'])

# THUMBNAIL
	moved = False
	thumb_source = Path(thumb['thumbnail_path']) # eg /qshot_storage/thumbnails/Version/22298//q002.0_s007.0_thumbnail_%i.jpg
	if not thumb_source:
		return
	if 'qshot_storage2' not in thumb_source:
		thumb_dest = Path(target_dir_thumbnails, entity.id, thumb_source.name) # eg /qshot_storage2/thumbnails/solan2/Version/22298/q002.0_s007.0_thumbnail_%i.jpg
		if '%' in thumb_source:
			for size in thumb['thumbnail_sizes']:
				if isinstance(size, (list, tuple)):
					size = size[0]
				result = _do_move(thumb_source%size, thumb_dest%size)
				if result:
					moved = True
		else:
			moved = _do_move(thumb_source, thumb_dest)

		if moved:
			#thumb['old_thumbnail_path'] = str(thumb['thumbnail_path']).replace('//','/')
			thumb['thumbnail_path']	    = str(thumb_dest).replace('//','/')
			thumb['moved'] = True
	else:
		thumb_source

# FILMSTRIP
	if 'filmstrip_path' in thumb:
		moved = False
		strip_source = Path(thumb['filmstrip_path']) # eg /qshot_storage/thumbnails/Version/22298//q002.0_s007.0_filmstrip_%i.jpg
		if strip_source and 'qshot_storage2' not in strip_source:
			strip_dest = Path(target_dir_thumbnails, entity.id, strip_source.name) # eg /qshot_storage/thumbnails/Version/22298//q002.0_s007.0_filmstrip_%i.jpg

			if '%' in strip_source:
				sizes = []
				if isinstance(thumb['filmstrip_sizes'], basestring):
					sizes = [int(thumb['filmstrip_sizes'])]
				elif thumb['filmstrip_sizes']:
					sizes = thumb['filmstrip_sizes']
				for size in sizes:
					result = _do_move(strip_source%size, strip_dest%size)
					if result:
						moved = True
			else:
				moved = _do_move(strip_source, strip_dest)

			if moved:
				#thumb['old_filmstrip_path'] = thumb['filmstrip_path']
				thumb['filmstrip_path']	    = strip_dest.str.replace('//','/')
				thumb['moved'] = True


##	# copy source; not on versions, tasks, shots
##	if 'thumbnail_source' in thumb:
##		source_path = Path(thumb['thumbnail_source'])
##		if OLD_DIR in source_path:
##			source_new = source_path.replace(OLD_DIR, target_dir_source)
##
##			moved = _do_move(source_path, source_new)
##			if moved:
##				thumb['old_thumbnail_source'] = thumb['thumbnail_source']
##				thumb['thumbnail_source']	= source_new.str.replace('//','/')

	entity._thumbnail = str(thumb)

	if commit:
		entity.commit()
	return moved



def _do_move(source, dest):
	if not Path(source).exists():
		print 'Source file does not exist',source
	try:
		if MOVE:
			Path(source).rename(dest)
			return dest
		else:
			#if Path(dest).exists():
			#	Path(dest).remove()
			ddest = Path(source).copy(dest, overwrite=True)
			return dest
	except Exception as err:
		if '_720' not in str(err):
			ERRORS.append([source, dest, repr(err)])
			print source, '\n', dest, '\n', repr(err)
		return False


def move_thumbnails(entity_type, projectname=''):
	table = m.TABLES[entity_type]
	if projectname: # find entities wher thumbnail dict string does not contain qshot_storage2
		entities = table.find(table.projectname==projectname,
		                      m.not_(table._thumbnail.like('%qshot_storage2%')))
	else:
		entities = table.find(table._thumbnail!=None)

	for i, e in enumerate(entities):
		moved = move_thumbnail(e)
		try:
			if moved:
				print 'Move %i/%i: %s' % (i+1, len(entities), e.__repr__())
			else:
				print 'Skip %i/%i: %s' % (i+1, len(entities), e.__repr__())
		except:
			print 'UNICODE ERROR', e.id
		if i in (500,1000,1500,2000,2500,3000,3500):
			table.commit()

	table.commit()

##[[{'filmstrip': {},
##   'thumbnail': {'date': '2014-01-29 14:57:42',
##                 'fit': 'none',
##                 'origin': 'N:/knutsen/dailies/2014-01-29/grevling_sculptTeeth_018.jpg',
##                 'path': 'S:/pipeline/qshot_storage/thumbnails/Note/2939/thumbnail_320.png',
##                 'sizes': [(320, 320)],
##                 'source': 'N:/knutsen/dailies/2014-01-29/grevling_sculptTeeth_018.jpg',
##                 'source_date': '2014-01-29 14:28:27',
##                 'source_dimensions': (1724, 996),
##                 'source_filesize': 338.79000000000002},
##   'thumbnail_date': '2014-01-29 14:57:42',
##   'thumbnail_fit': 'none',
##   'thumbnail_origin': 'N:/knutsen/dailies/2014-01-29/grevling_sculptTeeth_018.jpg',
##   'thumbnail_path': Path(u'S:/pipeline/qshot_storage/thumbnails/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42.png'),
##   'thumbnail_sizes': [(320, 320)],
##   'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/Note/2939/grevling_sculptTeeth_018.jpg',
##   'thumbnail_source_date': '2014-01-29 14:28:27',
##   'thumbnail_source_dimensions': (1724, 996),
##   'thumbnail_source_filesize': 338.79000000000002},
##  {'annotated': True,
##   'filmstrip': {},
##   'thumbnail': {'date': '2014-01-29 14:58:15',
##                 'fit': 'none',
##                 'origin': 'C:/qvisten_pipeline/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42_annotated.png',
##                 'path': 'S:/pipeline/qshot_storage/thumbnails/Note/2939/thumbnail_320.png',
##                 'sizes': [(320, 320)],
##                 'source': 'C:/qvisten_pipeline/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42_annotated.png',
##                 'source_date': '2014-01-29 14:58:14',
##                 'source_dimensions': (1523, 880),
##                 'source_filesize': 467.98000000000002},
##   'thumbnail_date': '2014-01-29 14:58:15',
##   'thumbnail_fit': 'none',
##   'thumbnail_origin': 'C:/qvisten_pipeline/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42_annotated.png',
##   'thumbnail_path': Path(u'S:/pipeline/qshot_storage/thumbnails/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42_annotated_2014_01_29_14_58_15.png'),
##   'thumbnail_sizes': [(320, 320)],
##   'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42_annotated.png',
##   'thumbnail_source_date': '2014-01-29 14:58:14',
##   'thumbnail_source_dimensions': (1523, 880),
##   'thumbnail_source_filesize': 467.98000000000002}]]

#ATTACH = "[[{'thumbnail_sizes': [(320, 320)], 'thumbnail_origin': 'N:/knutsen/dailies/2014-01-29/grevling_sculptTeeth_018.jpg', 'thumbnail_source_date': '2014-01-29 14:28:27', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/Note/2939/grevling_sculptTeeth_018.jpg', 'thumbnail_source_filesize': 338.79000000000002, 'thumbnail_fit': 'none', 'thumbnail_path': Path(u'S:/pipeline/qshot_storage/thumbnails/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42.png'), 'thumbnail_source_dimensions': (1724, 996), 'filmstrip': {}, 'thumbnail_date': '2014-01-29 14:57:42', 'thumbnail': {'origin': 'N:/knutsen/dailies/2014-01-29/grevling_sculptTeeth_018.jpg', 'source': 'N:/knutsen/dailies/2014-01-29/grevling_sculptTeeth_018.jpg', 'source_date': '2014-01-29 14:28:27', 'fit': 'none', 'sizes': [(320, 320)], 'date': '2014-01-29 14:57:42', 'path': 'S:/pipeline/qshot_storage/thumbnails/Note/2939/thumbnail_320.png', 'source_dimensions': (1724, 996), 'source_filesize': 338.79000000000002}}, {'thumbnail_sizes': [(320, 320)], 'annotated': True, 'thumbnail_origin': 'C:/qvisten_pipeline/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42_annotated.png', 'thumbnail_source_date': '2014-01-29 14:58:14', 'thumbnail_source': 'S:/pipeline/qshot_storage/thumbnail_source/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42_annotated.png', 'filmstrip': {}, 'thumbnail_source_filesize': 467.98000000000002, 'thumbnail_fit': 'none', 'thumbnail_path': Path(u'S:/pipeline/qshot_storage/thumbnails/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42_annotated_2014_01_29_14_58_15.png'), 'thumbnail_date': '2014-01-29 14:58:15', 'thumbnail': {'origin': 'C:/qvisten_pipeline/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42_annotated.png', 'fit': 'none', 'sizes': [(320, 320)], 'source_dimensions': (1523, 880), 'source': 'C:/qvisten_pipeline/Note/2939/grevling_sculptTeeth_018_2014_01_29_14_57_42_annotated.png', 'source_date': '2014-01-29 14:58:14', 'date': '2014-01-29 14:58:15', 'path': 'S:/pipeline/qshot_storage/thumbnails/Note/2939/thumbnail_320.png', 'source_filesize': 467.98000000000002}, 'thumbnail_source_dimensions': (1523, 880)}]]"
if __name__=='__main__':
##	for prj in ('knutsen','solan2'):
##		move_thumbnails('Asset', prj)

##	exclude = ('knerten_01 knerten_02 knerten_03 solan2_animatic2 solan2_animatic3 '
##	           'solan2_animatic35').split(' ')
##	versions = ('knerten_01 knerten_02 knerten_03 solan2_animatic2 solan2_animatic3 '
##	            'solan2_animatic35 aukrust_maaneferd,big_buck_bunny,fjordland_alver,goretex_lucywalker,'
##	            'hakkebakke_pilot,hunderfossen_felleskjopet,hunderfossen_rollercoaster,'
##	            'hydro_seeds,jotun,knerten_02,knerten_03,knutsen,kongsberg,'
##	            'pelle2,pombar_2010_watermonster,rema,rulletrappen,slipphaminn,'
##	            'solan,solan2,solan2_animatic2,solan2_animatic3,solan2_animatic35,'
##	            'solan2_animatic4').split(',')
##	versions = ['solan2','knutsen']
##	#versions = 'knutsen,solan2'.split(',')
##	assets = ('assetlib,assetlib_demo,big_buck_bunny,elkjop_2010_jul,fjordland_alver,'
##	          'hunderfossen_felleskjopet,hunderfossen_rollercoaster,hydro_seeds,'
##	          'idun_mindre_sukker,jotun,knutsen,knutsen_animatic,kongsberg_uae,kurt,kutoppen,pelle2,'
##	          'rema_1000,rulletrappen,sintel,solan2,solan2_animatic').split(',')

	for v in ['solan2','knutsen']:
		move_thumbnails('Version', v)




"""
VERSION
aukrust_maaneferd,big_buck_bunny,fjordland_alver,goretex_lucywalker,hakkebakke_pilot,hunderfossen_felleskjopet,hunderfossen_rollercoaster,hydro_seeds,jotun,knerten_02,knerten_03,knutsen,kongsberg,kongsberg_uae,pelle2,pombar_2010_watermonster,rema,rulletrappen,slipphaminn,solan,solan2,solan2_animatic2,solan2_animatic3,solan2_animatic35,solan2_animatic4

ASSET
assetlib,assetlib_demo,big_buck_bunny,elkjop_2010_jul,fjordland_alver,hunderfossen_felleskjopet,hunderfossen_rollercoaster,hydro_seeds,idun_mindre_sukker,jotun,knutsen,knutsen_animatic,kongsberg_uae,kurt,kutoppen,pelle2,rema_1000,rulletrappen,sintel,solan2,solan2_animatic

GALLERY
20_Arsjubileum__Bok,60dg_rentefritt,alkoholfritt_svangerskap,appital,arbeiderpartiet_2005_en_mann,arbeiderpartiet_kaptein_norge,assetlib_demo,atkins_2012_advantage,aukrust_maaneferd,bad_bulls,bakern,ballerina,ballerina_2,bama,bamsemums,barne_tv,bergmoen_naeringspark,betsson_tavle,betsson_tavle_webbannere,big_buck_bunny,biola_2007,blekkulf,bp_india,brilleland,bunnpris,chess_01_vaktmester,chiliforte,Chili_Forte_Tandemsykkel,Choice_Musikkvideo_Stills,choice_the_thief,colorline,coop_bygg_container,coop_bygg_truck,coop_handlevogn,coop_innsalg,creuna,cubus,curamed,dad,dagbladet_magasinet,Debio,detective_downs,elkjop_2010_jul,elkjop_apent_kjop,fjordland_alver_stills,fredssenteret,goretex_lucywalker,hakkebakke_pilot,helsedirektoratet_2012_bim,hunderfossen_concept,hunderfossen_felleskjopet,hunderfossen_rollercoaster,hydro_seeds,idun_mindre_sukker,jotun,kill,killl,knutsen,knutsen_animatic,kongsberg,kongsberg_uae,kurt,kurt_test,kutoppen,lady_landstrykeren,lonnsoppgjoret_2014,matrevolusjon,mobilsok_1881,monster_flower,my_boobs_are_ok_footage,Oily,pantemaskin,pelle1,pelle2,rema_1000,rulletrappen,sintel,slipphaminn,solan,solan2,solan2_animatic4,solan_posten,spice,supersma_diverse,tatanka,test_project,xxl_stadion,zootv


"""