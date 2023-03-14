from .export_tasks import *



def _test_omniplan_writer__assets():
	# dirty unittest hack - just assert that the text is what we expect
	exporter, writer, filepath = run('omniplan', 'Asset', 'reven',
									 config.DEFAULT_SAVEDIR+'/unittests', show_file=1)

def _test_omniplan_writer__shot():
	# dirty unittest hack - just assert that the text is what we expect
	exporter, writer, filepath = run('omniplan', 'Shot', 'reven',
									 config.DEFAULT_SAVEDIR+'/unittests', show_file=1)
	import csv
	with open(filepath, 'rt') as f:
		reader = csv.reader(f)#, dialect='tabarooni')
		raw_rows = [row for row in reader]
	headers = raw_rows[0]
	rows = [dict(zip(headers, [x for x in row])) for row in raw_rows[1:] if row]
	nisse_rows = [row for row in rows if row['entity']=='nisse']
	assert nisse_rows == [
		{'username': '', 'task id': '171899', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'assfx', 'status': 'fin', 'entity type': 'Asset', 'worked': '0', 'task name': 'nisse_assfx', 'remaining': '0'},
		{'username': '', 'task id': '155547', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'design', 'status': 'fin', 'entity type': 'Asset', 'worked': '0', 'task name': 'nisse_design', 'remaining': '0'},
		{'username': 'Henrik', 'task id': '161571', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'groom', 'status': 'fin', 'entity type': 'Asset', 'worked': '0', 'task name': 'nisse_groom', 'remaining': '0'},
		{'username': 'Julian', 'task id': '155563', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'look', 'status': 'fin', 'entity type': 'Asset', 'worked': '5.87', 'task name': 'nisse_look', 'remaining': '-5.87'},
		{'username': 'Julian', 'task id': '155555', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'model', 'status': 'fin', 'entity type': 'Asset', 'worked': '7.0', 'task name': 'nisse_model', 'remaining': '-7.0'},
		{'username': 'Frode',  'task id': '152716', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'rig', 'status': 'fin', 'entity type': 'Asset', 'worked': '4.61', 'task name': 'nisse_rig', 'remaining': '-4.61'},
		{'username': '',       'task id': '155571', 'asset type': 'Char', 'entity id': '9542', 'days_adjust': '0', 'bid_days': '0', 'entity': 'nisse', 'step': 'shapes', 'status': 'fin', 'entity type': 'Asset', 'worked': '4.8', 'task name': 'nisse_shapes', 'remaining': '-4.8'}]
