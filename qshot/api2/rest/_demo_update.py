import os
DEBUG = True
import uuid
os.environ['QSHOT_TEST_DB'] = '1'


if __name__=='__main__': # Python 3 can go to Hell
	import pprint, sys
	if 'api2' in __file__:
		from qshot.api.rest import update, util
	else:
		from qshot.api.rest import update, util # api2 ok

	CHANGES = [
		{"entity_type": "Asset", "id": 12888, "description": str(uuid.uuid1())},
		{"entity_type": "Asset", "id": 12910, "description": str(uuid.uuid1())},
		{"type": "Asset", "id": 12890, "description": str(uuid.uuid1())}
	]

	project = update(CHANGES)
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