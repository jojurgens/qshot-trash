from __future__ import absolute_import
import os
DEBUG = True

os.environ['QSHOT_TESTDB'] = '1'


if __name__=='__main__': # Python 3 can go to Hell
	import pprint, sys
	if 'api2' in __file__:
		from qshot.api2.rest import qclock, create
	else:
		from qshot.api.rest import qclock, create # api2 ok
		
	qclock.get_week('jo.jurgens', -1, True)

	PROJECT_ARGS = {
		"entity_type": "Project",
		"code": "MyMegaMovie",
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