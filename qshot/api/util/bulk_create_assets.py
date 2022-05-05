from bulk_create_tasks import *
from qshot import api
from qshot.core.exceptions import CreateEntityError
from qshot import loggers
LOG = loggers.getLogger('qshot.apps.schedule.bulk_create_assets')


def bulk_create_assets(project, asset_data, assert_unique=True, commit=True):
	# TODO: Not sure if add_to_session works correctly
	#_log.notice('create ASSET')
	##if add_to_session is False and commit is True:
	##	raise qshot.exc.ArgumentError("add_to_session is False and commit is True")
	if commit:
		add_to_session = True

	asset_codes = [x.get('code') for x in asset_data]
	if any([x is None for x in asset_codes]):
		raise CreateEntityError('Name missing on some assets')

	if len(asset_data) != len(set(asset_codes)):
		import collections
		dupes = set([x for x in asset_codes if asset_codes.count(x) > 1])
		raise CreateEntityError('Duplicate asset names in list of assets to create: %s' % dupes)

	project = api.resolve('Project', project)
	querystr = ("SELECT code FROM Asset where project_id=%i AND retired=0 AND code IN ('%s')"
	            % (project.id, "','".join(asset_codes)))
	dupes = api.execute_query(querystr)

	if len(dupes)==1:
		raise CreateEntityError("An asset named '%s' already exists" % dupes[0]['code'])

	elif len(dupes) > 1:
		raise CreateEntityError("Assets named '%s' already exists" % '","'.join(asset_codes))

	db_assets = []
	for data in asset_data:
		ass = api.create_asset(project=project, commit=False, assert_unique=False, **data)
		db_assets.append(ass)
		#ass = m.Asset()
		#db_assets.append(ass)
		#if add_to_session:
		#	ass.project = project
		##db_assets.
		#columns = m.Asset.columns()
		#for k, v in data.items():
		#	if k in columns:
		#		ass[k] = v
		#	else:
		#		print "Warning: No column named '%s' exists on table Asset" % k
		#print ass

	##if commit or add_to_session:
	##	[ass.add_to_session() for ass in db_assets]
	if commit and db_assets:
		db_assets[0].commit()
		api.cache.AssetCache._clear_cache()
		api.cache.AssetCache2._clear_cache()
		api.asset.AssetInfo._clear_cache()

	return db_assets

run = bulk_create_assets

