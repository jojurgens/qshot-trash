__all__ = ['resolve_path']

import time, datetime as dt
import qdead
from qshot.qsix import reload

import qshot
from ..find import find as api_find
from . import util

def resolve_path(entity_type, path):
	from qshot.filesys.projectpaths.resolve import resolve_path
	entity = resolve_path(entity_type, path)
	if entity_type.lower()!='project':
		entity['project'] = qshot._entity_hash(entity['project'])
	if entity_type.lower()=='versiondata':
		return util.prepare_results(data)
	else:
		# Fixme: List of paths
		data = {k: v for k, v in entity.items() if not k.startswith('_')}
		data['thumbnail'] = util.extract_thumbnail(entity, in_place=False)
		util._remove_debug_data(data)
		return util.prepare_results(data)