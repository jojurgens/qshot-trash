import os
DEBUG = True

##os.environ['QSHOT_MYSQL_URL'] = 'mysql://qshot_user:brusen-dyrket-Qvisten-99@10.1.0.42:3306/qshot4_dev'
os.environ['QSHOT_TEST_DB'] = '1'


if __name__=='__main__': # Python 3 can go to Hell
	import pprint, sys
	from qshot.api.rest import create, util
	from qshot.api.rest import find, baked_query, find_user

	PROJECT_ARGS = {
		"entity_type": "Project",
		"code": "movuie",
		"name": "MyMegaMovie",
		"gagaga": 123,
		"technique": "Snot Pixillation",
        "debug": {"randomize_name": True}
	}
	project = create(PROJECT_ARGS)['data']
	#util.prepare_results(result1)

	assets = []
	for code in ('Billy', 'Bobby', 'Benny'):
		ASSET_ARGS = {
			"entity_type": "Asset",
			"code": code,
			"type": "char",
			"project": project,
			"debug": {"randomize_name": True}
		}
		asset = create(ASSET_ARGS)
		assets.append(asset['data'])

	SEQ_ARGS = {
		"entity_type": "Sequence",
		"code": "q001",
		"title": "Happy Sequence",
        "project": project,
        "debug": {"randomize_name": True}
	}
	seq = create(SEQ_ARGS)['data']

	SHOT_ARGS = {
		"entity_type": "Shot",
		"code": "q001_s001",
		"assets": assets,
        "project": project,
		'sequence': seq,
        "debug": {"randomize_name": True}
	}
	shot = create(SHOT_ARGS)['data']
	shot