if __name__=='__main__':
	shitballs = [{'code': 'berntJulegenser', 'type': 'Char'},
	             {'code': 'berntWnter', 'type': 'Char'},
	             {'code': 'cowieCowdaughter', 'type': 'Char'},
	             {'code': 'gautePillowHelmet', 'type': 'Char'},
	             {'code': 'horseyHorseson', 'type': 'Char'},
	             {'code': 'sheepySheepson', 'type': 'Char'},
	             {'code': 'JtB_canBeans', 'type': 'Prop'},
	             {'code': 'JtB_gingerHeart', 'type': 'Prop'},
	             {'code': 'JtB_sodaBottle', 'type': 'Prop'},
	             {'code': 'bowlMosk', 'type': 'Prop'},
	             {'code': 'boxXmasDeco', 'type': 'Prop'},
	             {'code': 'broom', 'type': 'Prop'},
	             {'code': 'bucket', 'type': 'Prop'},
	             {'code': 'bucketSand', 'type': 'Prop'},
	             {'code': 'butter', 'type': 'Prop'},
	             {'code': 'butterChurn', 'type': 'Prop'},
	             {'code': 'butterDish', 'type': 'Prop'},
	             {'code': 'chairNisse', 'type': 'Prop'},
	             {'code': 'chickoBag', 'type': 'Prop'},
	             {'code': 'chikoXmasDeco', 'type': 'Prop'},
	             {'code': 'cinnamonBoxBig', 'type': 'Prop'},
	             {'code': 'cinnamonBoxBigCardBoard', 'type': 'Prop'},
	             {'code': 'cinnamonBoxSmall', 'type': 'Prop'},
	             {'code': 'cookBok', 'type': 'Prop'},
	             {'code': 'cordsElectrical', 'type': 'Prop'},
	             {'code': 'cowBell', 'type': 'Prop'},
	             {'code': 'cup', 'type': 'Prop'},
	             {'code': 'cupGaute', 'type': 'Prop'},
	             {'code': 'elgeCamera', 'type': 'Prop'},
	             {'code': 'gingerbreadBox ', 'type': 'Prop'},
	             {'code': 'gingerbreadBoxLoaded', 'type': 'Prop'},
	             {'code': 'gingerbreadBroken', 'type': 'Prop'},
	             {'code': 'gingerbreadShake', 'type': 'Prop'},
	             {'code': 'gingerbreadStar', 'type': 'Prop'},
	             {'code': 'hammer', 'type': 'Prop'},
	             {'code': 'hand_shovel', 'type': 'Prop'},
	             {'code': 'hayBale', 'type': 'Prop'},
	             {'code': 'keyBarn', 'type': 'Prop'},
	             {'code': 'klaraRucksack', 'type': 'Prop'},
	             {'code': 'ladderBarn', 'type': 'Prop'},
	             {'code': 'ladderCarapen', 'type': 'Prop'},
	             {'code': 'lantern', 'type': 'Prop'},
	             {'code': 'letterBernt', 'type': 'Prop'},
	             {'code': 'microphoneChoir', 'type': 'Prop'},
	             {'code': 'microphoneKlara', 'type': 'Prop'},
	             {'code': 'milkChurn', 'type': 'Prop'},
	             {'code': 'mistletoe', 'type': 'Prop'},
	             {'code': 'nail', 'type': 'Prop'},
	             {'code': 'nisseAlarm', 'type': 'Prop'},
	             {'code': 'paulineFlask', 'type': 'Prop'},
	             {'code': 'paulinePhone', 'type': 'Prop'},
	             {'code': 'phoneShop', 'type': 'Prop'},
	             {'code': 'plank', 'type': 'Prop'},
	             {'code': 'platePorridge', 'type': 'Prop'},
	             {'code': 'porridge', 'type': 'Prop'},
	             {'code': 'posterKGB', 'type': 'Prop'},
	             {'code': 'potPorridge', 'type': 'Prop'},
	             {'code': 'powerSwitch', 'type': 'Prop'},
	             {'code': 'radioShop', 'type': 'Prop'},
	             {'code': 'radioZebra', 'type': 'Prop'},
	             {'code': 'rice', 'type': 'Prop'},
	             {'code': 'riceporrigde', 'type': 'Prop'},
	             {'code': 'scissors', 'type': 'Prop'},
	             {'code': 'seterPot', 'type': 'Prop'},
	             {'code': 'seterPotBroken', 'type': 'Prop'},
	             {'code': 'shovel', 'type': 'Prop'},
	             {'code': 'shovelBernt', 'type': 'Prop'},
	             {'code': 'socksSanta', 'type': 'Prop'},
	             {'code': 'socksSnowman', 'type': 'Prop'},
	             {'code': 'sofaEaten', 'type': 'Prop'},
	             {'code': 'spoonCalendar', 'type': 'Prop'},
	             {'code': 'spoonKutoppen', 'type': 'Prop'},
	             {'code': 'spoonPorridge', 'type': 'Prop'},
	             {'code': 'spoonSilverNisse', 'type': 'Prop'},
	             {'code': 'tableLong', 'type': 'Prop'},
	             {'code': 'teaSpoonShop', 'type': 'Prop'},
	             {'code': 'xmasBaubles', 'type': 'Prop'},
	             {'code': 'xmasBook', 'type': 'Prop'},
	             {'code': 'xmasCalander', 'type': 'Prop'},
	             {'code': 'xmasChainElge', 'type': 'Prop'},
	             {'code': 'xmasDecoPauline', 'type': 'Prop'},
	             {'code': 'xmasTreeMosk', 'type': 'Prop'},
	             {'code': 'yeOldePicture', 'type': 'Prop'},
	             {'code': 'barnIntChristmas', 'type': 'Set'},
	             {'code': 'carapenWrecked', 'type': 'Set'},
	             {'code': 'forestChristmas', 'type': 'Set'},
	             {'code': 'forestVarious', 'type': 'Set'},
	             {'code': 'grisestoelenWrecked', 'type': 'Set'},
	             {'code': 'grisestoelsenWinter', 'type': 'Set'},
	             {'code': 'jordTilBordSFO', 'type': 'Set'},
	             {'code': 'kutoppenChristmas', 'type': 'Set'},
	             {'code': 'kutoppenChristmasWrecked', 'type': 'Set'},
	             {'code': 'kutoppenSFO', 'type': 'Set'},
	             {'code': 'seterIntSFO', 'type': 'Set'}]

	main('kutoppen2', shitballs)