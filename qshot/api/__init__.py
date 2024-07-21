import os as _os, sys as _sys
if ('-api2' in _sys.argv or _os.getenv('UNITTEST_API2')) and 'api2' not in __file__:
	from ..api2._all import *
	from ..api2._all import _gui_find, _gui_find_one, _fnd, _create_note, _create_task
	from ..api2.find import find
else:
	from ._all import *
	from ._all import _gui_find, _gui_find_one, _fnd, _create_note, _create_task


def _is_entity(arg):
	try:
		classname = str(arg.__class__)
		return 'entitylist' in classname and 'List' not in classname
	except:
		return False

def _is_entitylist(arg):
	try:
		classname = str(arg.__class__)
		return 'entitylist' in classname and 'List' in classname
	except:
		return False

def repr_(entity):
	text = u"%s(code='%s', id=%s)" % (
		entity['entity_type'], entity['code'][:20], entity['id']
	)
	if not qshot._PY3:
		return text.encode('utf-8')
	return text

def _rest_find_projects_test(args):
	import time
	import datetime as dt
	import qshot
	from ..sql.schema import SCHEMA
	from .entitylist import _get_class

	tm = time.time()
	etype = args.get('entity_type', args.get('type'))
	entities = qshot._api_request(
		'qclock/find', args,
	)
	print(
		'Fetched {} {} with api in {:1f} seconds'.format(
			len(entities), etype.lower()+'s', time.time() - tm
	))
	datetime_columns = [
		col for col, entry in SCHEMA[etype].items() if entry['type']=='DateTime'
	]
	date_columns = [
		col for col, entry in SCHEMA[etype].items() if entry['type']=='Date'
	]
	# dates are formatted like this: '2022-06-02T15:47:04'
	for prj in entities:
		for col in datetime_columns:
			if prj[col]:
				try:
					prj[col] = dt.datetime.strptime(prj[col], '%Y-%m-%dT%H:%M:%S')
				except:
					prj[col] = None
		for col in date_columns:
			if prj[col]:
				try:
					prj[col] = dt.datetime.strptime(prj[col], '%Y-%m-%d').date()
				except:
					prj[col] = None

	entity_class = _get_class(args.get('entity_type', args.get('type')), entitylist=False)
	entitylist_class = _get_class(args.get('entity_type', args.get('type')), entitylist=True)
	entities2 = list(map(entity_class, entities))
	entlist = entitylist_class(empty=True)
	entlist._raw = entities2
	return entities2

class WrongApi(Exception):
	def __init__(self, *args, **kwargs):
		super(WrongApi, self).__init__(*args, **kwargs)
