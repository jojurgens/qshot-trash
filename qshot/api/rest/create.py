__all__ = ['create']


import qshot
from qshot.qsix import reload
from .. import create as api_create
from . import util

def create(args: dict):
	if 'dev' in __file__.lower():
		reload(api_create)
		reload(util)
	entity = api_create._create_entity(**args)

	# Extact json-safe data from SqlAlchemy record
	entity_data = entity.extract()
	for c in entity.columns(relationships=True, columns=False):
		if c in entity_data:
			entity_data[c] = qshot._entity_hash(entity_data[c],
												include_projectname=False)

	if 'project' in entity_data:
		entity_data['project'] = qshot._entity_hash(entity_data)
	elif entity_data.get('project_id'):
		project = qshot.api.ProjectCache.get(entity_data['project_id'])
		entity_data['project'] = qshot._entity_hash(project)

	util.extract_thumbnail(entity_data)

	return util.prepare_results(entity_data)